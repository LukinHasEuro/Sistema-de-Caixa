@echo off
title Sistema de Vendas - Iniciando...
cls

echo ======================================================
echo           SISTEMA DE CAIXA E GERENCIAMENTO
echo ======================================================
echo.

echo [OK] Abrindo Telas do Sistema...

start http://127.0.0.1:5000/telao

timeout /t 2 >nul
start http://127.0.0.1:5000/cozinha/

timeout /t 2 >nul
start http://127.0.0.1:5000/admin/
start "" "backups"

:: 4. Inicia o Flask
echo.
echo ------------------------------------------------------
echo    SERVIDOR RODANDO EM: http://127.0.0.1:5000
echo    NAO FECHE ESTA JANELA!
echo ------------------------------------------------------
echo.

py app.py
pause