#!/bin/bash

echo "========================================"
echo "  PADEL APP - Iniciando aplicación"
echo "========================================"
echo ""

# Verificar si existe el entorno virtual
if [ ! -d "venv" ]; then
    echo "Creando entorno virtual..."
    python3 -m venv venv
    echo ""
fi

# Activar entorno virtual
echo "Activando entorno virtual..."
source venv/bin/activate

# Instalar dependencias
echo "Instalando dependencias..."
pip install -r requirements.txt
echo ""

# Verificar archivo .env
if [ ! -f ".env" ]; then
    echo ""
    echo "ATENCIÓN: No se encuentra el archivo .env"
    echo "Por favor, copia .env.example a .env y configura tu OPENAI_API_KEY"
    echo ""
    read -p "Presiona Enter para continuar..."
    exit 1
fi

# Iniciar aplicación
echo ""
echo "========================================"
echo "  Iniciando servidor..."
echo "  Accede a: http://localhost:8000/app"
echo "========================================"
echo ""

python main.py
