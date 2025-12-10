# 📋 INSTRUCCIONES PARA JUAN - PROYECTO PADEL APP

Hola Juan, aquí tienes todo listo para ejecutar tu proyecto de pádel. 🎾

## 📦 Lo que tienes

He generado un proyecto completo con:
- ✅ Backend FastAPI con 11 endpoints REST
- ✅ Frontend HTML/CSS/JS moderno
- ✅ Chatbot con OpenAI integrado
- ✅ Base de datos SQLite con tus 3 archivos Excel
- ✅ Docker y Docker Compose configurados
- ✅ Scripts automáticos de inicio
- ✅ Documentación completa

## 🚀 PASOS PARA EJECUTAR EN TU WINDOWS

### 1️⃣ Ubicar el Proyecto

El proyecto está en:
```
C:\Users\juaji\FORMACION\PROYECTO_API_PADEL\claude2\padel_app\
```

O donde hayas descargado la carpeta `padel_app`.

### 2️⃣ Obtener tu API Key de OpenAI

1. Ve a: https://platform.openai.com/api-keys
2. Inicia sesión (o crea cuenta si no tienes)
3. Haz clic en "Create new secret key"
4. Copia la key (empieza con `sk-proj-...`)
5. ⚠️ IMPORTANTE: Guárdala, no la podrás ver de nuevo

### 3️⃣ Configurar el .env

Abre PowerShell o CMD en la carpeta del proyecto:

```bash
# Navegar al proyecto
cd C:\Users\juaji\FORMACION\PROYECTO_API_PADEL\claude2\padel_app

# Copiar el archivo de ejemplo
copy .env.example .env

# Editar con tu editor favorito
code .env        # Si tienes VS Code
# O
notepad .env     # Con Notepad
```

El archivo .env debe quedar así:
```
OPENAI_API_KEY=sk-proj-TU_KEY_REAL_AQUI
DATABASE_URL=sqlite:///./padel.db
```

### 4️⃣ Ejecutar la Aplicación

Tienes 3 opciones:

#### OPCIÓN A: Script Automático (MÁS FÁCIL) ⭐

Solo haz doble clic en el archivo:
```
start.bat
```

O desde PowerShell/CMD:
```bash
.\start.bat
```

Este script:
- ✅ Crea el entorno virtual automáticamente
- ✅ Instala todas las dependencias
- ✅ Verifica que tengas el .env configurado
- ✅ Arranca la aplicación

#### OPCIÓN B: Manual con tu Entorno Conda "API"

Ya tienes un entorno Conda llamado "API", puedes usarlo:

```bash
# Activar tu entorno
conda activate API

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar
python main.py
```

#### OPCIÓN C: Con Docker

Si tienes Docker instalado:

```bash
# Construir y ejecutar
docker-compose up --build

# Para parar: Ctrl+C
# Para eliminar: docker-compose down
```

### 5️⃣ Acceder a la Aplicación

Una vez iniciada, abre tu navegador Chrome/Edge/Firefox:

**URLs importantes:**
- 🎾 **Aplicación Principal**: http://localhost:8000/app
- 📖 **Documentación API**: http://localhost:8000/docs
- 🏠 **Landing Page**: http://localhost:8000/

### 6️⃣ Usar la Aplicación

#### A. Identificarse
1. En la página principal verás dos opciones:
   - Escribe los últimos 4 dígitos de tu teléfono
   - O selecciona tu número completo de la lista

2. Haz clic en "Buscar" o selecciona de la lista

#### B. Ver Partidas
1. Automáticamente verás las partidas futuras
2. Usa los botones "Futuras" o "Pasadas" para filtrar
3. Verás:
   - Lugar, fecha y hora
   - Jugadores apuntados (por últimos 4 dígitos)
   - Plazas libres disponibles

#### C. Crear Nueva Partida
1. Haz clic en la pestaña "➕ Crear Partida"
2. Selecciona:
   - 📍 Lugar (de la lista de 6 lugares)
   - 📅 Fecha (en el calendario)
   - 🕐 Hora (en formato 24h)
3. Haz clic en "Crear Partida"

#### D. Apuntarse a una Partida
1. En la lista de partidas futuras
2. Si hay plazas libres, verás el botón "Apuntarme"
3. Haz clic y listo

#### E. Eliminar una Partida
- Solo verás el botón "Eliminar" en TUS partidas (las que creaste)
- Las partidas de otros usuarios no se pueden eliminar

#### F. Usar el Chatbot 🤖
1. Haz clic en "🤖 Chatbot IA"
2. Escribe preguntas como:
   - "¿Qué partidas hay esta semana?"
   - "¿Cuáles son los lugares disponibles?"
   - "¿Hay partidas con plazas libres?"
   - "¿Cuántos jugadores hay en total?"

## 🔧 Solución de Problemas

### Problema: "No module named 'fastapi'"
**Solución:**
```bash
pip install -r requirements.txt
```

### Problema: "OPENAI_API_KEY no está configurada"
**Solución:**
1. Verifica que existe el archivo `.env` (no `.env.example`)
2. Abre `.env` y verifica que tenga tu API key
3. NO debe tener espacios: `OPENAI_API_KEY=sk-proj-...`

### Problema: "Port 8000 already in use"
**Solución:**
```bash
# Ver qué está usando el puerto
netstat -ano | findstr :8000

# Matar el proceso (reemplaza PID con el número que sale)
taskkill /PID 12345 /F
```

### Problema: Los archivos Excel no se cargan
**Solución:**
Verifica que están en la ruta correcta:
```
padel_app/
└── data/
    ├── LISTADO_TELEFONOS.xlsx
    ├── LISTADO_LUGARES.xlsx
    └── partidas.xlsx
```

### Problema: Error de SQLAlchemy
**Solución:**
```bash
# Instalar específicamente
pip install sqlalchemy==2.0.23
```

## 📱 Datos de Prueba

El sistema ya viene cargado con:
- **86 usuarios** (números de teléfono)
- **6 lugares** para jugar pádel
- **4 partidas** de ejemplo

Puedes usar cualquier número de teléfono que aparezca en el Excel.

## 🐳 Subir a DockerHub (Opcional)

Si quieres compartir tu app:

```bash
# 1. Construir imagen
docker build -t tu-usuario-dockerhub/padel-app:latest .

# 2. Login en DockerHub
docker login

# 3. Push
docker push tu-usuario-dockerhub/padel-app:latest
```

## 📊 Verificar que Todo Funciona

Checklist rápido:

- [ ] Servidor arranca sin errores
- [ ] http://localhost:8000/ carga la landing page
- [ ] http://localhost:8000/app carga la aplicación
- [ ] http://localhost:8000/docs muestra Swagger UI
- [ ] Puedes identificarte con un teléfono
- [ ] Se cargan las partidas
- [ ] Puedes crear una nueva partida
- [ ] El chatbot responde preguntas

## 🎉 ¡Listo!

Si todo funciona, ya tienes tu aplicación de pádel con IA completamente operativa.

## 📞 Si Necesitas Ayuda

Los archivos importantes para debugging:
- `main.py` - Código principal de la API
- `app/database.py` - Gestión de base de datos
- `app/chatbot.py` - Integración con OpenAI
- `static/js/app.js` - Lógica del frontend

La consola donde ejecutaste la app te mostrará todos los errores.

## 🎾 Disfruta tu App

¡Ya está todo listo! Ahora puedes gestionar tus partidas de pádel con ayuda de IA.

**¡A jugar! 🎾**

---

**P.D.**: Recuerda que la API key de OpenAI tiene costo según el uso. El modelo que uso es `gpt-4o-mini` que es muy económico, pero mantén un ojo en tu consumo en https://platform.openai.com/usage
