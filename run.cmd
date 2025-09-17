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
  echo [run] Starting LOCAL stack with Docker Compose (API + Worker + Redis + Mongo)...
  docker compose up --build
  exit /b
)

if /i "%RUN_MODE%"=="aws" (
  echo [run] Starting AWS SAM local API...
  cd aws-sam
  if exist .env (
    for /f "usebackq tokens=* delims=" %%a in ('.env') do (
      set "line=%%a"
      if not "!line!"=="" if not "!line:~0,1!"=="#" (
        for /f "tokens=1,2 delims==" %%b in ("!line!") do set "%%b=%%c"
      )
    )
  )
  sam build
  sam local start-api
  exit /b
)

echo [run] Invalid RUN_MODE: %RUN_MODE% (use 'local' or 'aws')
exit /b 1
