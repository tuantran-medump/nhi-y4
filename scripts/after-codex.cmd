@echo off
setlocal
if "%~2"=="" (
  echo Usage: after-codex.cmd ^<worktree^> "^<check command^>" ["^<commit message^>"]
  exit /b 2
)
if not exist "%~1\.git" if not exist "%~1\.git\" (
  echo Not a git worktree: %~1
  exit /b 2
)
pushd "%~1" || exit /b 2
echo Running check: %~2
call %~2
set "CHECK_EXIT=%ERRORLEVEL%"
echo Check exit code: %CHECK_EXIT%
git -C "%CD%" status --short
git -C "%CD%" diff --stat
if not "%~3"=="" if "%CHECK_EXIT%"=="0" goto commit_changes
popd
exit /b %CHECK_EXIT%

:commit_changes
for /f "delims=" %%B in ('git branch --show-current') do set "BRANCH=%%B"
if /i "%BRANCH%"=="main" (
  echo Refusing to commit on main.
  popd
  exit /b 3
)
if /i "%BRANCH%"=="master" (
  echo Refusing to commit on master.
  popd
  exit /b 3
)
git add -A && git commit -m "%~3"
set "COMMIT_EXIT=%ERRORLEVEL%"
popd
exit /b %COMMIT_EXIT%
