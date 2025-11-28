from models import Base, Sensor, Guarda
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///database.db")
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

# Insertar sensores
for i in range(1, 9):
    if not session.query(Sensor).filter_by(id_sensor=i).first():
        s = Sensor(id_sensor=i, nombre=f"Sensor {i}", estado="LIBRE")
        session.add(s)

# Usuario guarda default
if not session.query(Guarda).filter_by(username="admin").first():
    g = Guarda(username="admin", password="1234", nombre="Administrador")
    session.add(g)

session.commit()
print("Base inicial lista.")
