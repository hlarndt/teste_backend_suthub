@echo off
setlocal enabledelayedexpansion

REM Load .env if exists
if exist .env (
  for /f "usebackq tokens=* delims=" %%a in ('.env') do (
    set "line=%%a"
    if not "!line!"=="" if not "!line:~0,1!"=="#" (
      for /f "tokens=1,2 delims==" %%b in ("!line!") do set "%%b=%%c"
    )
  )
)

set "RUN_MODE=%RUN_MODE%"
if "%RUN_MODE%"=="" set "RUN_MODE=local"

if /i "%RUN_MODE%"=="local" (
  echo [test] Running pytest against LOCAL codebase (needs Mongo & Redis).
  docker compose up -d mongo redis
  pip install -r requirements.txt
  pytest -q
  exit /b
)

if /i "%RUN_MODE%"=="aws" (
  echo [test] No integrated AWS tests wired. You can curl the 'sam local' API or use Postman.
  echo        Tip: RUN_MODE=aws ./run.sh then curl http://127.0.0.1:3000
  exit /b
)

echo [test] Invalid RUN_MODE: %RUN_MODE% (use 'local' or 'aws')
exit /b 1
