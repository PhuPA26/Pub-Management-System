"""Hàm dùng chung của F1.1 (và F1.2): quyền theo loại bàn, phục vụ theo khu, tham số, đọc bàn."""
from __future__ import annotations

from app.chung import dong_ho, nhat_ky, thong_bao
from app.chung.ket_noi import gia_tri, mot, nhieu
from app.chung.loi import khong_du_quyen, khong_tim_thay, vi_pham
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen


def tham_so(conn, ma: str, mac_dinh: float) -> float:
    v = gia_tri(conn, "SELECT gia_tri FROM tham_so WHERE ma = ?", (ma,))
    try:
        return float(v) if v is not None else mac_dinh
    except ValueError:
        return mac_dinh


def lay_ban(conn, ma: str) -> dict:
    b = mot(conn, "SELECT b.*, k.ma AS ma_khu, k.ten AS ten_khu, k.loai_xep, k.la_phong_rieng FROM ban b"
                  " JOIN khu_vuc k ON k.id = b.khu_vuc_id WHERE b.ma = ? OR b.id = ?",
            (str(ma).upper(), int(ma) if str(ma).isdigit() else -1))
    if b is None:
        raise khong_tim_thay(f"bàn {ma}")
    return b


def lay_ban_dang_dung(conn, ma: str) -> dict:
    """Bàn sắp nhận khách (xếp, ghép, chuyển, tách, đặt trước): bàn đã ngừng dùng thì không nhận."""
    b = lay_ban(conn, ma)
    if not b["dang_dung"]:
        raise vi_pham("F1.0.3", f"Bàn {b['ma']} đã ngừng dùng")
    return b


def quyen_xep(loai_xep: str) -> tuple[str, ...]:
    """QT-BG-01: bàn thường do thu ngân phụ trách bàn xếp; phòng VIP do quản lý ca."""
    return ("QUAN_LY_CA",) if loai_xep == "VIP" else ("THU_NGAN_BAN",)


def kiem_quyen_xep(conn, ng: NguoiGoi, *loai_xep: str) -> None:
    loai = set(loai_xep)
    can = ("QUAN_LY_CA",) if "VIP" in loai else ("THU_NGAN_BAN",)
    if not co_mot_quyen(conn, ng, *can):
        raise khong_du_quyen("QT-BG-01: " + ("phòng VIP và chuyển giữa bàn thường với phòng VIP do quản lý ca xếp"
                                             if "VIP" in loai else "bàn thường do thu ngân phụ trách bàn trong ca xếp"))


def order_mo_cua_ban(conn, ban_id: int) -> dict | None:
    return mot(conn, "SELECT o.*, m.vai_tro AS vai_ban FROM v_ban_dang_mo m JOIN don_goi_mon o ON o.id = m.don_goi_mon_id"
                     " WHERE m.ban_id = ?", (ban_id,))


def ban_cua_order(conn, order_id: int) -> list[dict]:
    return nhieu(conn, "SELECT b.*, k.ma AS ma_khu, k.loai_xep, m.vai_tro FROM v_ban_dang_mo m JOIN ban b ON b.id = m.ban_id"
                       " JOIN khu_vuc k ON k.id = b.khu_vuc_id WHERE m.don_goi_mon_id = ?"
                       " ORDER BY m.vai_tro DESC, b.ma", (order_id,))


def phuc_vu_khu(conn, khu_vuc_ids) -> list[int]:
    """Phục vụ đang trong ca được phân khu (phan_ca.khu_vuc_id) – nhận thông báo của bàn (QT-BG-08)."""
    ids = list(khu_vuc_ids)
    if not ids:
        return []
    bay_gio = dong_ho.bay_gio(conn)
    dau = ",".join("?" for _ in ids)
    return [r["nhan_vien_id"] for r in nhieu(
        conn, f"SELECT DISTINCT k.nhan_vien_id FROM v_phan_ca_khung_gio k WHERE k.khu_vuc_id IN ({dau})"
              " AND ? >= k.bat_dau AND ? < k.ket_thuc", (*ids, bay_gio, bay_gio))]


def thu_ngan_trong_ca(conn, *vai: str) -> list[int]:
    bay_gio = dong_ho.bay_gio(conn)
    dau = ",".join("?" for _ in vai)
    return [r["nhan_vien_id"] for r in nhieu(
        conn, f"SELECT DISTINCT nhan_vien_id FROM v_phan_ca_khung_gio WHERE vai_thu_ngan IN ({dau})"
              " AND ? >= bat_dau AND ? < ket_thuc", (*vai, bay_gio, bay_gio))]


def nha_ban(conn, ng: NguoiGoi | None, ban_id: int | None, ly_do: str) -> None:
    """Bàn giữ cho khách đặt trước về Trống (hủy, không đến, đổi bàn), báo thu ngân nếu đang có khách chờ (QT-BG-02)."""
    if not ban_id or not conn.execute("UPDATE ban SET trang_thai = 'Trống' WHERE id = ? AND trang_thai = 'Đã đặt'",
                                      (ban_id,)).rowcount:
        return
    nhat_ky.ghi(conn, ng, "ban", ban_id, "Đổi trạng thái", {"trang_thai": "Đã đặt"}, {"trang_thai": "Trống"}, ly_do=ly_do)
    bao_khach_cho(conn, lay_ban(conn, ban_id))


def bao_khach_cho(conn, b: dict) -> None:
    if b["loai_xep"] != "Thường":
        return
    cho = gia_tri(conn, "SELECT count(*) FROM dat_ban WHERE loai = 'Danh sách chờ' AND trang_thai = 'Chờ đến'"
                        " AND so_khach <= ?", (b["so_cho"],))
    if cho:
        thong_bao.gui(conn, thu_ngan_trong_ca(conn, "Phụ trách bàn", "Cả hai"), "Bàn trống",
                      f"Bàn {b['ma']} ({b['so_cho']} chỗ) vừa trống, có {cho} nhóm khách đang chờ hợp số chỗ",
                      "ban", b["id"])


def quan_ly_ca_trong_ca(conn) -> list[int]:
    return thong_bao.nguoi_theo_vi_tri(conn, "QUAN_LY_CA", chi_trong_ca=True)


def kiem_khu_cua_ban(conn, ng: NguoiGoi, b: dict) -> None:
    """QT-BG-08: phục vụ chỉ dọn bàn trong khu được phân; thu ngân phụ trách bàn và quản lý ca dọn được mọi khu."""
    if co_mot_quyen(conn, ng, "THU_NGAN_BAN", "QUAN_LY_CA"):
        return
    khu = gia_tri(conn, "SELECT khu_vuc_id FROM phan_ca WHERE id = ?", (ng.phan_ca_id,)) if ng.phan_ca_id else None
    if khu != b["khu_vuc_id"]:
        raise khong_du_quyen("QT-BG-08: bàn không thuộc khu vực bạn phụ trách trong ca")


def kiem_khu_phuc_vu(conn, ng: NguoiGoi, order_id: int) -> None:
    """6.6: phục vụ chỉ thao tác bàn thuộc khu vực được phân trong ca (bàn chính hoặc bàn ghép)."""
    if co_mot_quyen(conn, ng, "QUAN_LY_CA"):
        return
    khu = gia_tri(conn, "SELECT khu_vuc_id FROM phan_ca WHERE id = ?", (ng.phan_ca_id,)) if ng.phan_ca_id else None
    if khu is None or not gia_tri(conn, "SELECT 1 FROM v_ban_dang_mo m JOIN ban b ON b.id = m.ban_id"
                                        " WHERE m.don_goi_mon_id = ? AND b.khu_vuc_id = ?", (order_id, khu)):
        raise khong_du_quyen("QT-BG-08: bàn không thuộc khu vực bạn phụ trách trong ca")
