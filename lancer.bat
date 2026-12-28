@echo off
cd /d "%~dp0"
title AI Recruteur Pro
setlocal
set "incomplet="
for %%F in (AI-Recruteur-Pro-v80-full_V61.py requirements.txt controle.py veille.py projection.py parcours.py modeles.py transfert.py vocabulaire.py rome.csv) do (
  if not exist "%%F" (
    echo Fichier manquant : %%F
    set "incomplet=1"
  )
)
if defined incomplet (
  echo Extrayez tout le ZIP dans un nouveau dossier et relancez le fichier BAT.
  echo https://github.com/Titi211179/ai-recruteur-pro/archive/refs/heads/main.zip
  pause
  exit /b 1
)
where python >nul 2>nul || (echo Python est introuvable. Installez Python 3.11 ou plus recent depuis https://www.python.org en cochant "Add Python to PATH". & pause & exit /b 1)
if not exist ".venv\installe.ok" (
  echo Premiere installation : cela peut prendre plusieurs minutes...
  python -m venv .venv || (pause & exit /b 1)
  ".venv\Scripts\python" -m pip install --disable-pip-version-check -r requirements.txt || (echo Installation interrompue. Verifiez la connexion Internet puis relancez. & pause & exit /b 1)
  echo ok> ".venv\installe.ok"
)
".venv\Scripts\python" -m streamlit run "AI-Recruteur-Pro-v80-full_V61.py" --server.address localhost --browser.gatherUsageStats false %*
pause
