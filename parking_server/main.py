import json
from pathlib import Path
from datetime import datetime
from secrets import token_hex
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker
from models import Base, Sensor, Cliente, Evento, Asignacion, Guarda

# configuracion inicial
DB_FILE = "database.db"
API_KEY_IOT = "ESP32S3_API_KEY"
API_KEY_WEB = "WEB_API_KEY"
TARIFA_POR_MINUTO = 1.0

engine = create_engine(
    f"sqlite:///{DB_FILE}",
    connect_args={"check_same_thread": False},
    pool_size=10,
    max_overflow=20
)
Session = sessionmaker(bind=engine)
Base.metadata.create_all(engine)

TOKENS_FILE = Path("tokens.json")
TOKENS_ACTIVOS = json.loads(TOKENS_FILE.read_text()) if TOKENS_FILE.exists() else {}

def guardar_tokens():
    TOKENS_FILE.write_text(json.dumps(TOKENS_ACTIVOS))


# crear un usuaio inicial si la base de datos no existe.
def crear_guardia_inicial():
    with Session() as db:
        if not db.query(Guarda).first():
            db.add(Guarda(username="admin", password="1234", nombre="Administrador", activo=True))
            db.commit()

def crear_sensores_iniciales():
    with Session() as db:
        if not db.query(Sensor).first():
            for i in range(1, 9):
                db.add(Sensor(id_sensor=i, nombre=f"Sensor {i}", estado="LIBRE"))
            db.commit()

crear_guardia_inicial()
crear_sensores_iniciales()

# iniciarlizar la API
app = FastAPI(title="Parking Backend API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def validate_api_key(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token requerido")
    token = authorization.split(" ")[1]
    if token not in (API_KEY_IOT, API_KEY_WEB) and token not in TOKENS_ACTIVOS:
        raise HTTPException(status_code=403, detail="Token inválido")
    return token


# recibir sensores
@app.get("/api/sensors")
def get_sensors(authorization: str = Header(None)):
    validate_api_key(authorization)

    with Session() as db:
        sensores = db.query(Sensor).all()
        data_out = []

        for s in sensores:
            monto = 0
            if s.estado == "COBRO":
                evento = (
                    db.query(Evento)
                    .filter_by(id_sensor=s.id_sensor)
                    .order_by(desc(Evento.id_evento))
                    .first()
                )
                if evento:
                    monto = evento.monto

            data_out.append({
                "id_sensor": s.id_sensor,
                "nombre": s.nombre,
                "estado": s.estado,
                "ultima_medicion": s.ultima_medicion,
                "monto": round(float(monto), 2),
            })

        return data_out


@app.post("/api/events")
def sign_event(data: dict, authorization: str = Header(None)):
    token = validate_api_key(authorization)

    if token != API_KEY_IOT:
        raise HTTPException(status_code=403, detail="Solo IoT")

    sensor_id = data.get("sensor_id")
    estado = data.get("estado")
    duracion = data.get("duration_sec")

    if not sensor_id:
        raise HTTPException(status_code=400, detail="Falta id_sensor")

    with Session() as db:
        sensor = db.query(Sensor).filter_by(id_sensor=sensor_id).first()

        if not sensor:
            raise HTTPException(status_code=404, detail="Sensor no existe")

        # ⛔ ERROR
        if estado == "ERROR":
            sensor.estado = "ERROR"
            sensor.ultima_medicion = datetime.now()
            db.commit()
            return {"mensaje": "Sensor marcado ERROR"}

        # Estado normal
        if estado:
            sensor.estado = estado
            sensor.ultima_medicion = datetime.now()
            db.commit()
            return {"mensaje": f"{estado} recibido"}

        # COBRO
        precio = (duracion / 60.0) * TARIFA_POR_MINUTO
        evento = Evento(
            id_sensor=sensor_id,
            inicio=datetime.now(),
            fin=datetime.now(),
            duracion_seg=duracion,
            monto=precio
        )
        db.add(evento)
        sensor.estado = "COBRO"
        sensor.ultima_medicion = datetime.now()
        db.commit()

        return {"mensaje": "Cobro registrado", "monto": precio}


# logueo del guarda.
@app.post("/api/login")
def login(data: dict):
    with Session() as db:
        guarda = db.query(Guarda).filter_by(username=data["username"], password=data["password"]).first()
        if not guarda:
            raise HTTPException(status_code=401, detail="Credenciales inválidas")

        token = token_hex(16)
        TOKENS_ACTIVOS[token] = guarda.id_guarda
        guardar_tokens()
        return {"token": token, "nombre": guarda.nombre}


# limpiar sensores
@app.put("/api/sensor/{id_sensor}/limpiar")
def limpiar_sensor(id_sensor: int, authorization: str = Header(None)):
    validate_api_key(authorization)

    with Session() as db:
        sensor = db.query(Sensor).filter_by(id_sensor=id_sensor).first()

        if not sensor:
            raise HTTPException(status_code=404, detail="No encontrado")

        if sensor.estado != "COBRO":
            return {"mensaje": "El sensor no está en COBRO"}

        sensor.estado = "LIBRE"
        sensor.ultima_medicion = datetime.now()
        db.commit()

        return {"mensaje": f"Sensor {id_sensor} liberado"}


# clientes
@app.get("/api/clientes")
def get_clientes(authorization: str = Header(None)):
    validate_api_key(authorization)

    with Session() as db:
        clientes = db.query(Cliente).all()
        return [
            {
                "id_cliente": c.id_cliente,
                "nombre": c.nombre,
                "documento": c.documento,
                "telefono": c.telefono,
                "placa": c.placa,
                "fecha_registro": c.fecha_registro,
                "activo": c.activo
            }
            for c in clientes
        ]


@app.post("/api/clientes")
def add_cliente(data: dict, authorization: str = Header(None)):
    validate_api_key(authorization)

    nombre     = data.get("nombre")
    documento  = data.get("documento")
    telefono   = data.get("telefono")
    placa      = data.get("placa")

    if not nombre or not documento:
        raise HTTPException(status_code=400, detail="Nombre y documento requeridos")

    with Session() as db:
        existe = db.query(Cliente).filter_by(documento=documento).first()
        if existe:
            raise HTTPException(status_code=400, detail="Cliente ya registrado")

        nuevo = Cliente(
            nombre=nombre,
            documento=documento,
            telefono=telefono,
            placa=placa,
            activo=True,
        )
        db.add(nuevo)
        db.commit()
        return {"mensaje": "Cliente registrado"}


#buscar al cliente mediante el scanner.
@app.get("/api/clientes/buscar")
def buscar_cliente(documento: str, authorization: str = Header(None)):
    validate_api_key(authorization)

    with Session() as db:
        c = db.query(Cliente).filter_by(documento=documento).first()
        if not c:
            return {"existe": False}

        return {
            "existe": True,
            "id_cliente": c.id_cliente,
            "nombre": c.nombre,
            "documento": c.documento
        }


# =====================================================
if __name__ == "__main__":
    import uvicorn
    print("🚀 Servidor en http://0.0.0.0:8")
    uvicorn.run(app, host="0.0.0.0", port=8000)
