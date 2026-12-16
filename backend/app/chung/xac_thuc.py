"""Đăng nhập, người gọi và kiểm tra quyền (thiết kế backend 4.6, 5.1, 16).

Token gửi trong header `Authorization: Bearer <token>`: `<nội dung base64url>.<chữ ký HMAC-SHA256>`.
Nội dung: loại (`nv` nhân viên, `kh` khách), tài khoản, thiết bị (tài khoản máy), dấu vân tay mật khẩu, hạn.
Token không lưu ở CSDL: đổi mật khẩu hoặc khóa tài khoản thì token cũ bị từ chối ở lần gọi sau.
Hạn token tính theo giờ thật, không theo đồng hồ giả lập.

Người trực của tài khoản máy đọc từ lượt trực đang mở của thiết bị (`v_nguoi_truc_hien_tai`, QT-NV-07).
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from dataclasses import dataclass, field
from typing import Callable

from fastapi import Depends, Header

from . import cau_hinh, dong_ho, mat_khau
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


# ---------------------------------------------------------------------------------------------
# Token
# ---------------------------------------------------------------------------------------------
def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _b64_doc(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _ky(noi_dung: str) -> str:
    return _b64(hmac.new(cau_hinh.lay().bi_mat_token.encode(), noi_dung.encode(), hashlib.sha256).digest())


def tao_token(loai: str, tai_khoan_id: int, mat_khau_bam: str | None, thiet_bi_id: int | None = None) -> str:
    noi_dung = _b64(json.dumps({"k": loai, "tk": tai_khoan_id, "tb": thiet_bi_id,
                                "v": mat_khau.dau_van_tay(mat_khau_bam),
                                "e": int(time.time()) + cau_hinh.lay().gio_het_han_token * 3600},
                               separators=(",", ":")).encode())
    return f"{noi_dung}.{_ky(noi_dung)}"


def doc_token(authorization: str | None, loai: str) -> dict:
    """Kiểm chữ ký, hạn, loại token. Trả nội dung; sai thì 401."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise chua_dang_nhap()
    token = authorization[7:].strip()
    noi_dung, _, chu_ky = token.partition(".")
    if not chu_ky or not hmac.compare_digest(chu_ky, _ky(noi_dung)):
        raise chua_dang_nhap()
    try:
        d = json.loads(_b64_doc(noi_dung))
    except ValueError:
        raise chua_dang_nhap()
    if d.get("k") != loai or d.get("e", 0) < time.time():
        raise chua_dang_nhap()
    return d


def nguoi_goi(authorization: str | None = Header(default=None), conn=Depends(ket_noi)) -> NguoiGoi:
    """Dependency FastAPI. 401 khi chưa đăng nhập, token sai, hết hạn, mật khẩu đã đổi hoặc tài khoản bị khóa."""
    d = doc_token(authorization, "nv")
    tk = mot(conn, "SELECT id, mat_khau_bam, trang_thai FROM tai_khoan WHERE id = ?", (d["tk"],))
    if tk is None or tk["trang_thai"] != "Hoạt động" or mat_khau.dau_van_tay(tk["mat_khau_bam"]) != d["v"]:
        raise chua_dang_nhap()
    if d.get("tb") is not None and not gia_tri(
            conn, "SELECT 1 FROM thiet_bi WHERE id = ? AND tai_khoan_id = ? AND dang_dung = 1", (d["tb"], d["tk"])):
        raise chua_dang_nhap("Thiết bị đã ngừng dùng")
    return dung_nguoi_goi(conn, d["tk"], d.get("tb"))


# ---------------------------------------------------------------------------------------------
# Kiểm tra quyền (thiết kế backend 4.6) – logic chung, Người 1 giữ nguyên khi thay bản thật
# ---------------------------------------------------------------------------------------------
_MAY = {"MAY_KHO": "Kho", "MAY_BEP": "Bếp", "MAY_BAR": "Quầy bar", "MAY_CHAM_CONG": "Chấm công",
        "MAY_THU_NGAN": "Thu ngân", "MAY_PHUC_VU": "Phục vụ"}
_VAI_TRONG_CA = {"THU_NGAN": ("THU_NGAN", "THU_NGAN", None),
                 "THU_NGAN_BAN": ("THU_NGAN", "THU_NGAN", ("Phụ trách bàn", "Cả hai")),
                 "THU_NGAN_TT": ("THU_NGAN", "THU_NGAN", ("Thanh toán", "Cả hai")),
                 "PHUC_VU": ("PHUC_VU", "PHUC_VU", None),
                 "BEP_BAR": ("BEP_BAR", None, None)}


def phan_ca_hien_tai(conn, nguoi: NguoiGoi) -> dict | None:
    """Dòng lịch ca đang hiệu lực của người thao tác (vai thu ngân, khu vực đọc ở đây, QT-NV-06)."""
    if nguoi.phan_ca_id is None:
        return None
    return mot(conn, "SELECT p.*, v.ma AS ma_vi_tri FROM phan_ca p JOIN vi_tri v ON v.id = p.vi_tri_id WHERE p.id = ?",
               (nguoi.phan_ca_id,))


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
    if ma in _VAI_TRONG_CA:
        vai_tro, vi_tri, vai = _VAI_TRONG_CA[ma]
        if vai_tro not in nguoi.vai_tro:
            return False
        p = phan_ca_hien_tai(conn, nguoi)
        return p is not None and (vi_tri is None or p["ma_vi_tri"] == vi_tri) \
            and (vai is None or p["vai_thu_ngan"] in vai)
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
# Hàm Người 1 cung cấp cho Người 2 (thiết kế backend 5.1)
# ---------------------------------------------------------------------------------------------
def xac_minh_pin(conn, ten_dang_nhap: str, ma_pin: str) -> int:
    """Trả nhan_vien_id của tài khoản cá nhân đang hoạt động có đúng PIN; sai thì 401."""
    tk = mot(conn, "SELECT nhan_vien_id, ma_pin_bam FROM tai_khoan WHERE ten_dang_nhap = ? AND loai = 'Cá nhân'"
                   " AND trang_thai = 'Hoạt động'", ((ten_dang_nhap or "").strip().lower(),))
    if tk is None or not mat_khau.kiem(tk["ma_pin_bam"], ma_pin):
        raise chua_dang_nhap("Sai tên đăng nhập hoặc mã PIN")
    return tk["nhan_vien_id"]


def khoa_tai_khoan_cua_nhan_vien(conn, nhan_vien_id: int, ly_do: str) -> None:
    """Khóa tài khoản cá nhân của nhân viên nghỉ việc (QT-NV-01); đóng lượt trực máy đang mở của người đó."""
    bay_gio = dong_ho.bay_gio(conn)
    conn.execute("UPDATE tai_khoan SET trang_thai = 'Đã khóa', thoi_diem_khoa = ? WHERE nhan_vien_id = ?"
                 " AND trang_thai = 'Hoạt động'", (bay_gio, nhan_vien_id))
    conn.execute("UPDATE luot_truc_may SET gio_giao = ? WHERE nhan_vien_id = ? AND gio_giao IS NULL AND gio_nhan < ?",
                 (bay_gio, nhan_vien_id, bay_gio))
