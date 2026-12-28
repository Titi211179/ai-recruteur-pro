#!/bin/sh
# Lancement sur macOS et Linux : sh lancer.sh
cd "$(dirname "$0")" || exit 1
python3 -c "import sys; sys.exit(sys.version_info < (3, 12))" || { echo "Python 3.12 ou plus récent est nécessaire : https://www.python.org"; exit 1; }
if [ ! -f .venv/installe-v83.ok ]; then
  python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt || exit 1
  touch .venv/installe-v83.ok
fi
exec .venv/bin/python -m streamlit run AI-Recruteur-Pro-V83.py --server.address localhost --browser.gatherUsageStats false "$@"
