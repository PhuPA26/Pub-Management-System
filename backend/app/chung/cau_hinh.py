"""Đọc cấu hình từ biến môi trường và file backend/.env (biến môi trường thật được ưu tiên)."""
from __future__ import annotations

import os
import secrets
from dataclasses import dataclass
from pathlib import Path

THU_MUC_BACKEND = Path(__file__).resolve().parents[2]
THU_MUC_REPO = THU_MUC_BACKEND.parent


def _doc_file_env() -> dict[str, str]:
    duong_dan = THU_MUC_BACKEND / ".env"
    ket_qua: dict[str, str] = {}
    if duong_dan.exists():
        for dong in duong_dan.read_text(encoding="utf-8").splitlines():
            dong = dong.strip()
            if not dong or dong.startswith("#") or "=" not in dong:
                continue
            khoa, gia_tri = dong.split("=", 1)
            ket_qua[khoa.strip()] = gia_tri.strip()
    return ket_qua


_BI_MAT_NGAU_NHIEN = secrets.token_hex(32)


@dataclass(frozen=True)
class CauHinh:
    duong_dan_csdl: Path
    gio_gia_lap: str | None
    bat_viec_tu_dong: bool
    chu_ky_viec_giay: int
    thu_muc_anh: Path
    muc_nhat_ky: str
    bi_mat_token: str           # khóa ký token đăng nhập; trống thì sinh ngẫu nhiên mỗi lần chạy
    gio_het_han_token: int
    hien_ma_otp: bool           # trả mã OTP trong phản hồi: ai biết số điện thoại cũng chiếm được tài khoản, chỉ bật khi demo
    mat_khau_mau: str           # mật khẩu đặt cho tài khoản mẫu khi tạo CSDL (tao_csdl.py)
    pin_mau: str


def _duong_dan(gia_tri: str) -> Path:
    p = Path(gia_tri)
    return p if p.is_absolute() else THU_MUC_BACKEND / p


def lay() -> CauHinh:
    """Đọc lại mỗi lần gọi để kiểm thử đổi được biến môi trường."""
    env = {**_doc_file_env(), **os.environ}
    gio = (env.get("GIO_GIA_LAP") or "").strip() or None
    return CauHinh(
        duong_dan_csdl=_duong_dan(env.get("DUONG_DAN_CSDL", "quan_nhau.db")),
        gio_gia_lap=gio,
        bat_viec_tu_dong=env.get("BAT_VIEC_TU_DONG", "1") == "1",
        chu_ky_viec_giay=int(env.get("CHU_KY_VIEC_GIAY", "30")),
        thu_muc_anh=_duong_dan(env.get("THU_MUC_ANH", "du_lieu/anh")),
        muc_nhat_ky=env.get("MUC_NHAT_KY", "INFO"),
        bi_mat_token=env.get("BI_MAT_TOKEN", "").strip() or _BI_MAT_NGAU_NHIEN,
        gio_het_han_token=int(env.get("GIO_HET_HAN_TOKEN", "12")),
        hien_ma_otp=env.get("HIEN_MA_OTP", "0") == "1",
        mat_khau_mau=env.get("MAT_KHAU_MAU", "songque123"),
        pin_mau=env.get("PIN_MAU", "123456"),
    )
