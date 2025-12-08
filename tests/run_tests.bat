@echo off
REM Windows batch to create/activate venv and run pytest for Selenium tests
REM Run this from the repository root or execute the batch directly.

SET VENV_ROOT=..\.venv

IF NOT EXIST "%VENV_ROOT%\Scripts\activate.bat" (
    echo Creating virtual environment at %VENV_ROOT%...
    python -m venv "%VENV_ROOT%"
    call "%VENV_ROOT%\Scripts\activate.bat"
    echo Installing Python requirements...
    pip install --upgrade pip
    pip install -r ..\requirements.txt
) ELSE (
    call "%VENV_ROOT%\Scripts\activate.bat"
    pip install -r ..\requirements.txt
)

echo Running pytest...
pytest -q

ENDLOCAL
