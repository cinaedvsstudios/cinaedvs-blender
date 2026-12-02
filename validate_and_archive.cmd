@echo off
setlocal
cd /d "%~dp0"
set "BLENDER=%~1"
if not defined BLENDER for /f "delims=" %%B in ('where blender.exe 2^>nul') do if not defined BLENDER set "BLENDER=%%B"
if not defined BLENDER for /f "delims=" %%B in ('dir /b /s "%ProgramFiles%\Blender Foundation\blender.exe" 2^>nul') do if not defined BLENDER set "BLENDER=%%B"
if not defined BLENDER (
    set /p "BLENDER=Enter full path to Blender 5 blender.exe: "
)
set "BLENDER=%BLENDER:"=%"
if not exist "%BLENDER%" (
    echo Blender executable not found.
    goto failed
)
set "VERSION="
for /f "tokens=3" %%V in ('findstr /b /c:"version =" "current_version\blender_manifest.toml"') do set "VERSION=%%~V"
if not defined VERSION goto failed
set "ARCHIVE=%CD%\CINAEDVS_File_Rescue_Blender5_v%VERSION%.zip"
if exist "%ARCHIVE%" (
    echo Archive already exists. Refusing to overwrite: "%ARCHIVE%"
    goto failed
)
"%BLENDER%" --background --factory-startup --python-exit-code 1 --python "%CD%\validate_candidate.py"
if errorlevel 1 goto failed
"%BLENDER%" --command extension validate "%CD%\current_version"
if errorlevel 1 goto failed
"%BLENDER%" --command extension build --source-dir "%CD%\current_version" --output-filepath "%ARCHIVE%"
if errorlevel 1 goto failed
"%BLENDER%" --command extension validate "%ARCHIVE%"
if errorlevel 1 goto failed
echo.
echo Candidate archive built and validated: "%ARCHIVE%"
echo Native Blender UI and relinking regression tests still required.
pause
exit /b 0
:failed
echo.
echo Validation or build failed. Do not submit a failed candidate.
pause
exit /b 1
