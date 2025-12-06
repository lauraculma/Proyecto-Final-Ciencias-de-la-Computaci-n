"""
Modelos de datos para el sistema de transporte de Bogotá
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Table, Enum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import ARRAY
from datetime import datetime
import enum

from config.database import Base


class TransportType(enum.Enum):
    """Tipos de transporte en Bogotá"""
    METRO = "metro"
    TRANSMILENIO = "transmilenio"
    SITP = "sitp"
    INTERMUNICIPAL = "intermunicipal"


class StationStatus(enum.Enum):
    """Estado de las estaciones"""
    ACTIVE = "active"
    MAINTENANCE = "maintenance"
    PLANNED = "planned"
    INACTIVE = "inactive"


# Tabla de asociación muchos-a-muchos para rutas y estaciones
route_stations = Table(
    'route_stations',
    Base.metadata,
    Column('route_id', Integer, ForeignKey('routes.id', ondelete='CASCADE'), primary_key=True),
    Column('station_id', Integer, ForeignKey('stations.id', ondelete='CASCADE'), primary_key=True),
    Column('sequence_order', Integer, nullable=False),
    Column('arrival_time_offset', Integer, default=0)  # minutos desde inicio de ruta
)


class Station(Base):
    """
    Modelo para estaciones de transporte
    """
    __tablename__ = 'stations'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    transport_type = Column(Enum(TransportType), nullable=False)
    status = Column(Enum(StationStatus), default=StationStatus.ACTIVE)
    
    # Coordenadas geográficas (Bogotá)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    
    # Capacidad y características
    capacity = Column(Integer, default=1000)  # pasajeros por hora
    has_parking = Column(Boolean, default=False)
    has_bike_station = Column(Boolean, default=False)
    accessibility = Column(Boolean, default=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    routes = relationship('Route', secondary=route_stations, back_populates='stations')
    connections_from = relationship('Connection', foreign_keys='Connection.from_station_id', back_populates='from_station')
    connections_to = relationship('Connection', foreign_keys='Connection.to_station_id', back_populates='to_station')
    
    def __repr__(self):
        return f"<Station(id={self.id}, name='{self.name}', type={self.transport_type.value})>"


class Route(Base):
    """
    Modelo para rutas de transporte
    """
    __tablename__ = 'routes'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    code = Column(String(50), unique=True, nullable=False, index=True)
    transport_type = Column(Enum(TransportType), nullable=False)
    
    # Características operativas
    capacity = Column(Integer, default=150)  # pasajeros por vehículo
    frequency = Column(Integer, default=10)  # minutos entre vehículos
    operational = Column(Boolean, default=True)
    
    # Horarios
    start_time = Column(String(5), default="05:00")  # HH:MM
    end_time = Column(String(5), default="23:00")
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    stations = relationship('Station', secondary=route_stations, back_populates='routes')
    
    def __repr__(self):
        return f"<Route(id={self.id}, name='{self.name}', type={self.transport_type.value})>"


class Connection(Base):
    """
    Modelo para conexiones entre estaciones (aristas del grafo)
    """
    __tablename__ = 'connections'

    id = Column(Integer, primary_key=True, index=True)
    from_station_id = Column(Integer, ForeignKey('stations.id', ondelete='CASCADE'), nullable=False, index=True)
    to_station_id = Column(Integer, ForeignKey('stations.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Tipo de conexión
    connection_type = Column(String(50), default="direct")  # direct, transfer, walking
    
    # Métricas
    distance = Column(Float, nullable=False)  # kilómetros
    travel_time = Column(Integer, nullable=False)  # minutos
    walking_time = Column(Integer, default=0)  # minutos de caminata para transferencias
    cost = Column(Float, default=0.0)  # peso para algoritmos
    
    # Capacidad (para flujos máximos)
    capacity = Column(Integer, default=1000)  # pasajeros por hora
    
    # Estado
    bidirectional = Column(Boolean, default=True)
    active = Column(Boolean, default=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relaciones
    from_station = relationship('Station', foreign_keys=[from_station_id], back_populates='connections_from')
    to_station = relationship('Station', foreign_keys=[to_station_id], back_populates='connections_to')
    
    def __repr__(self):
        return f"<Connection(from={self.from_station_id}, to={self.to_station_id}, time={self.travel_time}min)>"


class PassengerFlow(Base):
    """
    Modelo para registro histórico de flujo de pasajeros
    """
    __tablename__ = 'passenger_flows'

    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey('stations.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Datos de flujo
    timestamp = Column(DateTime, nullable=False, index=True)
    hour = Column(Integer, nullable=False)  # 0-23
    day_of_week = Column(Integer, nullable=False)  # 0-6 (lunes-domingo)
    
    passengers_in = Column(Integer, default=0)
    passengers_out = Column(Integer, default=0)
    peak_hour = Column(Boolean, default=False)
    
    # Relación
    station = relationship('Station')
    
    def __repr__(self):
        return f"<PassengerFlow(station={self.station_id}, time={self.timestamp}, in={self.passengers_in})>"


class Timetable(Base):
    """
    Modelo para horarios y frecuencias de servicio
    """
    __tablename__ = 'timetables'

    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey('routes.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Horario
    day_of_week = Column(Integer, nullable=False)  # 0-6
    hour = Column(Integer, nullable=False)  # 0-23
    frequency = Column(Integer, nullable=False)  # minutos entre servicios
    
    # Relación
    route = relationship('Route')
    
    def __repr__(self):
        return f"<Timetable(route={self.route_id}, day={self.day_of_week}, hour={self.hour})>"
