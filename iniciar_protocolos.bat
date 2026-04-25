@echo off
title Gerador de Protocolos

echo Instalando dependencias (caso necessario)...
python -m pip install -r requirements.txt

echo.
echo Iniciando o Gerador de Protocolos...
python -m streamlit run app.py

pause
