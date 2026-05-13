#!/usr/bin/env bash
# Setup veloce per il repo Taskmanager API (Python).
# Crea il virtual env, installa le dipendenze di runtime e di dev,
# copia local.settings.json se non esiste.

set -euo pipefail

echo ">> Creazione virtual environment .venv ..."
python3 -m venv .venv

echo ">> Attivazione venv ..."
# shellcheck disable=SC1091
source .venv/bin/activate

echo ">> Upgrade pip ..."
pip install --quiet --upgrade pip

echo ">> Installazione dipendenze ..."
pip install --quiet -r requirements.txt
pip install --quiet pytest pytest-cov ruff

if [ ! -f local.settings.json ]; then
    cp local.settings.json.example local.settings.json
    echo ">> Creato local.settings.json"
fi

echo ""
echo "Setup completato."
echo ""
echo "Per attivare il venv:    source .venv/bin/activate"
echo "Per lanciare i test:     pytest --cov=. --cov-fail-under=70"
echo "Per avviare la Function: func start"
