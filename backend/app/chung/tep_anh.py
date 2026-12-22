"""Kiểm tra ảnh tải lên, dùng chung cho ảnh món (F1.3.2) và ảnh phòng decor (F1.1.8)."""
from __future__ import annotations

from app.chung.loi import khong_hop_le

# Kiểu do trình duyệt khai chỉ dựa vào đuôi tệp, nên phải đối chiếu với mấy byte đầu của nội dung
DAU_TEP = {"image/jpeg": (b"\xff\xd8\xff", ".jpg"), "image/png": (b"\x89PNG\r\n\x1a\n", ".png")}


def kiem_anh(noi_dung: bytes, kieu: str, toi_da_mb: int) -> str:
    """Trả đuôi tệp để lưu. Gọi trước khi ghi bất cứ thứ gì xuống đĩa."""
    if kieu not in DAU_TEP:
        raise khong_hop_le("Ảnh phải là JPEG hoặc PNG")
    if len(noi_dung) > toi_da_mb * 1024 * 1024:
        raise khong_hop_le(f"Ảnh tối đa {toi_da_mb} MB")
    dau, duoi = DAU_TEP[kieu]
    if not noi_dung.startswith(dau):
        raise khong_hop_le("Tệp rỗng hoặc nội dung không phải ảnh JPEG, PNG")
    return duoi
