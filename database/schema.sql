-- Script de creación de base de datos y extensiones para PostgreSQL
-- Sistema de Transporte Público de Bogotá

-- Crear base de datos (ejecutar como superusuario)
-- CREATE DATABASE bogota_transport;

-- Conectar a la base de datos
-- \c bogota_transport;

-- Habilitar extensión PostGIS para datos geoespaciales (opcional)
-- CREATE EXTENSION IF NOT EXISTS postgis;

-- Habilitar extensión para índices B-tree avanzados
CREATE EXTENSION IF NOT EXISTS btree_gist;

-- Índices adicionales para optimización de consultas

-- Índices espaciales para búsquedas por proximidad
CREATE INDEX IF NOT EXISTS idx_stations_location ON stations USING gist (
    ll_to_earth(latitude, longitude)
);

-- Índices compuestos para consultas frecuentes
CREATE INDEX IF NOT EXISTS idx_connections_stations ON connections (from_station_id, to_station_id);
CREATE INDEX IF NOT EXISTS idx_connections_active ON connections (active, connection_type);

CREATE INDEX IF NOT EXISTS idx_passenger_flows_time ON passenger_flows (timestamp, station_id);
CREATE INDEX IF NOT EXISTS idx_passenger_flows_peak ON passenger_flows (peak_hour, hour);

CREATE INDEX IF NOT EXISTS idx_timetables_schedule ON timetables (route_id, day_of_week, hour);

-- Índices para route_stations
CREATE INDEX IF NOT EXISTS idx_route_stations_order ON route_stations (route_id, sequence_order);

-- Vistas útiles

-- Vista de estaciones con número de conexiones
CREATE OR REPLACE VIEW station_connectivity AS
SELECT 
    s.id,
    s.name,
    s.code,
    s.transport_type,
    COUNT(DISTINCT c1.id) as outgoing_connections,
    COUNT(DISTINCT c2.id) as incoming_connections,
    COUNT(DISTINCT c1.id) + COUNT(DISTINCT c2.id) as total_connections
FROM stations s
LEFT JOIN connections c1 ON s.id = c1.from_station_id AND c1.active = true
LEFT JOIN connections c2 ON s.id = c2.to_station_id AND c2.active = true
GROUP BY s.id, s.name, s.code, s.transport_type;

-- Vista de rutas con número de estaciones
CREATE OR REPLACE VIEW route_summary AS
SELECT 
    r.id,
    r.name,
    r.code,
    r.transport_type,
    r.frequency,
    COUNT(rs.station_id) as total_stations,
    r.operational
FROM routes r
LEFT JOIN route_stations rs ON r.id = rs.route_id
GROUP BY r.id, r.name, r.code, r.transport_type, r.frequency, r.operational;

-- Vista de flujo de pasajeros por hora y estación
CREATE OR REPLACE VIEW hourly_passenger_summary AS
SELECT 
    pf.station_id,
    s.name as station_name,
    pf.hour,
    AVG(pf.passengers_in) as avg_passengers_in,
    AVG(pf.passengers_out) as avg_passengers_out,
    MAX(pf.passengers_in) as max_passengers_in,
    MAX(pf.passengers_out) as max_passengers_out
FROM passenger_flows pf
JOIN stations s ON pf.station_id = s.id
GROUP BY pf.station_id, s.name, pf.hour;

-- Funciones útiles

-- Función para calcular distancia entre dos estaciones (Haversine)
CREATE OR REPLACE FUNCTION calculate_distance(
    lat1 FLOAT, lon1 FLOAT, 
    lat2 FLOAT, lon2 FLOAT
) RETURNS FLOAT AS $$
DECLARE
    r FLOAT := 6371; -- Radio de la Tierra en km
    dlat FLOAT;
    dlon FLOAT;
    a FLOAT;
    c FLOAT;
BEGIN
    dlat := radians(lat2 - lat1);
    dlon := radians(lon2 - lon1);
    a := sin(dlat/2) * sin(dlat/2) + 
         cos(radians(lat1)) * cos(radians(lat2)) * 
         sin(dlon/2) * sin(dlon/2);
    c := 2 * atan2(sqrt(a), sqrt(1-a));
    RETURN r * c;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Trigger para actualizar updated_at automáticamente
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_stations_updated_at BEFORE UPDATE ON stations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_routes_updated_at BEFORE UPDATE ON routes
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Comentarios en tablas
COMMENT ON TABLE stations IS 'Estaciones del sistema de transporte público de Bogotá';
COMMENT ON TABLE routes IS 'Rutas de Metro, TransMilenio y SITP';
COMMENT ON TABLE connections IS 'Conexiones directas entre estaciones (aristas del grafo)';
COMMENT ON TABLE passenger_flows IS 'Registro histórico de flujo de pasajeros';
COMMENT ON TABLE timetables IS 'Horarios y frecuencias de servicio';

-- Restricciones adicionales
ALTER TABLE connections ADD CONSTRAINT check_different_stations 
    CHECK (from_station_id != to_station_id);

ALTER TABLE connections ADD CONSTRAINT check_positive_time 
    CHECK (travel_time > 0);

ALTER TABLE connections ADD CONSTRAINT check_positive_distance 
    CHECK (distance > 0);

ALTER TABLE stations ADD CONSTRAINT check_valid_coordinates
    CHECK (latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180);

-- Bogotá coordenadas aproximadas: lat 4.7, lon -74.0
ALTER TABLE stations ADD CONSTRAINT check_bogota_area
    CHECK (latitude BETWEEN 4.0 AND 5.5 AND longitude BETWEEN -75.0 AND -73.0);
