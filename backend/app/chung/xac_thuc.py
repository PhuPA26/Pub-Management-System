"""Người gọi và kiểm tra quyền (thiết kế backend 4.6, 5.1).

FILE NÀY THUỘC NGƯỜI 1. Đây là BẢN TẠM do Người 2 viết để phát triển và kiểm thử phần của mình
(thiết kế backend 15, bước 1). Người 1 thay phần đọc token (`nguoi_goi`) và `xac_minh_pin` bằng bản
thật, giữ nguyên kiểu `NguoiGoi` và chữ ký các hàm công khai.

Token tạm (header `Authorization: Bearer <token>`):
  - tài khoản cá nhân:  `<ten_dang_nhap>`                 ví dụ `nv002`
  - tài khoản máy:      `<ten_dang_nhap_may>@<ma_thiet_bi>` ví dụ `may-kho@TB07`
                        người trực lấy từ lượt trực đang mở của thiết bị;
                        thêm `#<ten_dang_nhap nhân viên>` để chỉ định người trực (chỉ bản tạm).
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Callable

from fastapi import Depends, Header

from . import dong_ho
from .ket_noi import gia_tri, ket_noi, mot, nhieu
from .loi import chua_dang_nhap, khong_du_quyen


@dataclass(frozen=True)
class NguoiGoi:
    tai_khoan_id: int
    loai_tai_khoan: str                 # 'Cá nhân' | 'Máy'
    loai_may: str | None = None
    thiet_bi_id: int | None = None
    nhan_vien_id: int | None = None     # người thao tác (chủ tài khoản cá nhân hoặc người trực)
    ho_ten: str | None = None
    vai_tro: frozenset[str] = field(default_factory=frozenset)
    la_bep_truong: bool = False
    vi_tri: str | None = None
    phan_ca_id: int | None = None       # ca đang hiệu lực của người thao tác lúc gọi


def _ca_hien_tai(conn, nhan_vien_id: int | None) -> int | None:
    if nhan_vien_id is None:
        return None
    bay_gio = dong_ho.bay_gio(conn)
    return gia_tri(conn, "SELECT phan_ca_id FROM v_phan_ca_khung_gio WHERE nhan_vien_id = ?"
                         " AND ? >= bat_dau AND ? < ket_thuc ORDER BY bat_dau DESC LIMIT 1",
                   (nhan_vien_id, bay_gio, bay_gio))


def dung_nguoi_goi(conn, tai_khoan_id: int, thiet_bi_id: int | None = None,
                   nhan_vien_truc_id: int | None = None) -> NguoiGoi:
    """Dựng NguoiGoi từ CSDL. Dùng chung cho bản tạm và kiểm thử."""
    tk = mot(conn, "SELECT * FROM tai_khoan WHERE id = ? AND trang_thai = 'Hoạt động'", (tai_khoan_id,))
    if tk is None:
        raise chua_dang_nhap("Tài khoản không tồn tại hoặc đã khóa")
    if tk["loai"] == "Cá nhân":
        nv_id = tk["nhan_vien_id"]
        vai = nhieu(conn, "SELECT vt.ma, pq.quyen_bep_truong FROM phan_quyen pq JOIN vai_tro vt ON vt.id = pq.vai_tro_id"
                          " WHERE pq.tai_khoan_id = ?", (tai_khoan_id,))
        vai_tro = frozenset(v["ma"] for v in vai)
        bep_truong = any(v["quyen_bep_truong"] for v in vai)
    else:
        nv_id = nhan_vien_truc_id
        if nv_id is None and thiet_bi_id is not None:
            nv_id = gia_tri(conn, "SELECT nhan_vien_id FROM v_nguoi_truc_hien_tai WHERE thiet_bi_id = ?", (thiet_bi_id,))
        vai_tro = frozenset(filter(None, [gia_tri(conn, "SELECT ma FROM vai_tro WHERE id = ?", (tk["vai_tro_id"],))]))
        bep_truong = False
    nv = mot(conn, "SELECT nv.ho_ten, v.ma AS vi_tri FROM nhan_vien nv JOIN vi_tri v ON v.id = nv.vi_tri_id"
                   " WHERE nv.id = ?", (nv_id,)) if nv_id else None
    return NguoiGoi(
        tai_khoan_id=tai_khoan_id, loai_tai_khoan=tk["loai"], loai_may=tk["loai_may"], thiet_bi_id=thiet_bi_id,
        nhan_vien_id=nv_id, ho_ten=nv["ho_ten"] if nv else None, vai_tro=vai_tro, la_bep_truong=bep_truong,
        vi_tri=nv["vi_tri"] if nv else None, phan_ca_id=_ca_hien_tai(conn, nv_id),
    )


def nguoi_goi(authorization: str | None = Header(default=None), conn=Depends(ket_noi)) -> NguoiGoi:
    """Dependency FastAPI (BẢN TẠM). 401 khi chưa đăng nhập."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise chua_dang_nhap()
    token = authorization[7:].strip()
    truc = None
    if "#" in token:
        token, ten_truc = token.split("#", 1)
        truc = gia_tri(conn, "SELECT nhan_vien_id FROM tai_khoan WHERE ten_dang_nhap = ? AND loai = 'Cá nhân'",
                       (ten_truc,))
    ten, _, ma_tb = token.partition("@")
    tk_id = gia_tri(conn, "SELECT id FROM tai_khoan WHERE ten_dang_nhap = ?", (ten,))
    if tk_id is None:
        raise chua_dang_nhap()
    tb_id = None
    if ma_tb:
        tb_id = gia_tri(conn, "SELECT id FROM thiet_bi WHERE ma = ? AND tai_khoan_id = ? AND dang_dung = 1",
                        (ma_tb, tk_id))
        if tb_id is None:
            raise chua_dang_nhap("Thiết bị không thuộc tài khoản máy này")
    return dung_nguoi_goi(conn, tk_id, tb_id, truc)


# ---------------------------------------------------------------------------------------------
# Kiểm tra quyền (thiết kế backend 4.6) – logic chung, Người 1 giữ nguyên khi thay bản thật
# ---------------------------------------------------------------------------------------------
_MAY = {"MAY_KHO": "Kho", "MAY_BEP": "Bếp", "MAY_BAR": "Quầy bar", "MAY_CHAM_CONG": "Chấm công"}


def co_quyen(conn, nguoi: NguoiGoi, ma: str) -> bool:
    ca_nhan = nguoi.loai_tai_khoan == "Cá nhân"
    if ma == "DA_DANG_NHAP":
        return True
    if ma == "NHAN_VIEN":
        return ca_nhan
    if ma == "CHU_QUAN":
        return ca_nhan and "CHU_QUAN" in nguoi.vai_tro
    if ma == "QUAN_LY_CA":
        return ca_nhan and "QUAN_LY_CA" in nguoi.vai_tro and nguoi.phan_ca_id is not None
    if ma == "BEP_TRUONG":
        return ca_nhan and "BEP_BAR" in nguoi.vai_tro and nguoi.la_bep_truong and nguoi.phan_ca_id is not None
    if ma in _MAY:
        if nguoi.loai_tai_khoan != "Máy" or nguoi.loai_may != _MAY[ma]:
            return False
        return ma == "MAY_CHAM_CONG" or nguoi.nhan_vien_id is not None
    if ma.startswith("DONG_QUAN:"):
        if nguoi.nhan_vien_id is None:
            return False
        from app.nhan_vien import dong_quan
        return dong_quan.co_viec(conn, nguoi.nhan_vien_id, ma.split(":", 1)[1], dong_ho.bay_gio(conn))
    raise ValueError(f"Mã quyền không có: {ma}")


def co_mot_quyen(conn, nguoi: NguoiGoi, *ma: str) -> bool:
    return any(co_quyen(conn, nguoi, m) for m in ma)


def kiem_tra(conn, nguoi: NguoiGoi, *ma: str) -> NguoiGoi:
    if not co_mot_quyen(conn, nguoi, *ma):
        raise khong_du_quyen()
    return nguoi


def yeu_cau_quyen(*ma: str) -> Callable:
    """Dependency factory: cho qua khi người gọi có ít nhất một quyền trong danh sách."""
    def _phu_thuoc(nguoi: NguoiGoi = Depends(nguoi_goi), conn=Depends(ket_noi)) -> NguoiGoi:
        return kiem_tra(conn, nguoi, *ma)
    _phu_thuoc.__name__ = "yeu_cau_" + "_".join(m.split(":")[0].lower() for m in ma)
    return _phu_thuoc


# ---------------------------------------------------------------------------------------------
# Hàm Người 1 cung cấp (BẢN TẠM)
# ---------------------------------------------------------------------------------------------
def xac_minh_pin(conn, ten_dang_nhap: str, ma_pin: str) -> int:
    """Trả nhan_vien_id. Bản tạm: PIN chưa đặt ('CHUA_DAT_PIN') thì nhận mọi PIN; đã đặt thì so SHA-256."""
    tk = mot(conn, "SELECT nhan_vien_id, ma_pin_bam FROM tai_khoan WHERE ten_dang_nhap = ? AND loai = 'Cá nhân'"
                   " AND trang_thai = 'Hoạt động'", (ten_dang_nhap,))
    if tk is None or not ma_pin:
        raise chua_dang_nhap("Sai tên đăng nhập hoặc mã PIN")
    if tk["ma_pin_bam"] not in (None, "CHUA_DAT_PIN") and \
            hashlib.sha256(ma_pin.encode()).hexdigest() != tk["ma_pin_bam"]:
        raise chua_dang_nhap("Sai tên đăng nhập hoặc mã PIN")
    return tk["nhan_vien_id"]


def khoa_tai_khoan_cua_nhan_vien(conn, nhan_vien_id: int, ly_do: str) -> None:
    """Bản tạm: khóa tài khoản cá nhân của nhân viên nghỉ việc."""
    conn.execute("UPDATE tai_khoan SET trang_thai = 'Đã khóa', thoi_diem_khoa = ? WHERE nhan_vien_id = ?"
                 " AND trang_thai = 'Hoạt động'", (dong_ho.bay_gio(conn), nhan_vien_id))
