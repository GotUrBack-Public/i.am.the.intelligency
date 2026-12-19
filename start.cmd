@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "APP=%USERPROFILE%\i.am.the.intelligency-1.0"
set "PYTHONUTF8=1"
set "LAUNCHER=%~f0"
rem Memory, skills and voices live outside the version folders and survive updates.
if not defined INTELLIGENCE_DATA set "INTELLIGENCE_DATA=%USERPROFILE%\TheIntelligence-data"
rem A downloaded starter replaces itself with the newest one from GitHub, then runs that.
if /i not "%~nx0"=="start.cmd" if not defined INTELLIGENCE_FRESH (
  set "INTELLIGENCE_FRESH=1"
  powershell.exe -NoProfile -Command "try { Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/GotUrBack-Public/i.am.the.intelligency/main/start.cmd' -OutFile (Join-Path $env:TEMP 'intelligence-start.cmd') } catch { exit 1 }"
  if not errorlevel 1 fc.exe /b "%TEMP%\intelligence-start.cmd" "%~f0" >nul 2>&1 || (
    echo Neuer Starter gefunden. Aktualisiere ...
    copy /y "%TEMP%\intelligence-start.cmd" "%~f0" >nul && "%~f0"
    exit /b
  )
)
call :run
if not "%errorlevel%"=="0" (
  echo Start fehlgeschlagen. Bitte die Meldung oben pruefen.
  pause
  exit /b 1
)
exit /b 0

:run
if /i "%~nx0"=="start.cmd" if exist "%~dp0core\app.py" if exist "%~dp0models\setup.py" set "APP=%~dp0."
if exist "%APP%\core\app.py" goto check
if exist "%APP%" (
  echo Unvollstaendiger Ordner: "%APP%". Vorhandene Dateien bleiben erhalten.
  exit /b 1
)
echo [1/4] Lade The Intelligence von GitHub ...
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $tmp=New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString())); try { $zip=Join-Path $tmp.FullName 'app.zip'; Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/GotUrBack-Public/i.am.the.intelligency/archive/9784dcd0d0f1d6beba98c7eacd8df927a5a0142e.zip' -OutFile $zip; Expand-Archive -LiteralPath $zip -DestinationPath $tmp.FullName; $src=Join-Path $tmp.FullName 'i.am.the.intelligency-9784dcd0d0f1d6beba98c7eacd8df927a5a0142e'; if (!(Test-Path -LiteralPath (Join-Path $src 'core\app.py'))) { throw 'Download unvollstaendig' }; Move-Item -LiteralPath $src -Destination $env:APP } finally { Remove-Item -LiteralPath $tmp.FullName -Recurse -Force }"
if errorlevel 1 exit /b 1

:check
cd /d "%APP%" || exit /b 1
if not exist "requirements.txt" exit /b 1
if not exist "models\setup.py" (
  echo Vorhandene Version ist zu alt. Bitte den Projektordner sichern und umbenennen.
  exit /b 1
)
echo [2/4] Pruefe Python und Ollama ...
call :paths
call :python
if errorlevel 1 (
  call :install Python.Python.3.12 || exit /b 1
  call :paths
  call :python || goto restart
)
where.exe ollama.exe >nul 2>&1
if errorlevel 1 (
  call :install Ollama.Ollama || exit /b 1
  call :paths
  where.exe ollama.exe >nul 2>&1 || goto restart
)
echo [3/4] Pruefe lokale Python-Umgebung ...
set "VENV=.venv\Scripts\python.exe"
if not exist "%VENV%" (
  %PY% -m venv .venv || exit /b 1
)
fc.exe /b requirements.txt .venv\installed.txt >nul 2>&1
if errorlevel 1 goto packages
"%VENV%" -c "import faster_whisper, ddgs, piper" >nul 2>&1
if not errorlevel 1 goto launch
:packages
"%VENV%" -m pip install -r requirements.txt || exit /b 1
copy /y requirements.txt .venv\installed.txt >nul || exit /b 1

:launch
if defined INTELLIGENCY_MODEL goto chosen
rem qwen3:4b-instruct answers fast and calls tools reliably; the plain qwen3:4b always thinks first.
set "INTELLIGENCY_MODEL=qwen3:4b-instruct"
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $ram=(Get-CimInstance Win32_PhysicalMemory | Measure-Object -Property Capacity -Sum).Sum; if ($ram -ge 16GB) { exit 0 }; exit 1"
if not errorlevel 1 set "INTELLIGENCY_MODEL=qwen3:8b"
:chosen
echo Modell: %INTELLIGENCY_MODEL%
powershell.exe -NoProfile -Command "$dest=Join-Path ([Environment]::GetFolderPath('Desktop')) 'The Intelligence.lnk'; if (!(Test-Path -LiteralPath $dest)) { $s=(New-Object -ComObject WScript.Shell).CreateShortcut($dest); $s.TargetPath=$env:LAUNCHER; $s.WorkingDirectory=$env:APP; $s.Save() }"
echo [4/4] Modelle pruefen und starten. Beim ersten Start werden mehrere GB geladen.
"%VENV%" -m core.app
exit /b %errorlevel%

:paths
set "PATH=%LocalAppData%\Programs\Python\Python312;%ProgramFiles%\Python312;%LocalAppData%\Programs\Ollama;%PATH%"
exit /b 0

:python
set "PY=py -3.12"
py -3.12 -c "import venv" >nul 2>&1 && exit /b 0
where.exe python.exe 2>nul | findstr.exe /i /v "WindowsApps" >nul || goto py311
set "PY=python"
python -c "import venv,sys;sys.exit(sys.version_info[:2] not in [(3,11),(3,12)])" >nul 2>&1 && exit /b 0
:py311
set "PY=py -3.11"
py -3.11 -c "import venv" >nul 2>&1 && exit /b 0
exit /b 1

:install
where.exe winget.exe >nul 2>&1 || (
  echo Bitte App-Installer im Microsoft Store installieren oder aktualisieren.
  exit /b 1
)
winget.exe install --id %1 --exact --source winget
exit /b %errorlevel%

:restart
echo Bitte Windows-Terminal schliessen und den Starter erneut oeffnen.
exit /b 1
