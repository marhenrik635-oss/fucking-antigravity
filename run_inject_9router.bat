@echo off
title Inject Accounts to 9Router
cd /d %~dp0
echo =======================================================
echo   Injecting Activated Antigravity Accounts to 9Router
echo =======================================================
"%LOCALAPPDATA%\Programs\Python\Python314\python.exe" inject_to_9router.py
pause
