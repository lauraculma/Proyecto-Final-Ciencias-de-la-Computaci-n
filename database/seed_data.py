"""
Script para poblar la base de datos con datos iniciales del sistema de transporte de Bogotá
"""
from datetime import datetime, timedelta
import random
from sqlalchemy.orm import Session

from config.database import engine, init_db, SessionLocal
from database.models import (
    Station, Route, Connection, PassengerFlow, Timetable,
    TransportType, StationStatus, route_stations
)


def create_metro_line():
    """
    Crear datos de la primera línea del Metro de Bogotá
    """
    db = SessionLocal()
    
    # Estaciones de la Línea 1 del Metro (simplificado)
    metro_stations = [
        {"name": "Portal El Dorado", "code": "M01", "lat": 4.7019, "lon": -74.1467},
        {"name": "Fontibón", "code": "M02", "lat": 4.6779, "lon": -74.1408},
        {"name": "Modelia", "code": "M03", "lat": 4.6679, "lon": -74.1200},
        {"name": "Boyacá", "code": "M04", "lat": 4.6664, "lon": -74.1050},
        {"name": "Suba Calle 95", "code": "M05", "lat": 4.6796, "lon": -74.0885},
        {"name": "Puente Aranda", "code": "M06", "lat": 4.6320, "lon": -74.1137},
        {"name": "NQS Calle 75", "code": "M07", "lat": 4.6613, "lon": -74.0842},
        {"name": "Carrera 50", "code": "M08", "lat": 4.6501, "lon": -74.0850},
        {"name": "Av. Caracas", "code": "M09", "lat": 4.6482, "lon": -74.0698},
        {"name": "Calle 26", "code": "M10", "lat": 4.6308, "lon": -74.0740},
        {"name": "Calle 19", "code": "M11", "lat": 4.6212, "lon": -74.0688},
        {"name": "Av. Jiménez", "code": "M12", "lat": 4.5981, "lon": -74.0729},
        {"name": "Av. 1ro de Mayo", "code": "M13", "lat": 4.5710, "lon": -74.0895},
        {"name": "Hospital", "code": "M14", "lat": 4.5599, "lon": -74.1067},
        {"name": "Soacha", "code": "M15", "lat": 4.5775, "lon": -74.2197},
    ]
    
    stations = []
    for data in metro_stations:
        station = Station(
            name=data["name"],
            code=data["code"],
            transport_type=TransportType.METRO,
            status=StationStatus.ACTIVE,
            latitude=data["lat"],
            longitude=data["lon"],
            capacity=2000,
            has_parking=random.choice([True, False]),
            has_bike_station=True,
            accessibility=True
        )
        db.add(station)
        stations.append(station)
    
    db.commit()
    
    # Crear ruta Metro Línea 1
    metro_route = Route(
        name="Metro Línea 1",
        code="ML1",
        transport_type=TransportType.METRO,
        capacity=1500,
        frequency=5,
        operational=True,
        start_time="05:00",
        end_time="23:00"
    )
    db.add(metro_route)
    db.commit()
    
    # Asociar estaciones con la ruta
    for idx, station in enumerate(stations):
        db.execute(
            route_stations.insert().values(
                route_id=metro_route.id,
                station_id=station.id,
                sequence_order=idx + 1,
                arrival_time_offset=idx * 3  # 3 minutos entre estaciones
            )
        )
    
    db.commit()
    
    # Crear conexiones entre estaciones consecutivas
    for i in range(len(stations) - 1):
        # Calcular distancia aproximada (simplificado)
        distance = abs(stations[i].latitude - stations[i+1].latitude) + \
                   abs(stations[i].longitude - stations[i+1].longitude)
        distance = distance * 111  # Conversión aproximada a km
        
        connection = Connection(
            from_station_id=stations[i].id,
            to_station_id=stations[i+1].id,
            connection_type="direct",
            distance=round(distance, 2),
            travel_time=3,
            capacity=1500,
            bidirectional=True,
            active=True,
            cost=3.0
        )
        db.add(connection)
    
    db.commit()
    print(f"✓ Creadas {len(stations)} estaciones del Metro Línea 1")
    db.close()
    return stations


def create_transmilenio_routes():
    """
    Crear datos de TransMilenio (algunas troncales principales)
    NOTA: Reutiliza estaciones compartidas con Metro para crear puntos de transferencia
    """
    db = SessionLocal()
    
    # Obtener estaciones compartidas ya existentes del Metro
    calle_19_metro = db.query(Station).filter_by(name="Calle 19").first()
    av_jimenez_metro = db.query(Station).filter_by(name="Av. Jiménez").first()
    av_caracas_metro = db.query(Station).filter_by(name="Av. Caracas").first()
    
    # Estaciones de TransMilenio - Troncal Caracas (simplificado)
    tm_stations_data = [
        {"name": "Portal Norte", "code": "TM01", "lat": 4.7671, "lon": -74.0453},
        {"name": "Calle 142", "code": "TM02", "lat": 4.7252, "lon": -74.0489},
        {"name": "Toberín", "code": "TM03", "lat": 4.7091, "lon": -74.0478},
        {"name": "Calle 100", "code": "TM04", "lat": 4.6834, "lon": -74.0561},
        {"name": "Calle 85", "code": "TM05", "lat": 4.6722, "lon": -74.0581},
        {"name": "Calle 76", "code": "TM06", "lat": 4.6651, "lon": -74.0604},
        {"name": "Calle 72", "code": "TM07", "lat": 4.6583, "lon": -74.0625},
        {"name": "Heroes", "code": "TM08", "lat": 4.6524, "lon": -74.0644},
        {"name": "Calle 57", "code": "TM09", "lat": 4.6392, "lon": -74.0661},
        {"name": "Marly", "code": "TM10", "lat": 4.6382, "lon": -74.0670},
        {"name": "Flores", "code": "TM11", "lat": 4.6204, "lon": -74.0685},
        {"name": "Tercer Milenio", "code": "TM13", "lat": 4.6098, "lon": -74.0741},
        {"name": "Museo del Oro", "code": "TM15", "lat": 4.5975, "lon": -74.0723},
    ]
    
    stations = []
    
    # Crear estaciones nuevas de TransMilenio
    for data in tm_stations_data:
        station = Station(
            name=data["name"],
            code=data["code"],
            transport_type=TransportType.TRANSMILENIO,
            status=StationStatus.ACTIVE,
            latitude=data["lat"],
            longitude=data["lon"],
            capacity=1500,
            has_parking=False,
            has_bike_station=random.choice([True, False]),
            accessibility=True
        )
        db.add(station)
        stations.append(station)
    
    db.commit()
    
    # INSERTAR ESTACIONES COMPARTIDAS (puntos de transferencia)
    # Estas estaciones ya existen del Metro y se reutilizan
    stations.insert(11, av_caracas_metro)  # Posición 11 en la ruta TM
    stations.insert(12, calle_19_metro)     # Posición 12
    stations.insert(14, av_jimenez_metro)   # Posición 14
    
    # Crear ruta TransMilenio
    tm_route = Route(
        name="TransMilenio Caracas",
        code="TRC",
        transport_type=TransportType.TRANSMILENIO,
        capacity=160,
        frequency=3,
        operational=True,
        start_time="04:30",
        end_time="23:30"
    )
    db.add(tm_route)
    db.commit()
    
    # Asociar estaciones (incluyendo las compartidas)
    for idx, station in enumerate(stations):
        db.execute(
            route_stations.insert().values(
                route_id=tm_route.id,
                station_id=station.id,
                sequence_order=idx + 1,
                arrival_time_offset=idx * 2
            )
        )
    
    db.commit()
    
    # Crear conexiones
    for i in range(len(stations) - 1):
        distance = abs(stations[i].latitude - stations[i+1].latitude) + \
                   abs(stations[i].longitude - stations[i+1].longitude)
        distance = distance * 111
        
        connection = Connection(
            from_station_id=stations[i].id,
            to_station_id=stations[i+1].id,
            connection_type="direct",
            distance=round(distance, 2),
            travel_time=2,
            capacity=1000,
            bidirectional=True,
            active=True,
            cost=2.0
        )
        db.add(connection)
    
    db.commit()
    print(f"✓ Creadas {len(stations)} estaciones de TransMilenio")
    db.close()
    return stations


def create_sitp_routes():
    """
    Crear datos de rutas SITP (buses alimentadores)
    NOTA: Se conecta con estaciones del Metro para crear transferencias
    """
    db = SessionLocal()
    
    # Obtener estaciones compartidas del Metro
    suba_calle_95_metro = db.query(Station).filter_by(name="Suba Calle 95").first()
    
    sitp_stations_data = [
        {"name": "Portal Suba", "code": "SITP01", "lat": 4.7534, "lon": -74.0918},
        {"name": "Prado Veraniego", "code": "SITP02", "lat": 4.7412, "lon": -74.0867},
        {"name": "Suba Centro", "code": "SITP03", "lat": 4.7295, "lon": -74.0912},
        {"name": "Suba Rincón", "code": "SITP04", "lat": 4.7187, "lon": -74.0945},
    ]
    
    stations = []
    for data in sitp_stations_data:
        station = Station(
            name=data["name"],
            code=data["code"],
            transport_type=TransportType.SITP,
            status=StationStatus.ACTIVE,
            latitude=data["lat"],
            longitude=data["lon"],
            capacity=500,
            has_parking=False,
            has_bike_station=False,
            accessibility=True
        )
        db.add(station)
        stations.append(station)
    
    db.commit()
    
    # AGREGAR ESTACIÓN COMPARTIDA como punto final (transferencia con Metro)
    stations.append(suba_calle_95_metro)
    
    sitp_route = Route(
        name="SITP Alimentadora Suba",
        code="SITP-A1",
        transport_type=TransportType.SITP,
        capacity=80,
        frequency=10,
        operational=True,
        start_time="05:00",
        end_time="22:00"
    )
    db.add(sitp_route)
    db.commit()
    
    for idx, station in enumerate(stations):
        db.execute(
            route_stations.insert().values(
                route_id=sitp_route.id,
                station_id=station.id,
                sequence_order=idx + 1,
                arrival_time_offset=idx * 5
            )
        )
    
    db.commit()
    
    for i in range(len(stations) - 1):
        distance = abs(stations[i].latitude - stations[i+1].latitude) + \
                   abs(stations[i].longitude - stations[i+1].longitude)
        distance = distance * 111
        
        connection = Connection(
            from_station_id=stations[i].id,
            to_station_id=stations[i+1].id,
            connection_type="direct",
            distance=round(distance, 2),
            travel_time=5,
            capacity=500,
            bidirectional=True,
            active=True,
            cost=5.0
        )
        db.add(connection)
    
    db.commit()
    print(f"✓ Creadas {len(stations)} estaciones de SITP")
    db.close()
    return stations


def create_transfer_connections():
    """
    Crear conexiones de transferencia entre diferentes sistemas
    """
    db = SessionLocal()
    
    # Encontrar estaciones cercanas entre sistemas para crear transferencias
    metro_stations = db.query(Station).filter(
        Station.transport_type == TransportType.METRO
    ).all()
    
    tm_stations = db.query(Station).filter(
        Station.transport_type == TransportType.TRANSMILENIO
    ).all()
    
    transfers_created = 0
    
    # Crear algunas transferencias entre Metro y TransMilenio
    transfer_pairs = [
        ("M09", "TM12"),  # Av. Caracas / Calle 19
        ("M12", "TM14"),  # Av. Jiménez
    ]
    
    for metro_code, tm_code in transfer_pairs:
        metro_st = db.query(Station).filter(Station.code == metro_code).first()
        tm_st = db.query(Station).filter(Station.code == tm_code).first()
        
        if metro_st and tm_st:
            # Conexión de transferencia
            connection = Connection(
                from_station_id=metro_st.id,
                to_station_id=tm_st.id,
                connection_type="transfer",
                distance=0.2,
                travel_time=5,
                walking_time=5,
                capacity=500,
                bidirectional=True,
                active=True,
                cost=5.0
            )
            db.add(connection)
            transfers_created += 1
    
    db.commit()
    print(f"✓ Creadas {transfers_created} conexiones de transferencia")
    db.close()


def create_passenger_flow_data():
    """
    Crear datos de flujo de pasajeros simulados
    """
    db = SessionLocal()
    
    all_stations = db.query(Station).all()
    
    # Generar datos para los últimos 30 días
    start_date = datetime.now() - timedelta(days=30)
    
    flows_created = 0
    for station in all_stations[:10]:  # Solo primeras 10 estaciones para agilizar
        for day in range(30):
            current_date = start_date + timedelta(days=day)
            day_of_week = current_date.weekday()
            
            # Horas pico: 6-9 AM y 5-8 PM
            for hour in range(24):
                is_peak = hour in [6, 7, 8, 17, 18, 19, 20]
                
                # Más pasajeros en días laborales y horas pico
                base_passengers = 100 if day_of_week < 5 else 50
                multiplier = 3 if is_peak else 1
                
                passengers_in = random.randint(
                    base_passengers * multiplier,
                    base_passengers * multiplier * 2
                )
                passengers_out = random.randint(
                    base_passengers * multiplier,
                    base_passengers * multiplier * 2
                )
                
                flow = PassengerFlow(
                    station_id=station.id,
                    timestamp=current_date.replace(hour=hour, minute=0),
                    hour=hour,
                    day_of_week=day_of_week,
                    passengers_in=passengers_in,
                    passengers_out=passengers_out,
                    peak_hour=is_peak
                )
                db.add(flow)
                flows_created += 1
    
    db.commit()
    print(f"✓ Creados {flows_created} registros de flujo de pasajeros")
    db.close()


def create_timetables():
    """
    Crear horarios para todas las rutas
    """
    db = SessionLocal()
    
    routes = db.query(Route).all()
    timetables_created = 0
    
    for route in routes:
        # Diferentes frecuencias según hora y día
        for day in range(7):  # 0-6 (lunes-domingo)
            for hour in range(24):
                # Frecuencias más altas en horas pico
                if hour in [6, 7, 8, 17, 18, 19, 20] and day < 5:
                    frequency = max(route.frequency - 2, 2)
                elif day >= 5:  # Fin de semana
                    frequency = route.frequency + 5
                else:
                    frequency = route.frequency
                
                timetable = Timetable(
                    route_id=route.id,
                    day_of_week=day,
                    hour=hour,
                    frequency=frequency
                )
                db.add(timetable)
                timetables_created += 1
    
    db.commit()
    print(f"✓ Creados {timetables_created} registros de horarios")
    db.close()


def seed_database():
    """
    Función principal para poblar la base de datos
    """
    print("=" * 50)
    print("INICIANDO POBLACIÓN DE BASE DE DATOS")
    print("=" * 50)
    
    # Inicializar tablas
    print("\n1. Inicializando tablas...")
    init_db()
    
    # Crear datos
    print("\n2. Creando estaciones y rutas del Metro...")
    create_metro_line()
    
    print("\n3. Creando estaciones y rutas de TransMilenio...")
    create_transmilenio_routes()
    
    print("\n4. Creando estaciones y rutas de SITP...")
    create_sitp_routes()
    
    print("\n5. Creando conexiones de transferencia...")
    create_transfer_connections()
    
    print("\n6. Generando datos de flujo de pasajeros...")
    create_passenger_flow_data()
    
    print("\n7. Creando horarios...")
    create_timetables()
    
    print("\n" + "=" * 50)
    print("✓ BASE DE DATOS POBLADA EXITOSAMENTE")
    print("=" * 50)


if __name__ == "__main__":
    seed_database()
