@echo off
echo ========================================
echo   PADEL APP - Iniciando aplicacion
echo ========================================
echo.

REM Verificar si existe el entorno virtual
if not exist "venv" (
    echo Creando entorno virtual...
    python -m venv venv
    echo.
)

REM Activar entorno virtual
echo Activando entorno virtual...
call venv\Scripts\activate

REM Instalar dependencias
echo Instalando dependencias...
pip install -r requirements.txt
echo.

REM Verificar archivo .env
if not exist ".env" (
    echo.
    echo ATENCION: No se encuentra el archivo .env
    echo Por favor, copia .env.example a .env y configura tu OPENAI_API_KEY
    echo.
    pause
    exit
)

REM Iniciar aplicacion
echo.
echo ========================================
echo   Iniciando servidor...
echo   Accede a: http://localhost:8000/app
echo ========================================
echo.

python main.py

pause
