from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime

Base = declarative_base()


class Cliente(Base):
    __tablename__ = "clientes"

    id_cliente = Column(Integer, primary_key=True, autoincrement=True)
    documento = Column(String, unique=True)
    nombre = Column(String)
    apellido = Column(String)
    telefono = Column(String)  # ✅ agregado
    placa = Column(String)     # ✅ agregado
    fecha_registro = Column(DateTime, default=datetime.now)  # ✅ agregado
    activo = Column(Boolean, default=True)


class Sensor(Base):
    __tablename__ = "sensores"

    id_sensor = Column(Integer, primary_key=True)
    nombre = Column(String)
    estado = Column(String)
    ultima_medicion = Column(DateTime, default=datetime.now)  # ✅ cambiado a hora local


class Evento(Base):
    __tablename__ = "parking_eventos"

    id_evento = Column(Integer, primary_key=True, autoincrement=True)
    id_sensor = Column(Integer, ForeignKey("sensores.id_sensor"))
    inicio = Column(DateTime, default=datetime.now)  # ✅ hora local
    fin = Column(DateTime, default=datetime.now)
    duracion_seg = Column(Integer)
    monto = Column(Float)


class Asignacion(Base):
    __tablename__ = "asignaciones"

    id_asignacion = Column(Integer, primary_key=True, autoincrement=True)
    id_cliente = Column(Integer, ForeignKey("clientes.id_cliente"))
    id_sensor = Column(Integer, ForeignKey("sensores.id_sensor"))
    fecha_inicio = Column(DateTime, default=datetime.now)  # ✅ hora local
    fecha_fin = Column(DateTime)
    activa = Column(Boolean, default=True)


class Guarda(Base):
    __tablename__ = "guardas"

    id_guarda = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, unique=True)
    password = Column(String)
    nombre = Column(String)
    activo = Column(Boolean, default=True)
