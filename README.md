# 🎾 Padel App - Asistente Inteligente para Gestión de Partidas

Aplicación web completa con API REST y chatbot IA para gestionar partidas de pádel.

## 📋 Características

- 🤖 **Chatbot con IA (OpenAI)**: Asistente virtual para consultas sobre partidas, lugares y jugadores
- 📱 **Identificación de usuarios**: Por teléfono o últimos 4 dígitos
- 🎾 **Gestión de partidas**: Crear, consultar y eliminar partidas
- 🏟️ **Lugares disponibles**: Listado de instalaciones de pádel
- 🔐 **Control de permisos**: Solo el creador puede eliminar sus partidas
- 📊 **Base de datos SQLite**: Almacenamiento persistente de datos
- 🐳 **Dockerizado**: Fácil despliegue con Docker

## 🚀 Instalación y Ejecución

### Opción 1: Ejecución Local (sin Docker)

#### Requisitos
- Python 3.11+
- pip

#### Pasos

1. **Clonar el repositorio**
```bash
git clone <tu-repositorio>
cd padel_app
```

2. **Crear entorno virtual (opcional pero recomendado)**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Configurar variables de entorno**
```bash
# Copiar el archivo de ejemplo
cp .env.example .env

# Editar .env y añadir tu API key de OpenAI
# OPENAI_API_KEY=tu-api-key-aqui
```

5. **Ejecutar la aplicación**
```bash
python main.py
```

6. **Acceder a la aplicación**
- Aplicación web: http://localhost:8000/app
- Documentación API: http://localhost:8000/docs
- Landing page: http://localhost:8000/

### Opción 2: Con Docker

#### Requisitos
- Docker
- Docker Compose

#### Pasos

1. **Configurar variables de entorno**
```bash
# Crear archivo .env con tu API key
echo "OPENAI_API_KEY=tu-api-key-aqui" > .env
```

2. **Construir y ejecutar**
```bash
docker-compose up --build
```

3. **Acceder a la aplicación**
- Aplicación web: http://localhost:8000/app
- Documentación API: http://localhost:8000/docs

### Subir Imagen a DockerHub

```bash
# 1. Construir la imagen
docker build -t tu-usuario/padel-app:latest .

# 2. Login en DockerHub
docker login

# 3. Subir imagen
docker push tu-usuario/padel-app:latest

# 4. Ejecutar desde DockerHub
docker run -p 8000:8000 -e OPENAI_API_KEY=tu-api-key tu-usuario/padel-app:latest
```

## 📁 Estructura del Proyecto

```
padel_app/
├── app/
│   ├── config.py          # Configuración y variables de entorno
│   ├── database.py        # Modelos y gestión de base de datos
│   └── chatbot.py         # Lógica del chatbot con OpenAI
├── data/
│   ├── LISTADO_TELEFONOS.xlsx
│   ├── LISTADO_LUGARES.xlsx
│   └── partidas.xlsx
├── static/
│   ├── css/
│   │   └── style.css      # Estilos de la aplicación
│   └── js/
│       └── app.js         # Lógica frontend
├── templates/
│   ├── landing.html       # Landing page con documentación
│   └── index.html         # Aplicación principal
├── main.py                # Archivo principal de FastAPI
├── requirements.txt       # Dependencias Python
├── Dockerfile            # Configuración Docker
├── docker-compose.yml    # Orquestación Docker
├── .env.example          # Ejemplo de variables de entorno
├── .gitignore            # Archivos ignorados por Git
└── README.md             # Este archivo
```

## 🔌 Endpoints de la API

### Información
- `GET /` - Landing page con documentación
- `GET /app` - Aplicación web
- `GET /api/info` - Información de la base de datos
- `GET /health` - Health check

### Usuarios
- `GET /api/usuarios` - Lista todos los usuarios
- `POST /api/usuarios/buscar` - Busca usuario por últimos 4 dígitos

### Lugares
- `GET /api/lugares` - Lista lugares disponibles

### Partidas
- `GET /api/partidas?futuras=true` - Lista partidas (futuras/pasadas)
- `POST /api/partidas` - Crea nueva partida
- `POST /api/partidas/apuntar` - Apunta usuario a partida
- `DELETE /api/partidas/{id}?telefono=...` - Elimina partida (solo creador)

### Chatbot
- `POST /api/chat` - Interactúa con el chatbot IA

## 💡 Uso de la Aplicación

### 1. Identificación
- Introduce los últimos 4 dígitos de tu teléfono, o
- Selecciona tu número de la lista desplegable

### 2. Ver Partidas
- Consulta partidas futuras o pasadas
- Ve detalles de jugadores y plazas disponibles
- Apúntate a partidas con plazas libres

### 3. Crear Partida
- Selecciona lugar, fecha y hora
- La partida se crea automáticamente contigo como primer jugador
- Solo tú podrás eliminarla posteriormente

### 4. Chatbot IA
- Pregunta sobre partidas disponibles
- Consulta lugares
- Obtén información sobre jugadores
- Ejemplos:
  - "¿Qué partidas hay esta semana?"
  - "¿Cuáles son los lugares disponibles?"
  - "¿Hay partidas con plazas libres?"

## 🗃️ Base de Datos

La aplicación utiliza SQLite con las siguientes tablas:

### usuarios
- `id`: Integer (PK)
- `telefono`: String (único)
- `nombre`: String (nullable)

### lugares
- `id`: Integer (PK)
- `nombre`: String

### partidas
- `id`: Integer (PK)
- `lugar`: String
- `fecha`: DateTime
- `hora`: Time
- `jugador1`: String (teléfono)
- `jugador2`: String (nullable)
- `jugador3`: String (nullable)
- `jugador4`: String (nullable)
- `creador`: String (teléfono del creador)

## 🔒 Seguridad

- Las API keys se gestionan mediante variables de entorno
- El archivo `.env` está excluido del control de versiones
- Solo el creador puede eliminar sus partidas

## 📝 Notas Importantes

1. **API Key de OpenAI**: Es necesaria para el funcionamiento del chatbot
2. **Datos iniciales**: Se cargan automáticamente desde los archivos Excel en `/data`
3. **Base de datos**: Se crea automáticamente al iniciar la aplicación
4. **Identificación**: Los usuarios se identifican por su número de teléfono

## 🤝 Contribuir

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT.

## 🙋‍♂️ Soporte

Para problemas o preguntas, abre un issue en el repositorio de GitHub.

---

**Desarrollado con ❤️ para la comunidad de pádel**
