@echo off
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo Idiekite Node.js 24 LTS arba naujesne versija is https://nodejs.org/
  pause
  exit /b 1
)
call npm install
if errorlevel 1 goto failed
call npx wrangler login
if errorlevel 1 goto failed
call npm run deploy
if errorlevel 1 goto failed
pause
exit /b 0
:failed
echo Diegimas sustabdytas. Patikrinkite auksciau pateikta klaida.
pause
exit /b 1
