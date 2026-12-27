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
from .loi import LoiApi, chua_dang_nhap, khong_du_quyen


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
    da_cham_vao: bool = False           # đã chấm công vào ca đó (QT-NV-04)

    @property
    def trong_ca(self) -> bool:
        """QT-NV-04, QT-BG-08: thao tác nghiệp vụ cần ca đang hiệu lực và đã chấm công vào."""
        return self.phan_ca_id is not None and self.da_cham_vao


def _ca_hien_tai(conn, nhan_vien_id: int | None) -> dict:
    if nhan_vien_id is None:
        return {}
    bay_gio = dong_ho.bay_gio(conn)
    return mot(conn, "SELECT phan_ca_id, da_cham_vao FROM v_phan_ca_khung_gio WHERE nhan_vien_id = ?"
                     " AND ? >= bat_dau AND ? < ket_thuc ORDER BY bat_dau DESC LIMIT 1",
               (nhan_vien_id, bay_gio, bay_gio)) or {}


def con_han_chot_ca(conn, nhan_vien_id: int | None, bay_gio: str) -> bool:
    """QT-HD-07: thu ngân hết ca còn PHUT_CHOT_CA_SAU_GIO phút để đếm két và gửi phiếu chốt ca. Phiếu bị trả lại để đếm lại
    thì tính từ lúc trả lại."""
    if nhan_vien_id is None:
        return False
    return bool(gia_tri(
        conn, "SELECT 1 FROM v_phan_ca_khung_gio k JOIN vi_tri v ON v.id = k.vi_tri_id"
              " LEFT JOIN phieu_chot_ca c ON c.phan_ca_id = k.phan_ca_id AND c.trang_thai = 'Trả lại'"
              " WHERE k.nhan_vien_id = ? AND v.ma = 'THU_NGAN' AND k.da_cham_vao AND k.ngay = ? AND k.ket_thuc <= ?"
              " AND ? <= datetime(max(k.ket_thuc, coalesce(c.thoi_diem_tra_lai, '')), '+' || coalesce("
              "(SELECT gia_tri FROM tham_so WHERE ma = 'PHUT_CHOT_CA_SAU_GIO'), 30) || ' minutes')",
        (nhan_vien_id, dong_ho.ngay_kd_cua(bay_gio), bay_gio, bay_gio[:16] + ":00")))       # đúng phút cuối vẫn được chốt


def con_duoc_truc(conn, nhan_vien_id: int, bay_gio: str) -> bool:
    """QT-NV-07: ca trong ngày kinh doanh chưa kết thúc, ca đang chạy (kể cả ca bắt đầu trước 06:00, lúc ngày kinh doanh
    còn là hôm trước), thu ngân vừa hết ca còn hạn chốt ca, hoặc có tên trong danh sách đóng quán còn hiệu lực."""
    from app.nhan_vien import dong_quan
    return bool(gia_tri(conn, "SELECT 1 FROM v_phan_ca_khung_gio WHERE nhan_vien_id = ? AND (ngay = ? OR bat_dau <= ?)"
                              " AND ket_thuc > ?", (nhan_vien_id, dong_ho.ngay_kd_cua(bay_gio), bay_gio, bay_gio))) \
        or con_han_chot_ca(conn, nhan_vien_id, bay_gio) or dong_quan.co_ten(conn, nhan_vien_id, bay_gio)


def kiem_con_lam(conn, nhan_vien_id: int | None) -> None:
    """QT-NV-01: tài khoản bị khóa từ ngày nghỉ việc, không đợi đến lần chạy việc tự động."""
    nghi = gia_tri(conn, "SELECT ngay_nghi_viec FROM nhan_vien WHERE id = ?", (nhan_vien_id,)) if nhan_vien_id else None
    if nghi and nghi <= dong_ho.bay_gio(conn)[:10]:
        raise chua_dang_nhap("Tài khoản đã khóa: nhân viên đã nghỉ việc")


def dung_nguoi_goi(conn, tai_khoan_id: int, thiet_bi_id: int | None = None,
                   nhan_vien_truc_id: int | None = None) -> NguoiGoi:
    """Dựng NguoiGoi từ CSDL. Dùng chung cho bản tạm và kiểm thử."""
    tk = mot(conn, "SELECT * FROM tai_khoan WHERE id = ? AND trang_thai = 'Hoạt động'", (tai_khoan_id,))
    if tk is None:
        raise chua_dang_nhap("Tài khoản không tồn tại hoặc đã khóa")
    if tk["loai"] == "Cá nhân":
        nv_id = tk["nhan_vien_id"]
        kiem_con_lam(conn, nv_id)
        vai = nhieu(conn, "SELECT vt.ma, pq.quyen_bep_truong FROM phan_quyen pq JOIN vai_tro vt ON vt.id = pq.vai_tro_id"
                          " WHERE pq.tai_khoan_id = ?", (tai_khoan_id,))
        vai_tro = frozenset(v["ma"] for v in vai)
        bep_truong = any(v["quyen_bep_truong"] for v in vai)
    else:
        nv_id = nhan_vien_truc_id
        if nv_id is None and thiet_bi_id is not None:
            nv_id = gia_tri(conn, "SELECT nhan_vien_id FROM v_nguoi_truc_hien_tai WHERE thiet_bi_id = ?", (thiet_bi_id,))
            if nv_id is not None and not con_duoc_truc(conn, nv_id, dong_ho.bay_gio(conn)):
                nv_id = None            # hết ca mà chưa giao máy: máy đòi chọn người trực mới (QT-NV-07)
        vai_tro = frozenset(filter(None, [gia_tri(conn, "SELECT ma FROM vai_tro WHERE id = ?", (tk["vai_tro_id"],))]))
        bep_truong = False
    nv = mot(conn, "SELECT nv.ho_ten, v.ma AS vi_tri FROM nhan_vien nv JOIN vi_tri v ON v.id = nv.vi_tri_id"
                   " WHERE nv.id = ?", (nv_id,)) if nv_id else None
    ca = _ca_hien_tai(conn, nv_id)
    return NguoiGoi(
        tai_khoan_id=tai_khoan_id, loai_tai_khoan=tk["loai"], loai_may=tk["loai_may"], thiet_bi_id=thiet_bi_id,
        nhan_vien_id=nv_id, ho_ten=nv["ho_ten"] if nv else None, vai_tro=vai_tro, la_bep_truong=bep_truong,
        vi_tri=nv["vi_tri"] if nv else None, phan_ca_id=ca.get("phan_ca_id"), da_cham_vao=bool(ca.get("da_cham_vao")),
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
    if not chu_ky or not hmac.compare_digest(chu_ky.encode(), _ky(noi_dung).encode()):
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
        return ca_nhan and "QUAN_LY_CA" in nguoi.vai_tro and nguoi.trong_ca
    if ma == "BEP_TRUONG":
        return ca_nhan and "BEP_BAR" in nguoi.vai_tro and nguoi.la_bep_truong and nguoi.trong_ca
    if ma in _MAY:
        if nguoi.loai_tai_khoan != "Máy" or nguoi.loai_may != _MAY[ma]:
            return False
        return ma == "MAY_CHAM_CONG" or nguoi.trong_ca
    if ma in _VAI_TRONG_CA:
        vai_tro, vi_tri, vai = _VAI_TRONG_CA[ma]
        if ca_nhan or vai_tro not in nguoi.vai_tro or not nguoi.trong_ca:    # nghiệp vụ làm trên máy của quán (QT-NV-01)
            return False
        p = phan_ca_hien_tai(conn, nguoi)
        return p is not None and (vi_tri is None or p["ma_vi_tri"] == vi_tri) \
            and (vai is None or p["vai_thu_ngan"] in vai)
    if ma == "CHOT_CA_TRE":
        return not ca_nhan and nguoi.loai_may == "Thu ngân" and con_han_chot_ca(conn, nguoi.nhan_vien_id, dong_ho.bay_gio(conn))
    if ma.startswith("DONG_QUAN:"):
        if nguoi.nhan_vien_id is None:
            return False
        viec = ma.split(":", 1)[1]
        if ca_nhan and viec in ("Thanh toán bàn cuối", "Chốt ca"):           # việc của thu ngân, làm trên máy thu ngân
            return False
        from app.nhan_vien import dong_quan
        return dong_quan.co_viec(conn, nguoi.nhan_vien_id, viec, dong_ho.bay_gio(conn))
    raise ValueError(f"Mã quyền không có: {ma}")


def co_mot_quyen(conn, nguoi: NguoiGoi, *ma: str) -> bool:
    return any(co_quyen(conn, nguoi, m) for m in ma)


def tu_choi(nguoi: NguoiGoi, *ma: str) -> LoiApi:
    """Lỗi 403 nêu lý do khi người gọi thiếu điều kiện về ca (QT-NV-04), máy hoặc người trực (QT-NV-07)."""
    can_ca = [m for m in ma if m in _VAI_TRONG_CA or m in ("QUAN_LY_CA", "BEP_TRUONG") or m in _MAY]
    may = nguoi.loai_tai_khoan == "Máy"
    dung_vai = any((may and nguoi.loai_may == _MAY.get(m)) or
                   ("BEP_BAR" if m == "BEP_TRUONG" else _VAI_TRONG_CA.get(m, (m,))[0]) in nguoi.vai_tro for m in can_ca)
    if not dung_vai:
        return khong_du_quyen()
    if may and nguoi.nhan_vien_id is None:
        return khong_du_quyen("Máy chưa có người trực đang trong ca. Chọn người trực máy rồi làm lại (QT-NV-07)")
    if not may and not any(m in ("QUAN_LY_CA", "BEP_TRUONG") for m in can_ca):
        return khong_du_quyen("Việc này làm trên máy đặt tại quán, không làm trên tài khoản cá nhân (QT-NV-01)")
    if nguoi.phan_ca_id is None:
        return khong_du_quyen("Ngoài giờ ca của bạn: ca chưa bắt đầu hoặc đã hết (QT-NV-04)")
    if not nguoi.da_cham_vao:
        return khong_du_quyen("Bạn chưa chấm công vào ca này nên chưa thao tác được (QT-NV-04)")
    return khong_du_quyen()


def kiem_tra(conn, nguoi: NguoiGoi, *ma: str) -> NguoiGoi:
    if not co_mot_quyen(conn, nguoi, *ma):
        raise tu_choi(nguoi, *ma)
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
        # Mã riêng để màn chấm công phân biệt "gõ sai PIN" với "phiên của máy hết hạn" (cùng là 401)
        raise LoiApi(401, "SAI_DANG_NHAP", "Sai tên đăng nhập hoặc mã PIN")
    kiem_con_lam(conn, tk["nhan_vien_id"])
    return tk["nhan_vien_id"]


def khoa_tai_khoan_cua_nhan_vien(conn, nhan_vien_id: int, ly_do: str) -> None:
    """Khóa tài khoản cá nhân của nhân viên nghỉ việc (QT-NV-01); đóng lượt trực máy đang mở của người đó."""
    bay_gio = dong_ho.bay_gio(conn)
    conn.execute("UPDATE tai_khoan SET trang_thai = 'Đã khóa', thoi_diem_khoa = ? WHERE nhan_vien_id = ?"
                 " AND trang_thai = 'Hoạt động'", (bay_gio, nhan_vien_id))
    conn.execute("UPDATE luot_truc_may SET gio_giao = ? WHERE nhan_vien_id = ? AND gio_giao IS NULL AND gio_nhan < ?",
                 (bay_gio, nhan_vien_id, bay_gio))
