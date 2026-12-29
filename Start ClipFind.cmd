@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  chcp 65001 >nul
  echo Алдымен орнату қажет. README.md файлын ашыңыз.
  pause
  exit /b 1
)
powershell -NoProfile -Command "try { Invoke-RestMethod http://127.0.0.1:8876/api/status -TimeoutSec 2 | Out-Null; exit 0 } catch { exit 1 }"
if not errorlevel 1 (
  start "" http://127.0.0.1:8876
  exit /b 0
)
start "" powershell -WindowStyle Hidden -NoProfile -Command "1..20 | ForEach-Object { try { Invoke-RestMethod http://127.0.0.1:8876/api/status -TimeoutSec 1 | Out-Null; Start-Process http://127.0.0.1:8876; exit } catch { Start-Sleep -Milliseconds 500 } }"
.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8876
pause

