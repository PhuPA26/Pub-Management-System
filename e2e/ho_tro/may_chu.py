"""Máy chủ riêng cho E2E: mỗi tiến trình pytest có một backend, một giao diện và một CSDL tạm.

Không bao giờ dùng backend/quan_nhau.db: CSDL nằm trong e2e/.tam, và lúc bật máy chủ có bước chứng minh backend
đang đọc đúng file tạm đó (đặt một mốc giờ lạ vào file rồi hỏi lại qua API).
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
BACKEND, FRONTEND, TAM = GOC / "backend", GOC / "frontend", GOC / "e2e" / ".tam"
CSDL_THAT = BACKEND / "quan_nhau.db"
PY_BACKEND = BACKEND / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
VITE = FRONTEND / "node_modules" / "vite" / "bin" / "vite.js"
DIST = TAM / "dist"
MAU = TAM / "mau.db"

GIO_MAU = "2026-11-14 20:00:00"
MAT_KHAU, PIN = "songque123", "123456"          # giá trị của dữ liệu mẫu, xem backend/README.md
KET_NOI_SQL = (GOC / "db" / "ket-noi.sql").read_text(encoding="utf-8")


def moi_truong(csdl: Path, anh: Path) -> dict:
    return {**os.environ, "DUONG_DAN_CSDL": str(csdl), "THU_MUC_ANH": str(anh), "GIO_GIA_LAP": GIO_MAU,
            "BAT_VIEC_TU_DONG": "0", "BI_MAT_TOKEN": "khoa-rieng-cua-e2e", "HIEN_MA_OTP": "1", "GIO_HET_HAN_TOKEN": "12",
            "MAT_KHAU_MAU": MAT_KHAU, "PIN_MAU": PIN, "MUC_NHAT_KY": "INFO", "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONIOENCODING": "utf-8"}


def mo_csdl(duong_dan: Path) -> sqlite3.Connection:
    if duong_dan.resolve() == CSDL_THAT.resolve() or TAM.resolve() not in duong_dan.resolve().parents:
        raise RuntimeError(f"E2E chỉ được mở CSDL trong {TAM}, không mở {duong_dan}")
    conn = sqlite3.connect(str(duong_dan), isolation_level=None, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.executescript(KET_NOI_SQL)
    return conn


def dat_gio(conn: sqlite3.Connection, gio: str) -> None:
    conn.execute("UPDATE dong_ho_he_thong SET moc_gia_lap = ?, moc_thuc = datetime('now', 'localtime') WHERE id = 1", (gio,))


def vao_ca(conn: sqlite3.Connection, ngay: str) -> None:
    """Tiền điều kiện QT-NV-04: người có ca trong ngày đã chấm công vào đúng giờ (dữ liệu mẫu chỉ chấm cho vài người)."""
    conn.execute("INSERT INTO cham_cong (phan_ca_id, gio_vao_he_thong, gio_vao)"
                 " SELECT phan_ca_id, bat_dau, bat_dau FROM v_phan_ca_khung_gio WHERE ngay = ?"
                 " AND phan_ca_id NOT IN (SELECT phan_ca_id FROM cham_cong)", (ngay,))


NGUOI_TRUC = {1: 5, 9: 6, 2: 7, 3: 10, 4: 8, 5: 11, 6: 12, 7: 13}        # thiết bị → nhân viên trực trong ca B


def truc_may(conn: sqlite3.Connection, ngay: str) -> None:
    """Người trực đang giữ máy lúc 20:00. Dữ liệu mẫu ghi sẵn giờ giao máy ở tương lai nên phải mở lại lượt trực."""
    for tb, nguoi in NGUOI_TRUC.items():
        co_ca = conn.execute("SELECT 1 FROM v_phan_ca_khung_gio WHERE nhan_vien_id = ? AND ngay = ?", (nguoi, ngay)).fetchone()
        if co_ca:
            conn.execute("INSERT INTO luot_truc_may (thiet_bi_id, nhan_vien_id, can_cu, gio_nhan) VALUES (?, ?, 'Lịch ca', ?)",
                         (tb, nguoi, ngay + " 16:00:01"))


def chuan_bi() -> None:
    """Chạy một lần ở tiến trình điều khiển: dựng giao diện và CSDL mẫu vào e2e/.tam."""
    TAM.mkdir(parents=True, exist_ok=True)
    for cu in TAM.glob("may-*"):
        shutil.rmtree(cu, ignore_errors=True)
    env = {**moi_truong(MAU, TAM / "anh-mau"), "VITE_API_URL": "/api", "VITE_USE_MOCK": "false",
           "VITE_DEMO_MAT_KHAU": "", "VITE_DEMO_PIN": ""}
    viec = [subprocess.Popen(["node", str(VITE), "build", "--outDir", str(DIST), "--emptyOutDir", "--logLevel", "error"],
                             cwd=FRONTEND, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT),
            subprocess.Popen([str(PY_BACKEND), "tao_csdl.py", str(MAU), "--ghi-de"], cwd=BACKEND, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)]
    for v in viec:
        ra, _ = v.communicate(timeout=120)
        if v.returncode:
            raise RuntimeError(ra.decode("utf-8", "replace"))
    conn = mo_csdl(MAU)
    # Thủ kho làm thêm ca B 14/11 để nghiệp vụ kho kiểm được cùng mốc giờ 20:00 (lịch mẫu chỉ có ca kho 07:00-15:00)
    conn.execute("INSERT INTO phan_ca (nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id) VALUES (13, '2026-11-14', 2, 8)")
    # Ngày 15/11 mẫu không xếp bếp trưởng, pha chế và thủ kho buổi tối. Kiểm kê, hủy hàng tươi phải kiểm ở ngày này vì sổ kho mẫu có
    # chứng từ đến 22:40 ngày 15/11: đếm lúc 20:00 ngày 14/11 thì tồn theo sổ là số giữa ngày, không khớp tồn hiện tại
    conn.executemany("INSERT INTO phan_ca (nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id) VALUES (?, '2026-11-15', ?, ?)",
                     [(11, 4, 5), (12, 2, 7), (13, 2, 8)])
    vao_ca(conn, "2026-11-14")
    truc_may(conn, "2026-11-14")
    conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    conn.close()


def _cong_trong() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class LoiHttp(AssertionError):
    pass


class MayChu:
    def __init__(self, ten: str):
        self.thu_muc = TAM / f"may-{ten}-{os.getpid()}"
        self.thu_muc.mkdir(parents=True)
        self.csdl = self.thu_muc / "e2e.db"
        self.nhat_ky = self.thu_muc / "backend.log"
        self.cong_be, self.cong_fe = _cong_trong(), _cong_trong()
        self.api, self.web = f"http://127.0.0.1:{self.cong_be}", f"http://127.0.0.1:{self.cong_fe}"
        self._tien_trinh: list[subprocess.Popen] = []
        self._token: dict = {}

    # ------------------------------------------------------------------ bật, tắt
    def bat(self) -> None:
        shutil.copy(MAU, self.csdl)
        env = {**moi_truong(self.csdl, self.thu_muc / "anh"), "VITE_API_PROXY": self.api}
        with open(self.nhat_ky, "wb") as nk, open(self.thu_muc / "giao-dien.log", "wb") as nk2:
            self._tien_trinh = [
                subprocess.Popen([str(PY_BACKEND), "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(self.cong_be)],
                                 cwd=BACKEND, env=env, stdout=nk, stderr=subprocess.STDOUT),
                subprocess.Popen(["node", str(VITE), "preview", "--outDir", str(DIST), "--host", "127.0.0.1", "--port", str(self.cong_fe),
                                  "--strictPort"], cwd=FRONTEND, env=env, stdout=nk2, stderr=subprocess.STDOUT)]
        self._cho(self.web + "/api/he-thong/dong-ho")
        self._chung_minh_dung_csdl()

    def _cho(self, url: str) -> None:
        han, nhip = time.monotonic() + 60, threading.Event()
        while time.monotonic() < han:
            if any(t.poll() is not None for t in self._tien_trinh):
                break
            try:
                with urllib.request.urlopen(url, timeout=3) as r:
                    if r.status == 200:
                        return
            except OSError:
                nhip.wait(0.1)
        raise RuntimeError(f"Máy chủ test không lên: {self.nhat_ky.read_text('utf-8', 'replace')[-2000:]}")

    def _chung_minh_dung_csdl(self) -> None:
        self.dat_gio("2031-07-09 03:21:00")
        gio = self.goi("GET", "/he-thong/dong-ho")["bayGio"]
        if not gio.startswith("2031-07-09 03:21"):
            self.tat()
            raise RuntimeError(f"Backend không đọc CSDL tạm {self.csdl} (giờ nhận được {gio}). Dừng để không ghi nhầm dữ liệu thật.")
        self.dat_lai()

    def tat(self) -> None:
        for t in self._tien_trinh:
            if t.poll() is None:
                if os.name == "nt":                 # python của venv bật thêm tiến trình con
                    subprocess.run(["taskkill", "/PID", str(t.pid), "/T", "/F"], capture_output=True)
                else:
                    t.terminate()
                try:
                    t.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    t.kill()
                    t.wait(timeout=10)

    # ------------------------------------------------------------------ CSDL
    def dat_lai(self, gio: str = GIO_MAU, ngay_vao_ca: str | None = None) -> None:
        """Đưa CSDL về đúng dữ liệu mẫu mà không phải bật lại máy chủ (sao chép bằng API backup của SQLite).

        ngay_vao_ca: ngày khác 14/11 mà ca thử cần người đã chấm công và máy đã có người trực.
        """
        nguon, dich = mo_csdl(MAU), mo_csdl(self.csdl)
        try:
            nguon.backup(dich)
            if ngay_vao_ca:
                vao_ca(dich, ngay_vao_ca)
                dich.execute("UPDATE luot_truc_may SET gio_giao = '2026-11-15 00:00:00' WHERE gio_giao IS NULL")
                truc_may(dich, ngay_vao_ca)
            dat_gio(dich, gio)
            mong = nguon.execute("SELECT count(*), max(id) FROM don_goi_mon").fetchone()
        finally:
            nguon.close()
            dich.close()
        con = self.sql("SELECT count(*) AS n, max(id) AS m, (SELECT moc_gia_lap FROM dong_ho_he_thong) AS g FROM don_goi_mon")[0]
        if (con["n"], con["m"], con["g"]) != (mong[0], mong[1], gio):
            raise RuntimeError(f"CSDL không về mẫu: mong {tuple(mong)} {gio}, có {con}; {[(p.name, p.stat().st_size) for p in self.thu_muc.iterdir()]}")
    def dat_gio(self, gio: str) -> None:
        conn = mo_csdl(self.csdl)
        try:
            dat_gio(conn, gio)
        finally:
            conn.close()

    def sql(self, cau: str, tham_so=()) -> list[dict]:
        conn = mo_csdl(self.csdl)
        try:
            return [dict(r) for r in conn.execute(cau, tham_so).fetchall()]
        finally:
            conn.close()

    def gt(self, cau: str, tham_so=()):
        d = self.sql(cau, tham_so)
        return next(iter(d[0].values())) if d else None

    # ------------------------------------------------------------------ API dùng để dựng tiền điều kiện
    def goi(self, cach: str, duong_dan: str, than=None, token: str | None = None, ma: int | None = None):
        """Gọi API. Mặc định phải thành công; truyền `ma` để đòi đúng một mã HTTP khác."""
        dau = {"Content-Type": "application/json", **({"Authorization": "Bearer " + token} if token else {})}
        yc = urllib.request.Request(self.api + "/api" + duong_dan, method=cach, headers=dau,
                                    data=None if than is None else json.dumps(than).encode())
        try:
            with urllib.request.urlopen(yc, timeout=15) as r:
                ma_nhan, chu = r.status, r.read()
        except urllib.error.HTTPError as e:
            ma_nhan, chu = e.code, e.read()
        if (ma is None and ma_nhan >= 400) or (ma is not None and ma_nhan != ma):
            raise LoiHttp(f"{cach} {duong_dan}: mong {ma or '2xx'}, nhận {ma_nhan}: {chu.decode('utf-8', 'replace')[:400]}")
        return json.loads(chu) if chu[:1] in (b"{", b"[") else None

    def dang_nhap(self, khoa: tuple, lay) -> dict:
        """Đăng nhập một lần rồi dùng lại: khóa ký token cố định và dữ liệu mẫu giống nhau ở mọi ca."""
        if khoa not in self._token:
            self._token[khoa] = lay()
        return self._token[khoa]


def bam_csdl_that() -> tuple | None:
    """Kích thước và giờ sửa của CSDL thật và file WAL, để khẳng định E2E không đụng tới."""
    kq = []
    for duoi in ("", "-wal"):
        p = Path(str(CSDL_THAT) + duoi)
        kq.append((p.stat().st_size, p.stat().st_mtime_ns) if p.exists() else None)
    return tuple(kq)


if __name__ == "__main__":
    chuan_bi()
    sys.stdout.write("xong\n")
