"""Việc tự động của thực đơn."""
from __future__ import annotations

from app.chung.ket_noi import nhieu
from app.chung.viec_tu_dong import viec_quet
from app.kho import ton_kho


@viec_quet("thuc_don.dong_bo_tinh_trang_ban", "Tạm ngưng, mở bán món theo số phần còn bán")
def dong_bo_tinh_trang_ban(conn, bay_gio: str, nguoi=None) -> dict:
    """QT-TD-03: trạng thái món đổi ngay khi tồn đổi; việc này bắt các thay đổi không đi qua giao dịch kho,
    ví dụ bản định mức mới tới giờ hiệu lực."""
    lech = [r["id"] for r in nhieu(
        conn, "SELECT m.id FROM mon m LEFT JOIN v_so_phan_con_ban s ON s.mon_id = m.id WHERE m.co_dinh_muc = 1 AND"
              " ((m.trang_thai = 'Đang bán' AND coalesce(s.so_phan_con_ban, 0) = 0) OR (m.trang_thai = 'Tạm ngưng'"
              " AND m.ly_do_tam_ngung IN ('Hết tồn', 'Lô hết hạn') AND s.so_phan_con_ban > 0))")]
    if lech:
        ton_kho.sau_khi_doi_ton(conn, [], "Định mức mới", nguoi, mon_ids=lech)
    return {"soMon": len(lech)}
