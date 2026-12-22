"""Mỗi ca thử một CSDL mới (chép từ bản mẫu tạo một lần), đồng hồ cố định, không chạy việc nền.

Fixture `may` ghi đè `xac_thuc.nguoi_goi` (thiết kế backend 5.1) bằng token thử viết tắt cho gọn:
  - tài khoản cá nhân:  `<ten_dang_nhap>`                       ví dụ `nv002`
  - tài khoản máy:      `<ten_dang_nhap_may>@<ma_thiet_bi>`       người trực lấy từ lượt trực đang mở
                        `<ten_dang_nhap_may>@<ma_thiet_bi>#<nv>`  chỉ định người trực (chỉ trong kiểm thử)
Fixture `may_that` không ghi đè: dùng token thật từ /auth (tests/test_quan_tri.py).
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest
from fastapi import Depends, Header
from fastapi.testclient import TestClient

from app.chung.ket_noi import ket_noi

BAN_MAU: Path | None = None


@pytest.fixture(scope="session")
def ban_mau(tmp_path_factory) -> Path:
    from tao_csdl import tao
    duong_dan = tao(tmp_path_factory.mktemp("mau") / "mau.db")
    _vao_ca(duong_dan)
    return duong_dan


def _vao_ca(duong_dan: Path, ngay: str = "2026-11-14", bo_qua: tuple = ()) -> None:
    """Tiền điều kiện của QT-NV-04: người có ca trong ngày đã chấm công vào đúng giờ (seed chỉ chấm cho vài người).

    Thủ kho được xếp thêm ca B ngày 14/11 vì nhiều ca thử kho chạy lúc 20:00, ngoài ca kho 07:00–15:00.
    """
    from app.chung.ket_noi import mo_ket_noi
    conn = mo_ket_noi(duong_dan)
    if ngay == "2026-11-14":
        conn.execute("INSERT INTO phan_ca (nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id) VALUES (13, ?, 2, 8)", (ngay,))
    dau = ",".join("?" for _ in bo_qua) or "-1"
    conn.execute("INSERT INTO cham_cong (phan_ca_id, gio_vao_he_thong, gio_vao)"
                 " SELECT phan_ca_id, bat_dau, bat_dau FROM v_phan_ca_khung_gio WHERE ngay = ?"
                 f" AND nhan_vien_id NOT IN ({dau}) AND phan_ca_id NOT IN (SELECT phan_ca_id FROM cham_cong)", (ngay, *bo_qua))
    conn.close()


class May:
    """TestClient kèm token tạm (app/chung/xac_thuc.py) và đặt giờ."""

    def __init__(self, client: TestClient, duong_dan: Path):
        self.client, self.duong_dan = client, duong_dan

    def dat_gio(self, gio: str) -> None:
        from app.chung import dong_ho
        from app.chung.ket_noi import mo_ket_noi
        conn = mo_ket_noi(self.duong_dan)
        dong_ho.dat_moc(conn, gio)
        conn.close()

    def vao_ca(self, ngay: str, bo_qua: tuple = ()) -> None:
        """Chấm công vào cho mọi người có ca ngày này."""
        _vao_ca(self.duong_dan, ngay, bo_qua)

    def sql(self, cau: str, tham_so=()):
        from app.chung.ket_noi import mo_ket_noi
        conn = mo_ket_noi(self.duong_dan)
        try:
            cur = conn.execute(cau, tham_so)
            return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

    def _goi(self, phuong_thuc: str, token: str, duong_dan: str, **kw):
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        return self.client.request(phuong_thuc, "/api" + duong_dan, headers=headers, **kw)

    def get(self, token, duong_dan, **kw):
        return self._goi("GET", token, duong_dan, **kw)

    def post(self, token, duong_dan, json=None, **kw):
        return self._goi("POST", token, duong_dan, json=json, **kw)

    def put(self, token, duong_dan, json=None, **kw):
        return self._goi("PUT", token, duong_dan, json=json, **kw)

    def patch(self, token, duong_dan, json=None, **kw):
        return self._goi("PATCH", token, duong_dan, json=json, **kw)

    def delete(self, token, duong_dan, **kw):
        return self._goi("DELETE", token, duong_dan, **kw)


# Token tạm theo dữ liệu mẫu
CHU_QUAN = "nv001"
QLC_B = "nv002"            # Đỗ Minh Tuấn, quản lý ca B 14/11
QLC_A = "nv003"            # Bùi Thanh Sơn, quản lý ca A 14/11
BEP_TRUONG = "nv011"
PHA_CHE = "nv012"
THU_KHO = "nv013"
PHUC_VU = "nv007"          # Trần Văn Nam
MAY_KHO = "may-kho@TB07#nv013"
MAY_BEP = "may-bep@TB05#nv011"
MAY_BAR = "may-quay-bar@TB06#nv012"
MAY_CHAM_CONG = "may-cham-cong@TB08"


def nguoi_goi_thu(authorization: str | None = Header(default=None), conn=Depends(ket_noi)):
    """Bản ghi đè nguoi_goi trong kiểm thử: đọc token viết tắt."""
    from app.chung.ket_noi import gia_tri
    from app.chung.loi import chua_dang_nhap
    from app.chung.xac_thuc import dung_nguoi_goi
    if not authorization or not authorization.lower().startswith("bearer "):
        raise chua_dang_nhap()
    token = authorization[7:].strip()
    truc = None
    if "#" in token:
        token, ten_truc = token.split("#", 1)
        truc = gia_tri(conn, "SELECT nhan_vien_id FROM tai_khoan WHERE ten_dang_nhap = ? AND loai = 'Cá nhân'", (ten_truc,))
    ten, _, ma_tb = token.partition("@")
    tk_id = gia_tri(conn, "SELECT id FROM tai_khoan WHERE ten_dang_nhap = ?", (ten,))
    if tk_id is None:
        raise chua_dang_nhap()
    tb_id = gia_tri(conn, "SELECT id FROM thiet_bi WHERE ma = ? AND tai_khoan_id = ?", (ma_tb, tk_id)) if ma_tb else None
    return dung_nguoi_goi(conn, tk_id, tb_id, truc)


def _moi_truong(ban_mau, tmp_path, monkeypatch) -> Path:
    duong_dan = tmp_path / "t.db"
    shutil.copy(ban_mau, duong_dan)
    monkeypatch.setenv("DUONG_DAN_CSDL", str(duong_dan))
    monkeypatch.setenv("GIO_GIA_LAP", "2026-11-14 20:00:00")
    monkeypatch.setenv("BAT_VIEC_TU_DONG", "0")
    monkeypatch.setenv("THU_MUC_ANH", str(tmp_path / "anh"))
    monkeypatch.setenv("BI_MAT_TOKEN", "khoa-kiem-thu")
    monkeypatch.setenv("HIEN_MA_OTP", "1")          # mặc định là tắt; bộ test cần mã để đăng ký khách
    return duong_dan


@pytest.fixture
def may(ban_mau, tmp_path, monkeypatch) -> May:
    duong_dan = _moi_truong(ban_mau, tmp_path, monkeypatch)
    from app.chung import xac_thuc
    from app.main import tao_app
    app = tao_app()
    app.dependency_overrides[xac_thuc.nguoi_goi] = nguoi_goi_thu
    with TestClient(app) as client:
        yield May(client, duong_dan)


@pytest.fixture
def may_that(ban_mau, tmp_path, monkeypatch) -> May:
    duong_dan = _moi_truong(ban_mau, tmp_path, monkeypatch)
    from app.main import tao_app
    with TestClient(tao_app()) as client:
        yield May(client, duong_dan)
