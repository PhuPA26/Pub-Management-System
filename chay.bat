@echo off
rem Bat ca backend (cong 8080) va giao dien (cong 5173) bang mot lenh: chay
rem Lan dau tren may moi: tu cai thu vien va tao co so du lieu mau. Can co san Python va Node.js.
setlocal
cd /d "%~dp0"

if not exist "backend\.venv\Scripts\python.exe" (
  echo [Lan dau] Cai thu vien backend...
  python -m venv backend\.venv || goto loi
)
"backend\.venv\Scripts\python.exe" -c "import fastapi, uvicorn" 2>nul
if errorlevel 1 (
  "backend\.venv\Scripts\python.exe" -m pip install -r backend\requirements.txt || goto loi
)
if not exist "backend\.env" copy "backend\.env.example" "backend\.env" >nul || goto loi
if not exist "backend\quan_nhau.db" (
  echo [Lan dau] Tao co so du lieu mau...
  pushd backend
  .venv\Scripts\python.exe tao_csdl.py || goto loi
  popd
)
if not exist "frontend\node_modules" (
  echo [Lan dau] Cai thu vien giao dien...
  call npm --prefix frontend install || goto loi
)

netstat -ano | findstr /r /c:":8080 .*LISTENING" >nul
if errorlevel 1 (
  rem Co so du lieu tu ban truoc: tu sao luu roi nang cap, giu nguyen du lieu. Da moi nhat thi khong doi gi.
  pushd backend
  .venv\Scripts\python.exe tao_csdl.py --nang-cap >nul || goto loi
  popd
  start "Backend - Song Que" /d "%~dp0backend" cmd /k .venv\Scripts\python.exe -m uvicorn app.main:app --port 8080
) else (
  echo Cong 8080 dang co chuong trinh chay, khong bat them backend.
)
netstat -ano | findstr /r /c:":5173 .*LISTENING" >nul
if errorlevel 1 (
  start "Giao dien - Song Que" /d "%~dp0frontend" cmd /k npm run dev -- --strictPort
) else (
  echo Cong 5173 dang co chuong trinh chay, khong bat them giao dien.
)

echo Dang khoi dong...
set /a lan=0
:cho
curl -s -f -o nul http://localhost:5173/api/he-thong/dong-ho && goto xong
set /a lan+=1
if %lan% geq 60 (
  echo Chua ket noi duoc. Xem thong bao loi o hai cua so vua mo.
  exit /b 1
)
ping -n 2 127.0.0.1 >nul
goto cho

:xong
if not "%1"=="khong-mo" start "" http://localhost:5173
echo He thong da chay: http://localhost:5173
echo Muon tat: dong hai cua so "Backend - Song Que" va "Giao dien - Song Que".
exit /b 0

:loi
echo Cai dat loi. Kiem tra da cai Python va Node.js chua, roi chay lai.
exit /b 1