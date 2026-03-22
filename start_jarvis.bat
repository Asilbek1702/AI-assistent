@echo off
:: start_jarvis.bat

:: Optionally set explicit python executable path here (leave empty to auto-detect)
set "PYTHON_PATH=C:\Users\User\AppData\Local\Programs\Python\Python311\python.exe"

:: Заголовок окна
title Jarvis AI Assistant

:: Если PROJECT_PATH не задан, используем папку скрипта
if "%PROJECT_PATH%"=="" set "PROJECT_PATH=%~dp0"
cd /d "%PROJECT_PATH%"

:: Найти рабочую команду Python: если указан PYTHON_PATH — используем его первым,
:: иначе пытаемся py -3, py, затем python.
set "PYTHON_CMD="

if not "%PYTHON_PATH%"=="" (
    "%PYTHON_PATH%" --version >nul 2>&1
    if %ERRORLEVEL%==0 (
        set "PYTHON_CMD=%PYTHON_PATH%"
    )
)

if "%PYTHON_CMD%"=="" (
    where py >nul 2>&1
    if %ERRORLEVEL%==0 (
        py -3 --version >nul 2>&1
        if %ERRORLEVEL%==0 (
            set "PYTHON_CMD=py -3"
        ) else (
            py --version >nul 2>&1
            if %ERRORLEVEL%==0 (
                set "PYTHON_CMD=py"
            )
        )
    )
)

if "%PYTHON_CMD%"=="" (
    where python >nul 2>&1
    if %ERRORLEVEL%==0 (
        set "PYTHON_CMD=python"
    )
)

:: Проверяем наличие Python
if "%PYTHON_CMD%"=="" (
    echo ERROR: Python not found. Please install Python or set PYTHON_PATH in start_jarvis.bat
    pause
    exit /b 1
)

:: Проверяем, что команда работает
%PYTHON_CMD% --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Failed to run Python with "%PYTHON_CMD%"
    echo Please check PYTHON_PATH or ensure py/python is in PATH.
    pause
    exit /b 1
)

echo Starting Jarvis AI Assistant...
echo.
%PYTHON_CMD% main.py

:: Если Jarvis завершился с ошибкой, показываем это
if errorlevel 1 (
    echo.
    echo ERROR: Jarvis crashed!
    echo Check data/jarvis_error.log for details
    pause
)

exit