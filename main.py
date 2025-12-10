from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, time as dt_time

from app.database import get_db, init_database, Usuario, Lugar, Partida, get_database_info
from app.chatbot import chat_with_bot
from app.config import settings

# Inicializar FastAPI
app = FastAPI(
    title="Padel App API",
    description="API para gestionar partidas de pádel con asistente IA",
    version="1.0.0"
)

# Montar archivos estáticos y templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Modelos Pydantic
class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[dict]] = None

class ChatResponse(BaseModel):
    response: str

class UsuarioBusqueda(BaseModel):
    ultimos_digitos: str

class UsuarioNombre(BaseModel):
    telefono: str
    nombre: str

class PartidaCreate(BaseModel):
    lugar: str
    fecha: str
    hora: str
    telefono_creador: str

class PartidaApuntar(BaseModel):
    partida_id: int
    telefono: str

# Eventos de inicio
@app.on_event("startup")
async def startup_event():
    """Inicializa la base de datos al arrancar la aplicación"""
    try:
        settings.validate()
        init_database()
        print("✅ Aplicación iniciada correctamente")
    except Exception as e:
        print(f"❌ Error al iniciar la aplicación: {e}")
        raise

# ============= ENDPOINTS =============

@app.get("/", response_class=HTMLResponse)
async def landing_page(request: Request):
    """Landing page con información sobre los endpoints disponibles"""
    return templates.TemplateResponse("landing.html", {"request": request})

@app.get("/app", response_class=HTMLResponse)
async def app_page(request: Request):
    """Página principal de la aplicación"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/info")
async def get_info():
    """Endpoint de información: devuelve estadísticas de la base de datos"""
    info = get_database_info()
    return {
        "status": "ok",
        "message": "API de Padel funcionando correctamente",
        "database_info": info
    }

@app.get("/api/usuarios")
async def get_usuarios(db: Session = Depends(get_db)):
    """Obtiene todos los usuarios registrados"""
    usuarios = db.query(Usuario).all()
    return {
        "total": len(usuarios),
        "usuarios": [
            {
                "id": u.id,
                "telefono": u.telefono,
                "nombre": u.nombre,
                "ultimos_4_digitos": u.telefono[-4:]
            }
            for u in usuarios
        ]
    }

@app.post("/api/usuarios/buscar")
async def buscar_usuario(busqueda: UsuarioBusqueda, db: Session = Depends(get_db)):
    """Busca un usuario por los últimos 4 dígitos de su teléfono"""
    usuarios = db.query(Usuario).filter(
        Usuario.telefono.like(f"%{busqueda.ultimos_digitos}")
    ).all()
    
    if not usuarios:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    return {
        "encontrados": len(usuarios),
        "usuarios": [
            {
                "id": u.id,
                "telefono": u.telefono,
                "nombre": u.nombre
            }
            for u in usuarios
        ]
    }

@app.post("/api/usuarios/guardar-nombre")
async def guardar_nombre(datos: UsuarioNombre, db: Session = Depends(get_db)):
    """Guarda el nombre de un usuario"""
    usuario = db.query(Usuario).filter(Usuario.telefono == datos.telefono).first()
    
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    usuario.nombre = datos.nombre
    db.commit()
    
    return {
        "status": "success",
        "message": "Nombre guardado correctamente",
        "usuario": {
            "telefono": usuario.telefono,
            "nombre": usuario.nombre
        }
    }

@app.get("/api/lugares")
async def get_lugares(db: Session = Depends(get_db)):
    """Obtiene todos los lugares disponibles"""
    lugares = db.query(Lugar).all()
    return {
        "total": len(lugares),
        "lugares": [{"id": l.id, "nombre": l.nombre} for l in lugares]
    }

@app.get("/api/partidas")
async def get_partidas(
    futuras: bool = True,
    db: Session = Depends(get_db)
):
    """Obtiene las partidas (futuras o pasadas)"""
    ahora = datetime.now()
    
    if futuras:
        partidas = db.query(Partida).filter(Partida.fecha >= ahora).order_by(Partida.fecha).all()
    else:
        partidas = db.query(Partida).filter(Partida.fecha < ahora).order_by(Partida.fecha.desc()).all()
    
    return {
        "total": len(partidas),
        "partidas": [
            {
                "id": p.id,
                "lugar": p.lugar,
                "fecha": p.fecha.strftime("%Y-%m-%d"),
                "hora": p.hora.strftime("%H:%M"),
                "jugadores": [j for j in [p.jugador1, p.jugador2, p.jugador3, p.jugador4] if j],
                "plazas_libres": 4 - len([j for j in [p.jugador1, p.jugador2, p.jugador3, p.jugador4] if j]),
                "creador": p.creador,
                "completa": all([p.jugador1, p.jugador2, p.jugador3, p.jugador4])
            }
            for p in partidas
        ]
    }

@app.post("/api/partidas")
async def crear_partida(partida: PartidaCreate, db: Session = Depends(get_db)):
    """Crea una nueva partida"""
    usuario = db.query(Usuario).filter(Usuario.telefono == partida.telefono_creador).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    lugar = db.query(Lugar).filter(Lugar.nombre == partida.lugar).first()
    if not lugar:
        raise HTTPException(status_code=404, detail="Lugar no encontrado")
    
    try:
        fecha = datetime.strptime(partida.fecha, "%Y-%m-%d")
        hora = datetime.strptime(partida.hora, "%H:%M").time()
        
        nueva_partida = Partida(
            lugar=partida.lugar,
            fecha=fecha,
            hora=hora,
            jugador1=partida.telefono_creador,
            jugador2=None,
            jugador3=None,
            jugador4=None,
            creador=partida.telefono_creador
        )
        
        db.add(nueva_partida)
        db.commit()
        db.refresh(nueva_partida)
        
        return {
            "status": "success",
            "message": "Partida creada correctamente",
            "partida": {
                "id": nueva_partida.id,
                "lugar": nueva_partida.lugar,
                "fecha": nueva_partida.fecha.strftime("%Y-%m-%d"),
                "hora": nueva_partida.hora.strftime("%H:%M")
            }
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail="Formato de fecha u hora incorrecto")

@app.post("/api/partidas/apuntar")
async def apuntar_partida(apuntar: PartidaApuntar, db: Session = Depends(get_db)):
    """Apunta un usuario a una partida existente"""
    partida = db.query(Partida).filter(Partida.id == apuntar.partida_id).first()
    if not partida:
        raise HTTPException(status_code=404, detail="Partida no encontrada")
    
    usuario = db.query(Usuario).filter(Usuario.telefono == apuntar.telefono).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    jugadores = [partida.jugador1, partida.jugador2, partida.jugador3, partida.jugador4]
    if apuntar.telefono in jugadores:
        raise HTTPException(status_code=400, detail="Ya estás apuntado en esta partida")
    
    if not partida.jugador2:
        partida.jugador2 = apuntar.telefono
    elif not partida.jugador3:
        partida.jugador3 = apuntar.telefono
    elif not partida.jugador4:
        partida.jugador4 = apuntar.telefono
    else:
        raise HTTPException(status_code=400, detail="La partida está completa")
    
    db.commit()
    
    return {
        "status": "success",
        "message": "Te has apuntado correctamente a la partida",
        "partida_id": partida.id
    }

@app.delete("/api/partidas/{partida_id}")
async def eliminar_partida(
    partida_id: int,
    telefono: str,
    db: Session = Depends(get_db)
):
    """Elimina una partida (solo el creador puede hacerlo)"""
    partida = db.query(Partida).filter(Partida.id == partida_id).first()
    
    if not partida:
        raise HTTPException(status_code=404, detail="Partida no encontrada")
    
    if partida.creador != telefono:
        raise HTTPException(
            status_code=403,
            detail="Solo el creador de la partida puede eliminarla"
        )
    
    db.delete(partida)
    db.commit()
    
    return {
        "status": "success",
        "message": "Partida eliminada correctamente"
    }

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Endpoint principal del chatbot: procesa mensajes y devuelve respuestas"""
    try:
        response = chat_with_bot(
            user_message=request.message,
            conversation_history=request.conversation_history
        )
        return ChatResponse(response=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check para verificar que la API está funcionando"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
