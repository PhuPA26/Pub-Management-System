"""Băm mật khẩu, mã PIN, mã OTP (NFR-02). PBKDF2-SHA256 có muối, thư viện chuẩn của Python.

Cột `mat_khau_bam` ghi "bcrypt hoặc argon2"; PBKDF2-SHA256 cũng là hàm băm mật khẩu chuẩn (NIST SP 800-132)
và không cần thêm thư viện. Định dạng lưu: pbkdf2_sha256$<số vòng>$<muối hex>$<băm hex>.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets

SO_VONG = 120_000
SO_VONG_OTP = 1_000          # mã OTP sống 5 phút, tối đa 5 lần thử: không cần băm chậm


def bam(chuoi: str, so_vong: int = SO_VONG) -> str:
    muoi = secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", chuoi.encode("utf-8"), bytes.fromhex(muoi), so_vong).hex()
    return f"pbkdf2_sha256${so_vong}${muoi}${h}"


def kiem(da_bam: str | None, chuoi: str | None) -> bool:
    """Sai định dạng (chỗ giữ chỗ CHUA_DAT_MAT_KHAU của dữ liệu mẫu) thì luôn sai."""
    if not da_bam or not chuoi or not da_bam.startswith("pbkdf2_sha256$"):
        return False
    try:
        _, so_vong, muoi, h = da_bam.split("$")
        tinh = hashlib.pbkdf2_hmac("sha256", chuoi.encode("utf-8"), bytes.fromhex(muoi), int(so_vong)).hex()
    except ValueError:
        return False
    return hmac.compare_digest(tinh, h)


def dau_van_tay(da_bam: str | None) -> str:
    """8 ký tự đại diện cho mật khẩu hiện tại, ghi vào token: đổi mật khẩu thì token cũ hết hiệu lực."""
    return hashlib.sha256((da_bam or "").encode()).hexdigest()[:8]


def kiem_tra_do_manh(mat_khau: str) -> str | None:
    if len(mat_khau) < 8:
        return "Mật khẩu ít nhất 8 ký tự"
    if not (any(c.isalpha() for c in mat_khau) and any(c.isdigit() for c in mat_khau)):
        return "Mật khẩu phải có cả chữ và số"
    return None


def kiem_tra_pin(pin: str) -> str | None:
    if not (pin.isascii() and pin.isdigit()) or not 4 <= len(pin) <= 6:
        return "Mã PIN gồm 4 đến 6 chữ số"
    return None
