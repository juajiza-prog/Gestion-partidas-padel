# 🏗️ ARQUITECTURA DEL SISTEMA - PADEL APP

## 📐 Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENTE (Navegador)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐ │
│  │ Landing Page │  │ Aplicación   │  │  Swagger UI /docs    │ │
│  │   (HTML)     │  │  Principal   │  │   (Auto-generada)    │ │
│  └──────────────┘  └──────────────┘  └──────────────────────┘ │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP/HTTPS
                         │ (localhost:8000)
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      SERVIDOR FASTAPI                            │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                     main.py (FastAPI App)                   │ │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │ │
│  │  │ GET /    │  │ GET /app │  │ API REST │  │ Chatbot  │  │ │
│  │  │ Landing  │  │ Frontend │  │Endpoints │  │ Endpoint │  │ │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────┘  │ │
│  └──────────┬──────────────────────┬──────────────┬───────────┘ │
└─────────────┼──────────────────────┼──────────────┼─────────────┘
              │                      │              │
              ▼                      ▼              ▼
    ┌─────────────────┐   ┌─────────────────┐   ┌──────────────┐
    │ Templates       │   │  app/database.py│   │app/chatbot.py│
    │ (Jinja2)        │   │  (SQLAlchemy)   │   │  (OpenAI)    │
    │ - landing.html  │   │  - Models       │   │  - Chat API  │
    │ - index.html    │   │  - Session      │   │  - Context   │
    └─────────────────┘   └────────┬────────┘   └──────┬───────┘
                                   │                    │
                                   ▼                    ▼
                          ┌─────────────────┐  ┌────────────────┐
                          │  padel.db       │  │  OpenAI API    │
                          │  (SQLite3)      │  │  (GPT-4o-mini) │
                          │  - usuarios     │  │  Cloud Service │
                          │  - lugares      │  └────────────────┘
                          │  - partidas     │
                          └────────┬────────┘
                                   │
                                   │ Inicialización
                                   ▼
                          ┌─────────────────┐
                          │   data/         │
                          │  - telefonos.xlsx│
                          │  - lugares.xlsx  │
                          │  - partidas.xlsx │
                          └─────────────────┘
```

## 🔄 Flujo de Datos

### 1. Inicio de la Aplicación
```
1. main.py se ejecuta
   ↓
2. Carga variables de entorno (.env)
   ↓
3. Valida OPENAI_API_KEY
   ↓
4. database.py inicializa BD
   ↓
5. Lee archivos Excel desde data/
   ↓
6. Crea tablas y carga datos
   ↓
7. FastAPI arranca en puerto 8000
```

### 2. Identificación de Usuario
```
Frontend → POST /api/usuarios/buscar
           ↓
        main.py (endpoint)
           ↓
        database.py (query)
           ↓
        padel.db (SQLite)
           ↓
        Retorna usuario(s)
           ↓
        Frontend almacena teléfono
```

### 3. Ver Partidas
```
Frontend → GET /api/partidas?futuras=true
           ↓
        main.py (endpoint)
           ↓
        database.py (query con filtro fecha)
           ↓
        padel.db (SQLite)
           ↓
        Retorna lista de partidas
           ↓
        Frontend renderiza cards
```

### 4. Crear Partida
```
Frontend → POST /api/partidas
           {lugar, fecha, hora, telefono_creador}
           ↓
        main.py (endpoint)
           ↓
        Valida usuario existe
           ↓
        Valida lugar existe
           ↓
        database.py (insert)
           ↓
        padel.db (nueva partida)
           ↓
        Retorna confirmación
           ↓
        Frontend actualiza vista
```

### 5. Chatbot
```
Frontend → POST /api/chat
           {message, conversation_history}
           ↓
        main.py (endpoint)
           ↓
        chatbot.py
           ↓
        get_context_from_db()
           ├→ database.py (queries)
           └→ padel.db (lee datos)
           ↓
        Construye prompt con contexto
           ↓
        OpenAI API
           ├→ Envía: system + context + mensaje
           └→ Recibe: respuesta generada
           ↓
        Retorna respuesta
           ↓
        Frontend muestra en chat
```

## 🗂️ Estructura de Módulos

### Módulo Principal: `main.py`
```python
FastAPI App
├── Configuración
│   ├── Inicialización FastAPI
│   ├── Montaje de archivos estáticos
│   └── Templates Jinja2
│
├── Eventos
│   └── startup_event()
│       └── init_database()
│
├── Endpoints Web
│   ├── GET /          → landing.html
│   └── GET /app       → index.html
│
├── Endpoints API - Info
│   ├── GET /api/info  → estadísticas BD
│   └── GET /health    → health check
│
├── Endpoints API - Usuarios
│   ├── GET /api/usuarios
│   └── POST /api/usuarios/buscar
│
├── Endpoints API - Lugares
│   └── GET /api/lugares
│
├── Endpoints API - Partidas
│   ├── GET /api/partidas
│   ├── POST /api/partidas
│   ├── POST /api/partidas/apuntar
│   └── DELETE /api/partidas/{id}
│
└── Endpoints API - Chatbot
    └── POST /api/chat
```

### Módulo Base de Datos: `app/database.py`
```python
Database Module
├── Configuración SQLAlchemy
│   ├── engine
│   ├── SessionLocal
│   └── Base
│
├── Modelos ORM
│   ├── Usuario(Base)
│   ├── Lugar(Base)
│   └── Partida(Base)
│
├── Funciones
│   ├── init_database()
│   │   ├── Crea tablas
│   │   ├── Lee Excel
│   │   └── Inserta datos
│   ├── get_db()
│   │   └── Dependencia para sesiones
│   └── get_database_info()
│       └── Estadísticas para chatbot
```

### Módulo Chatbot: `app/chatbot.py`
```python
Chatbot Module
├── Cliente OpenAI
│   └── client = OpenAI(api_key)
│
├── Funciones
│   ├── get_context_from_db()
│   │   ├── Obtiene estadísticas
│   │   ├── Lista lugares
│   │   ├── Lista partidas futuras
│   │   └── Lista partidas pasadas
│   └── chat_with_bot()
│       ├── Obtiene contexto
│       ├── Construye mensajes
│       ├── Llama a OpenAI API
│       └── Retorna respuesta
```

### Frontend: `static/js/app.js`
```javascript
App.js
├── Estado Global
│   ├── usuarioActual
│   └── conversationHistory
│
├── Gestión de Usuarios
│   ├── cargarUsuarios()
│   ├── buscarUsuario()
│   ├── seleccionarUsuario()
│   ├── identificarUsuario()
│   └── cerrarSesion()
│
├── Gestión de Tabs
│   └── cambiarTab()
│
├── Gestión de Lugares
│   └── cargarLugares()
│
├── Gestión de Partidas
│   ├── cargarPartidas()
│   ├── crearPartidaCard()
│   ├── crearPartida()
│   ├── apuntarsePartida()
│   └── eliminarPartida()
│
├── Chatbot
│   ├── enviarMensaje()
│   └── agregarMensaje()
│
└── Utilidades
    └── mostrarAlerta()
```

## 🔐 Seguridad y Configuración

### Variables de Entorno (`.env`)
```
OPENAI_API_KEY=sk-proj-xxxxx
DATABASE_URL=sqlite:///./padel.db
```

### Gestión de Configuración
```python
app/config.py
├── Carga dotenv
├── Clase Settings
│   ├── OPENAI_API_KEY
│   └── DATABASE_URL
└── validate()
    └── Verifica API key existe
```

## 🐳 Containerización

### Docker
```dockerfile
Dockerfile
├── FROM python:3.11-slim
├── WORKDIR /app
├── COPY requirements.txt
├── RUN pip install
├── COPY .
├── EXPOSE 8000
└── CMD uvicorn main:app
```

### Docker Compose
```yaml
docker-compose.yml
├── services:
│   └── padel-app:
│       ├── build: .
│       ├── ports: 8000:8000
│       ├── volumes:
│       │   ├── ./data
│       │   └── ./padel.db
│       └── environment:
│           └── OPENAI_API_KEY
```

## 📊 Modelo de Datos

### Tabla: usuarios
```sql
CREATE TABLE usuarios (
    id INTEGER PRIMARY KEY,
    telefono VARCHAR UNIQUE NOT NULL,
    nombre VARCHAR NULL
)
```

### Tabla: lugares
```sql
CREATE TABLE lugares (
    id INTEGER PRIMARY KEY,
    nombre VARCHAR NOT NULL
)
```

### Tabla: partidas
```sql
CREATE TABLE partidas (
    id INTEGER PRIMARY KEY,
    lugar VARCHAR NOT NULL,
    fecha DATETIME NOT NULL,
    hora TIME NOT NULL,
    jugador1 VARCHAR NOT NULL,
    jugador2 VARCHAR NULL,
    jugador3 VARCHAR NULL,
    jugador4 VARCHAR NULL,
    creador VARCHAR NOT NULL
)
```

## 🔄 Ciclo de Vida de una Request

### Ejemplo: Crear Partida
```
1. Usuario rellena formulario
   ↓
2. JavaScript captura submit
   ↓
3. fetch() POST a /api/partidas
   ↓
4. FastAPI recibe request
   ↓
5. Valida datos con Pydantic
   ↓
6. get_db() crea sesión
   ↓
7. Query verifica usuario existe
   ↓
8. Query verifica lugar existe
   ↓
9. Parse fecha y hora
   ↓
10. Crea objeto Partida
   ↓
11. db.add() + db.commit()
   ↓
12. Retorna JSON con partida creada
   ↓
13. JavaScript recibe respuesta
   ↓
14. Muestra alerta de éxito
   ↓
15. Recarga lista de partidas
```

## 🎯 Patrones de Diseño Utilizados

### 1. Repository Pattern
- `database.py` actúa como repositorio
- Abstrae acceso a datos
- Facilita testing y mantenimiento

### 2. Dependency Injection
- FastAPI `Depends(get_db)`
- Inyecta sesión de BD en endpoints
- Gestión automática de recursos

### 3. MVC (Model-View-Controller)
- **Model**: `database.py` (modelos SQLAlchemy)
- **View**: `templates/` y `static/`
- **Controller**: `main.py` (endpoints)

### 4. Service Layer
- `chatbot.py` como capa de servicio
- Separa lógica de negocio
- Reutilizable desde múltiples endpoints

## 🚀 Escalabilidad

### Posibles Mejoras Futuras
```
1. Base de Datos
   - Migrar a PostgreSQL
   - Añadir Redis para caché
   - Implementar índices optimizados

2. Backend
   - Separar en microservicios
   - Añadir sistema de colas
   - Implementar WebSockets

3. Frontend
   - Migrar a React/Vue
   - Implementar SSR
   - PWA con offline support

4. Infraestructura
   - Kubernetes para orquestación
   - Load balancer
   - CI/CD pipeline

5. Seguridad
   - Autenticación JWT
   - Rate limiting
   - Encriptación de datos sensibles
```

## 📈 Métricas de Performance

### Tiempos Estimados
- Inicio de servidor: ~2-3 segundos
- Carga de datos Excel: ~1 segundo
- Request simple GET: ~10-50ms
- Request con BD: ~50-100ms
- Request chatbot: ~1-3 segundos (depende de OpenAI)

### Recursos
- RAM en uso: ~50-100MB
- CPU en idle: ~1-2%
- Tamaño BD: ~50KB (con datos iniciales)
- Tamaño imagen Docker: ~500MB

---

**Esta arquitectura está diseñada para ser:**
- ✅ Simple y comprensible
- ✅ Fácil de mantener
- ✅ Escalable
- ✅ Production-ready
