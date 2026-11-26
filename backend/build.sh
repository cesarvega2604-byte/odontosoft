#!/usr/bin/env bash
set -euo pipefail

# Render Web Service (Root Directory: backend)
cd "$(dirname "$0")"

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo "Dependencias de OdontoSoft instaladas."
echo "La base de datos y sus migraciones se preparan siguiendo DEPLOY_README.txt."
echo "No se ejecutan SQL automáticamente: el esquema clínico requiere migraciones ordenadas y respaldo."
