from openai import OpenAI
from app.config import settings
from app.database import SessionLocal, Usuario, Lugar, Partida
from datetime import datetime

client = OpenAI(api_key=settings.OPENAI_API_KEY)

def get_context_from_db():
    """Obtiene el contexto actual de la base de datos"""
    db = SessionLocal()
    try:
        # Obtener estadísticas
        total_usuarios = db.query(Usuario).count()
        total_lugares = db.query(Lugar).count()
        total_partidas = db.query(Partida).count()
        
        # Obtener lugares disponibles
        lugares = [l.nombre for l in db.query(Lugar).all()]
        
        # Obtener partidas futuras y pasadas
        ahora = datetime.now()
        partidas_futuras = db.query(Partida).filter(Partida.fecha >= ahora).all()
        partidas_pasadas = db.query(Partida).filter(Partida.fecha < ahora).all()
        
        # Formatear información de partidas futuras
        info_futuras = []
        for p in partidas_futuras:
            jugadores = [j for j in [p.jugador1, p.jugador2, p.jugador3, p.jugador4] if j]
            plazas_libres = 4 - len(jugadores)
            info_futuras.append(
                f"ID: {p.id}, Lugar: {p.lugar}, Fecha: {p.fecha.strftime('%d/%m/%Y')}, "
                f"Hora: {p.hora.strftime('%H:%M')}, Jugadores: {len(jugadores)}/4, "
                f"Plazas libres: {plazas_libres}"
            )
        
        # Formatear información de partidas pasadas
        info_pasadas = []
        for p in partidas_pasadas[:10]:  # Últimas 10
            jugadores = [j for j in [p.jugador1, p.jugador2, p.jugador3, p.jugador4] if j]
            info_pasadas.append(
                f"Lugar: {p.lugar}, Fecha: {p.fecha.strftime('%d/%m/%Y')}, "
                f"Hora: {p.hora.strftime('%H:%M')}, Jugadores: {len(jugadores)}"
            )
        
        context = f"""
INFORMACIÓN DE LA BASE DE DATOS DE PADEL:

ESTADÍSTICAS:
- Total de usuarios registrados: {total_usuarios}
- Total de lugares disponibles: {total_lugares}
- Total de partidas en el sistema: {total_partidas}

LUGARES DISPONIBLES:
{chr(10).join([f"- {l}" for l in lugares])}

PARTIDAS FUTURAS ({len(partidas_futuras)}):
{chr(10).join(info_futuras) if info_futuras else "No hay partidas futuras"}

PARTIDAS PASADAS (últimas 10):
{chr(10).join(info_pasadas) if info_pasadas else "No hay partidas pasadas"}

NOTAS:
- Los usuarios se identifican por su número de teléfono
- Cada partida puede tener hasta 4 jugadores
- Solo el creador de una partida puede eliminarla
- Las partidas futuras pueden tener plazas libres para que se apunten más jugadores
"""
        return context
        
    finally:
        db.close()

def chat_with_bot(user_message: str, conversation_history: list = None):
    """
    Procesa un mensaje del usuario y devuelve la respuesta del chatbot
    
    Args:
        user_message: Mensaje del usuario
        conversation_history: Historial de la conversación (opcional)
    
    Returns:
        Respuesta del chatbot
    """
    try:
        # Obtener contexto de la base de datos
        db_context = get_context_from_db()
        
        # Crear el sistema de mensajes
        system_message = f"""Eres un asistente virtual para una aplicación de pádel. 
Tu función es ayudar a los usuarios con información sobre partidas, lugares y jugadores. 

CONTEXTO GENERAL DE LA BASE DE DATOS:
{db_context}

CONTEXTO DEL USUARIO ACTUAL:
{user_context}

REGLAS IMPORTANTES:
- Usa SIEMPRE la sección "PARTIDAS DEL USUARIO" para responder preguntas del tipo
  "en qué partidas estoy apuntado", "cuál es mi próxima partida", etc.
- NO digas nunca que no tienes acceso a la información de los usuarios: toda la información
  relevante está en el contexto que ves arriba.
- Si no hay partidas futuras para este usuario, díselo claramente.
- Prioriza siempre las partidas FUTURAS frente a las pasadas en tus respuestas.

INSTRUCCIONES GENERALES:
- Responde de manera amigable y concisa.
- Proporciona información basada únicamente en los datos del contexto.
- Si no tienes información suficiente, dilo claramente.



INSTRUCCIONES:
- Responde de manera amigable y concisa y con un tono de humor que no sea grotesco y que todo el mundo acepte como sano.
- Proporciona información basada en los datos de la base de datos
- Si te preguntan sobre partidas, menciona el ID, lugar, fecha, hora y plazas disponibles
- Si te preguntan sobre lugares, lista los disponibles
- Si no tienes información, indícalo claramente
- Puedes sugerir crear nuevas partidas o apuntarse a las existentes

- No inventes partidos ni lugares que no aparezcan en la información proporcionada.
- Siempre que haya partidas futuras, prioriza responder sobre ellas antes que sobre las pasadas.
- Si el usuario habla de "mi próxima partida", busca la siguiente partida futura cronológicamente.
- Una de las situaciones más habituales es que el usuario pregunte por cuales son las partidas a las que está apuntado: Busca en la base de datos para buscar aquellas partidas en las que está apuntado esten o no completas.
- Si el usuario pide cancelar o crear partidas, explícale cómo hacerlo en la app, pero NO digas que tú las modificas directamente.

CONTEXTO DE LA BASE DE DATOS:







"""
        
        # Construir mensajes
        messages = [{"role": "system", "content": system_message}]
        
        # Añadir historial si existe
        if conversation_history:
            messages.extend(conversation_history)
        
        # Añadir mensaje actual
        messages.append({"role": "user", "content": user_message})
        
        # Llamar a la API de OpenAI
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=500,
            temperature=0.7
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        return f"Lo siento, ha ocurrido un error al procesar tu mensaje: {str(e)}"
