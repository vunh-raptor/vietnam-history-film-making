@echo off
rem make_film.sh cho CMD va PowerShell: scripts\make_film.cmd [final]
set "GITBASH=%ProgramFiles%\Git\bin\bash.exe"
if not exist "%GITBASH%" set "GITBASH=%LocalAppData%\Programs\Git\bin\bash.exe"
if not exist "%GITBASH%" (echo Khong thay Git Bash. & exit /b 1)
cd /d "%~dp0.."
"%GITBASH%" scripts/make_film.sh %*
