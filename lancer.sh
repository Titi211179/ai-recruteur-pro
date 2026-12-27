#!/bin/sh
# Lancement sur macOS et Linux : sh lancer.sh
cd "$(dirname "$0")" || exit 1
if [ ! -f .venv/installe.ok ]; then
  python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt || exit 1
  touch .venv/installe.ok
fi
exec .venv/bin/python -m streamlit run AI-Recruteur-Pro-v80-full_V47C.py --server.address localhost --browser.gatherUsageStats false "$@"
