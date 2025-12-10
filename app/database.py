import pandas as pd
from sqlalchemy import create_engine, text, Column, Integer, String, DateTime, Time
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime, time as dt_time
import os

from app.config import settings

Base = declarative_base()
engine = create_engine(settings.DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Usuario(Base):
    __tablename__ = "usuarios"
    
    id = Column(Integer, primary_key=True, index=True)
    telefono = Column(String, unique=True, index=True, nullable=False)
    nombre = Column(String, nullable=True)  # Nombre + Apellido
    
class Lugar(Base):
    __tablename__ = "lugares"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    
class Partida(Base):
    __tablename__ = "partidas"
    
    id = Column(Integer, primary_key=True, index=True)
    lugar = Column(String, nullable=False)
    fecha = Column(DateTime, nullable=False)
    hora = Column(Time, nullable=False)
    jugador1 = Column(String, nullable=False)
    jugador2 = Column(String, nullable=True)
    jugador3 = Column(String, nullable=True)
    jugador4 = Column(String, nullable=True)
    creador = Column(String, nullable=False)

def init_database():
    """Inicializa la base de datos y carga los datos desde Excel"""
    print("🔄 Inicializando base de datos...")
    
    # Crear todas las tablas
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Verificar si ya hay datos
        if db.query(Usuario).count() > 0:
            print("✅ Base de datos ya inicializada")
            return
        
        # Cargar teléfonos
        print("📱 Cargando usuarios...")
        telefonos_df = pd.read_excel("./data/LISTADO_TELEFONOS.xlsx", header=None)
        
        # Si hay 2 columnas: teléfono y nombre
        if telefonos_df.shape[1] >= 2:
            for _, row in telefonos_df.iterrows():
                telefono = str(int(row[0]))
                nombre = row[1] if pd.notna(row[1]) else None
                usuario = Usuario(telefono=telefono, nombre=nombre)
                db.add(usuario)
        else:
            # Solo hay teléfonos
            for telefono in telefonos_df[0].values:
                usuario = Usuario(telefono=str(int(telefono)), nombre=None)
                db.add(usuario)
        
        # Cargar lugares
        print("📍 Cargando lugares...")
        lugares_df = pd.read_excel("./data/LISTADO_LUGARES.xlsx", header=None)
        for lugar in lugares_df[0].values:
            lugar_obj = Lugar(nombre=lugar)
            db.add(lugar_obj)
        
        # Cargar partidas
        print("🎾 Cargando partidas...")
        partidas_df = pd.read_excel("./data/partidas.xlsx", header=None)
        
        for _, row in partidas_df.iterrows():
            lugar = row[0]
            fecha = pd.to_datetime(row[1])
            
            # Manejar hora
            if isinstance(row[2], dt_time):
                hora = row[2]
            elif isinstance(row[2], datetime):
                hora = row[2].time()
            else:
                hora = pd.to_datetime(row[2]).time()
            
            jugador1 = str(int(row[3]))
            jugador2 = str(int(row[4])) if pd.notna(row[4]) else None
            jugador3 = str(int(row[5])) if pd.notna(row[5]) else None
            jugador4 = str(int(row[6])) if pd.notna(row[6]) else None
            
            partida = Partida(
                lugar=lugar,
                fecha=fecha,
                hora=hora,
                jugador1=jugador1,
                jugador2=jugador2,
                jugador3=jugador3,
                jugador4=jugador4,
                creador=jugador1
            )
            db.add(partida)
        
        db.commit()
        print(f"✅ Base de datos inicializada correctamente")
        print(f"   - {db.query(Usuario).count()} usuarios")
        print(f"   - {db.query(Lugar).count()} lugares")
        print(f"   - {db.query(Partida).count()} partidas")
        
    except Exception as e:
        print(f"❌ Error al inicializar base de datos: {e}")
        db.rollback()
        raise
    finally:
        db.close()

def get_db():
    """Dependencia para obtener sesión de base de datos"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_database_info():
    """Obtiene información resumida de la base de datos para el chatbot"""
    db = SessionLocal()
    try:
        info = {
            "total_usuarios": db.query(Usuario).count(),
            "total_lugares": db.query(Lugar).count(),
            "total_partidas": db.query(Partida).count(),
            "lugares_disponibles": [l.nombre for l in db.query(Lugar).all()],
        }
        return info
    finally:
        db.close()
