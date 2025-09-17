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

if /i not "%RUN_MODE%"=="aws" (
  echo [deploy] RUN_MODE is '%RUN_MODE%'. Set RUN_MODE=aws in .env to deploy the serverless stack.
  exit /b 1
)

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
sam deploy --guided --parameter-overrides BasicAuthUser=%BASIC_AUTH_USER% BasicAuthPass=%BASIC_AUTH_PASS%
