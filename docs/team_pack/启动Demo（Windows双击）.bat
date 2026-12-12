@echo off
setlocal
title SteadyAgent demo
cd /d "%~dp0app"

where uv >nul 2>nul && goto :have_uv
if exist "%USERPROFILE%\.local\bin\uv.exe" goto :add_path
echo [1/3] First run: installing uv (it sets up Python for us) ...
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
:add_path
set "PATH=%USERPROFILE%\.local\bin;%PATH%"
where uv >nul 2>nul || goto :no_uv

:have_uv
echo [2/3] Preparing the environment. First run: a few minutes. Later: a few seconds.
uv sync --python 3.12 --frozen --no-dev
if errorlevel 1 goto :fail

echo.
echo [3/3] Demo running at http://localhost:8501
echo       Keep this window open. Close it to stop the demo.
echo.
if not defined STEADY_NO_BROWSER start "" /b powershell -NoProfile -Command "Start-Sleep 8; Start-Process 'http://localhost:8501'"
uv run --python 3.12 --frozen --no-dev streamlit run demo/app.py
goto :end

:no_uv
echo Could not install uv. Install it from https://docs.astral.sh/uv/ and run this file again.
goto :end
:fail
echo Setup failed. Take a screenshot of this window and send it to Can.
:end
pause
