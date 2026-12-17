@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" set "PATH=%CD%\.venv\Scripts;%PATH%"
if exist "..\tmp\ciqlibs" set "PYTHONPATH=%CD%\..\tmp\ciqlibs;%PYTHONPATH%"
if not exist models\classifier.joblib (
 python -m src.restore || exit /b 1
)
python launch.py
