@echo off
cd /d "%~dp0"
set "PY="
for %%v in (3.12 3.13 3.14) do if not defined PY py -%%v -c "" >nul 2>&1 && set "PY=py -%%v"
if not defined PY goto nopython
if exist .venv .venv\Scripts\python.exe -c "import sys; sys.exit(not (3,11)<=sys.version_info[:2]<=(3,14))" >nul 2>&1 || rmdir /s /q .venv
if not exist .venv\Scripts\python.exe %PY% -m venv .venv || goto gagal
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto gagal
.venv\Scripts\python.exe -m streamlit run app.py || goto gagal
exit /b 0
:nopython
echo Python 3.12 belum ada. Jalankan: py install 3.12
echo atau unduh Python 3.12 dari python.org, lalu buka file ini lagi.
pause
exit /b 1
:gagal
echo Gagal. Baca pesan error di atas.
pause
