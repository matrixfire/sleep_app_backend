@echo off
REM Re-launch in a window that STAYS OPEN so you can read errors when double-clicked.
if "%~1" NEQ "KEEPOPEN" (
    cmd /k "%~f0" KEEPOPEN
    exit /b
)

REM This script automates the setup and startup of the sleep_app_backend project.
setlocal EnableExtensions EnableDelayedExpansion

REM Ensure we run from this script's directory (critical when double-clicking).
cd /d "%~dp0"
echo Working directory: %CD%
echo.

REM Ensure the virtual environment exists.
if not exist ".\.venv\Scripts\python.exe" (
    ECHO [. ] Creating virtual environment at .venv...
    py -3 -m venv .venv
IF %ERRORLEVEL% NEQ 0 (
    ECHO.
    ECHO ERROR: Failed to create venv. Ensure Python is installed and the "py" launcher works.
    ECHO Tip: Try running: py -3 --version
    goto :fail
)
)

ECHO [1/3] Installing dependencies from requirements.txt...
REM Ensure all required Python packages are installed in the virtual environment.
call .\.venv\Scripts\python.exe -m pip install --upgrade pip
call .\.venv\Scripts\python.exe -m pip install -r requirements.txt
IF %ERRORLEVEL% NEQ 0 (
    ECHO.
    ECHO ERROR: Failed to install dependencies. Please check your internet connection and requirements.txt.
    goto :fail
)

ECHO.
ECHO [2/3] Initializing the database...
REM This script creates database tables and a default admin user.
call .\.venv\Scripts\python.exe -m app.scripts.init_db
if %ERRORLEVEL% NEQ 0 goto :db_warn
goto :db_done
:db_warn
ECHO.
ECHO WARNING: Could not connect to MySQL. The database server may not be running.
ECHO   - Start MySQL (e.g. Services or "net start MySQL" as Administrator).
ECHO   - Check .env for MYSQL_HOST and MYSQL_PORT.
ECHO.
ECHO Starting the server anyway. API calls that need the database will fail until MySQL is running.
ECHO.
:db_done

ECHO.
ECHO [3/3] Starting the Uvicorn server...
REM The server will run and reload automatically on code changes.
call .\.venv\Scripts\uvicorn.exe main:app --host 0.0.0.0 --port 8000 --reload

ECHO.
ECHO Server has been stopped.
goto :eof

:fail
ECHO.
ECHO Press any key to close this window...
pause >nul
exit /b 1
