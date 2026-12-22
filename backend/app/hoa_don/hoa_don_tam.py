"""Hủy hóa đơn tạm khi order thay đổi (thiết kế CSDL 7.2 bước 7, 7.3, 7.5, 7.6 bước 2). Dùng chung F1.1, F1.2, F1.5.

Gọi trong giao dịch của người gọi.
"""
from __future__ import annotations

from app.chung import dong_ho
from app.chung.ket_noi import nhieu

# Bàn của hóa đơn `h` (v_hoa_don). v_hoa_don.ban_id là bàn hiện tại của order; hóa đơn trả rồi mới chuyển bàn thì giữ bàn
# lúc trả: bàn đi của lần chuyển đầu tiên kể từ giờ thanh toán (DEF-037).
BAN_HOA_DON = ("coalesce((SELECT l.ban_tu_id FROM lich_su_ban_order l WHERE l.don_goi_mon_id = h.don_goi_mon_id"
               " AND l.loai = 'Chuyển bàn' AND l.thoi_diem >= h.thoi_diem_thanh_toan ORDER BY l.id LIMIT 1), h.ban_id)")


def huy_hoa_don_tam(conn, order_ids, ly_do: str) -> list[str]:
    """Hủy mọi hóa đơn Tạm của các order; voucher đang gắn trở về Còn hiệu lực. Trả số hóa đơn đã hủy."""
    ids = [i for i in (order_ids if isinstance(order_ids, (list, tuple, set)) else [order_ids]) if i]
    if not ids:
        return []
    dau = ",".join("?" for _ in ids)
    hd = nhieu(conn, f"SELECT id, so_hoa_don FROM hoa_don WHERE don_goi_mon_id IN ({dau}) AND trang_thai = 'Tạm'", ids)
    if not hd:
        return []
    bay_gio = dong_ho.bay_gio(conn)
    for h in hd:
        conn.execute("UPDATE voucher SET trang_thai = 'Còn hiệu lực', hoa_don_id = NULL WHERE hoa_don_id = ?"
                     " AND trang_thai = 'Đang dùng'", (h["id"],))
        conn.execute("UPDATE hoa_don SET trang_thai = 'Đã hủy', ly_do_huy = ?, thoi_diem_huy = ?, phien_ban = phien_ban + 1"
                     " WHERE id = ?", (ly_do, bay_gio, h["id"]))
    return [h["so_hoa_don"] for h in hd]
