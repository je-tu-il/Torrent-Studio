@echo off
cd /d "%~dp0"
if exist "venv\Scripts\python.exe" (set "PY=venv\Scripts\python.exe") else (set "PY=python")
"%PY%" file_association.py
echo Les fichiers .torrent et liens magnet s ouvrent maintenant avec Torrent Studio.
pause
