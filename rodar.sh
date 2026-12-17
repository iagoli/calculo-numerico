#!/usr/bin/env bash
# Abre o menu principal usando o ambiente virtual do projeto (se existir).
cd "$(dirname "$0")"
if [ -x .venv/bin/python ]; then exec .venv/bin/python main.py; else exec python3 main.py; fi
