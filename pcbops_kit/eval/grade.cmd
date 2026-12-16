@echo off
rem Grades the evaluation tasks with the KiCad Python. Arguments: none (all tasks) or task folder names.
setlocal
set "KIT=%~dp0.."
if defined KICAD_PYTHON goto run
for /f "delims=" %%D in ('dir /b /ad /o-n "C:\Program Files\KiCad" 2^>nul') do (
  if exist "C:\Program Files\KiCad\%%D\bin\python.exe" if not defined KICAD_PYTHON set "KICAD_PYTHON=C:\Program Files\KiCad\%%D\bin\python.exe"
)
if not defined KICAD_PYTHON (
  echo KiCad Python not found; set KICAD_PYTHON
  exit /b 1
)
:run
rem a PYTHONHOME/PYTHONPATH inherited from another Python (agent harness) breaks the KiCad interpreter

set "PYTHONHOME="

set "PYTHONPATH=%KIT%"
"%KICAD_PYTHON%" "%KIT%\eval\grade.py" %* 2>nul
exit /b %ERRORLEVEL%
