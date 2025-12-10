# 🚀 GUÍA DE INICIO RÁPIDO - PADEL APP

## ⚡ Inicio Rápido (5 minutos)

### Paso 1: Obtener API Key de OpenAI

1. Ve a https://platform.openai.com/
2. Crea una cuenta o inicia sesión
3. Ve a "API Keys" en el menú
4. Crea una nueva API key y cópiala

### Paso 2: Configurar el Proyecto

**Windows:**
```bash
# 1. Copia el archivo de ejemplo
copy .env.example .env

# 2. Edita .env con tu editor favorito (Notepad, VSCode, etc.)
notepad .env

# 3. Pega tu API key donde dice "tu-api-key-aqui"
OPENAI_API_KEY=sk-proj-...tu-key-real...

# 4. Guarda y cierra
```

**Linux/Mac:**
```bash
# 1. Copia el archivo de ejemplo
cp .env.example .env

# 2. Edita .env
nano .env  # o vim, gedit, code, etc.

# 3. Pega tu API key
OPENAI_API_KEY=sk-proj-...tu-key-real...

# 4. Guarda (Ctrl+O, Enter, Ctrl+X en nano)
```

### Paso 3: Ejecutar la Aplicación

**Opción A: Script Automático (Recomendado)**

Windows:
```bash
# Doble clic en start.bat
# O desde CMD/PowerShell:
start.bat
```

Linux/Mac:
```bash
./start.sh
```

**Opción B: Manual**

```bash
# 1. Crear entorno virtual (primera vez)
python -m venv venv

# 2. Activar entorno virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Instalar dependencias (primera vez)
pip install -r requirements.txt

# 4. Ejecutar
python main.py
```

### Paso 4: Acceder a la Aplicación

Abre tu navegador y ve a:
- **Aplicación**: http://localhost:8000/app
- **Documentación**: http://localhost:8000/docs
- **Landing**: http://localhost:8000/

## 🎮 Cómo Usar la Aplicación

### 1. Identificarse
- Introduce los últimos 4 dígitos de tu teléfono (ejemplo: 1234)
- O selecciona tu número completo de la lista

### 2. Ver Partidas
- Haz clic en la pestaña "Partidas"
- Usa los botones "Futuras" o "Pasadas"
- Apúntate a partidas con plazas libres haciendo clic en "Apuntarme"

### 3. Crear Partida
- Haz clic en "Crear Partida"
- Selecciona:
  - 📍 Lugar
  - 📅 Fecha
  - 🕐 Hora
- Haz clic en "Crear Partida"

### 4. Chatbot
- Haz clic en "Chatbot IA"
- Escribe preguntas como:
  - "¿Qué partidas hay disponibles?"
  - "¿Cuáles son los lugares?"
  - "¿Hay partidas con plazas libres esta semana?"

## 🐳 Con Docker

Si prefieres usar Docker:

```bash
# 1. Asegúrate de tener el archivo .env configurado

# 2. Ejecutar
docker-compose up --build

# 3. Acceder a http://localhost:8000/app
```

Para subir a DockerHub:

```bash
# 1. Construir
docker build -t tu-usuario/padel-app:latest .

# 2. Login
docker login

# 3. Push
docker push tu-usuario/padel-app:latest
```

## ❓ Solución de Problemas

### Error: "OPENAI_API_KEY no está configurada"
- Verifica que el archivo `.env` existe
- Verifica que contiene: `OPENAI_API_KEY=tu-key-real`
- Asegúrate de no tener espacios extras

### Error: "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### Error: "Port 8000 already in use"
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <numero-pid> /F

# Linux/Mac
lsof -i :8000
kill -9 <pid>
```

### La base de datos no se carga
- Verifica que la carpeta `data/` contiene los archivos Excel
- Elimina `padel.db` y reinicia la aplicación

## 📱 Datos de Prueba

La aplicación viene con datos de ejemplo:
- 86 usuarios (números de teléfono)
- 6 lugares disponibles
- 4 partidas de ejemplo

Puedes probar con cualquier teléfono que termine en:
- 1234, 5678, 9012, etc. (busca en la lista)

## 📞 Contacto y Soporte

Si tienes problemas:
1. Revisa el README.md completo
2. Verifica los logs en la consola
3. Abre un issue en GitHub

## 🎉 ¡Listo!

Ya puedes empezar a gestionar tus partidas de pádel con IA.

**Disfruta de tu aplicación** 🎾
