@echo off
cd /d "%~dp0"
title AI Recruteur Pro
where python >nul 2>nul || (echo Python est introuvable. Installez Python 3.12 ou plus recent depuis https://www.python.org en cochant "Add Python to PATH". & pause & exit /b 1)
python -c "import sys; sys.exit(sys.version_info < (3, 12))" || (echo Votre Python est trop ancien. Installez Python 3.12 ou plus recent depuis https://www.python.org puis supprimez le dossier .venv s'il existe. & pause & exit /b 1)
if not exist ".venv\installe-v83.ok" (
  echo Premiere installation : cela peut prendre plusieurs minutes...
  python -m venv .venv || (pause & exit /b 1)
  ".venv\Scripts\python" -m pip install --disable-pip-version-check -r requirements.txt || (echo Installation interrompue. Verifiez la connexion Internet puis relancez. & pause & exit /b 1)
  echo ok> ".venv\installe-v83.ok"
)
".venv\Scripts\python" -m streamlit run "AI-Recruteur-Pro-V83.py" --server.address localhost --browser.gatherUsageStats false %*
pause
