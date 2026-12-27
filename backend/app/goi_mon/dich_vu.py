"""F1.2 Gọi món, bếp và bar (thiết kế CSDL 7.2, 7.3, 7.4, 7.13; QT-BG-03, 04, 06, 07, 09; QT-KH-06).

Giữ tồn khi gửi món, trả tồn khi hủy hoặc trả lại, xuất hao hụt khi duyệt hủy sau chế biến. Xuất bán do trigger làm
khi thanh toán (7.7).
"""
from __future__ import annotations

from app.ban.chung import ban_cua_order, kiem_khu_phuc_vu, lay_ban, order_mo_cua_ban, phuc_vu_khu, quan_ly_ca_trong_ca, tham_so
from app.ban.dich_vu_ban import tach_dong_order, ve_dang_phuc_vu
from app.chung import dong_ho, nhat_ky, thong_bao
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.kieu import lam_tron, nguoi as kieu_nguoi
from app.chung.loi import khong_du_quyen, khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen
from app.hoa_don.hoa_don_tam import huy_hoa_don_tam
from app.kho import ton_kho

TRAM = {"Bếp": ("Bếp", "Bếp nướng"), "Bar": ("Bar",)}
PHUT_HIEN_VUA_HUY = 10


def _bao_tram(conn, d: dict, noi_dung: str, dong_id: int | None = None) -> None:
    """QT-BG-04: hủy món thì người đang nấu, pha món đó phải biết ngay (tên bàn ghép vào đầu câu)."""
    vi_tri = ("PHA_CHE",) if d["noi_che_bien"] in TRAM["Bar"] else ("BEP_TRUONG", "PHU_BEP")
    thong_bao.gui(conn, thong_bao.nguoi_theo_vi_tri(conn, *vi_tri, chi_trong_ca=True), "Hủy món",
                  f"Bàn {_ma_ban(conn, d['don_goi_mon_id'])}: {noi_dung}", "dong_order", dong_id or d["id"])


def _ma_ban(conn, order_id: int) -> str:
    return gia_tri(conn, "SELECT b.ma FROM don_goi_mon o JOIN ban b ON b.id = o.ban_id WHERE o.id = ?", (order_id,))


# --------------------------------------------------------------------------- đọc
def _mau(conn, d: dict, bay_gio: str) -> str | None:
    """QT-BG-09: vàng khi đã qua TY_LE_CANH_BAO_VANG % thời gian chuẩn, đỏ khi quá hạn ra món."""
    if d["trang_thai"] not in ("Chờ làm", "Đang làm") or not d["han_ra_mon"]:
        return None
    if bay_gio > d["han_ra_mon"]:
        return "Đỏ"
    bat_dau = d["thoi_diem_xac_nhan"] or d["thoi_diem_goi"]
    tong = dong_ho.so_giay(bat_dau, d["han_ra_mon"]) or 1       # theo giây: món chuẩn 3 phút tới 80% lúc 2 phút 24 giây
    return "Vàng" if dong_ho.so_giay(bat_dau, bay_gio) * 100 >= tong * tham_so(conn, "TY_LE_CANH_BAO_VANG", 80) else None


def _dong_chai(d: dict) -> bool:
    """QT-BG-06: chỉ đồ uống đóng chai, đóng lon mới trả lại được; bia hơi, trà chanh đã rót thì không."""
    return d["loai_nhom"] == "Đồ uống" and d["don_vi_ban"].strip().lower() in ("chai", "lon")


def _dong(conn, d: dict, bay_gio: str) -> dict:
    return {"id": d["id"], "monId": d["mon_id"], "ma": d["ma"], "ten": d["ten"], "loaiNhom": d["loai_nhom"],
            "traLaiDuoc": _dong_chai(d), "noiCheBien": d["noi_che_bien"], "soLuongGoi": d["so_luong_goi"],
            "soLuongTraLai": d["so_luong_tra_lai"],
            "soLuongHuy": d["so_luong_huy"], "soLuongTinh": d["so_luong_tinh"], "gia": d["gia_luc_goi"],
            "thanhTien": d["so_luong_tinh"] * d["gia_luc_goi"], "ghiChu": d["ghi_chu"], "nguon": d["nguon"],
            "trangThai": d["trang_thai"], "thoiDiemGoi": d["thoi_diem_goi"], "hanRaMon": d["han_ra_mon"],
            "thoiDiemXong": d["thoi_diem_xong"], "mau": _mau(conn, d, bay_gio), "tachTuDongId": d["tach_tu_dong_id"],
            "huyChoDuyet": gia_tri(conn, "SELECT so_luong FROM huy_mon WHERE dong_order_id = ? AND trang_thai = 'Chờ duyệt'",
                                   (d["id"],))}


def _dong_order(conn, where: str, ts: tuple) -> list[dict]:
    return nhieu(conn, "SELECT d.*, m.ma, m.ten, m.noi_che_bien, m.thoi_gian_chuan_phut, m.don_vi_ban, n.loai AS loai_nhom"
                       " FROM v_dong_order d JOIN mon m ON m.id = d.mon_id JOIN nhom_mon n ON n.id = m.nhom_mon_id"
                       f" WHERE {where}", ts)


def chi_tiet_order(conn, order_id: int) -> dict:
    o = mot(conn, "SELECT * FROM don_goi_mon WHERE id = ?", (order_id,))
    if o is None:
        raise khong_tim_thay("order")
    bay_gio = dong_ho.bay_gio(conn)
    dong = [_dong(conn, d, bay_gio) for d in _dong_order(conn, "d.don_goi_mon_id = ? ORDER BY d.thoi_diem_goi, d.id",
                                                          (order_id,))]
    cac_ban = ban_cua_order(conn, order_id) if o["trang_thai"] == "Đang mở" else \
        nhieu(conn, "SELECT b.*, 'Bàn chính' AS vai_tro FROM ban b WHERE b.id = ?", (o["ban_id"],))
    return {"id": o["id"], "soOrder": o["so_order"], "ngayKd": o["ngay_kd"], "trangThai": o["trang_thai"],
            "soKhach": o["so_khach"], "thoiDiemMo": o["thoi_diem_mo"], "phienBan": o["phien_ban"],
            "banChinh": next((b["ma"] for b in cac_ban if b["vai_tro"] == "Bàn chính"), None),
            "banGhep": [b["ma"] for b in cac_ban if b["vai_tro"] == "Bàn ghép"],
            "trangThaiBan": next((b["trang_thai"] for b in cac_ban if b["vai_tro"] == "Bàn chính"), None),
            "datBanId": o["dat_ban_id"], "dong": dong, "tamTinh": sum(d["thanhTien"] for d in dong),
            "demTheo": {t: sum(1 for d in dong if d["trangThai"] == t) for t in {d["trangThai"] for d in dong}}}


def order_cua_ban(conn, ma: str) -> dict:
    b = lay_ban(conn, ma)
    o = order_mo_cua_ban(conn, b["id"])
    if o is None:
        raise xung_dot(f"Bàn {b['ma']} không có order đang mở")
    return chi_tiet_order(conn, o["id"])


def thuc_don(conn) -> list[dict]:
    """Thực đơn để gọi món: số phần còn bán, không hiện giá vốn (F1.2.2)."""
    nhom: dict[str, dict] = {}
    for m in nhieu(conn, "SELECT t.*, n.thu_tu FROM v_thuc_don t JOIN mon m ON m.id = t.mon_id"
                         " JOIN nhom_mon n ON n.id = m.nhom_mon_id WHERE n.hien_tren_app = 1 ORDER BY n.thu_tu, t.ma"):
        nhom.setdefault(m["nhom"], {"nhom": m["nhom"], "loai": m["loai_nhom"], "mon": []})["mon"].append(
            {"id": m["mon_id"], "ma": m["ma"], "ten": m["ten"], "donViBan": m["don_vi_ban"], "gia": m["gia"],
             "noiCheBien": m["noi_che_bien"], "trangThai": m["trang_thai"], "lyDoTamNgung": m["ly_do_tam_ngung"],
             "soPhanConBan": m["so_phan_con_ban"]})
    return list(nhom.values())


# --------------------------------------------------------------------------- gửi món (7.2, 7.13)
def gui_mon(conn, ng: NguoiGoi | None, order_id: int, dong: list[dict], nguon: str = "Phục vụ",
            tai_khoan_khach_id: int | None = None) -> dict:
    if not dong:
        raise khong_hop_le("Chọn ít nhất một món")
    if not gia_tri(conn, "SELECT 1 FROM don_goi_mon WHERE id = ?", (order_id,)):
        raise khong_tim_thay("order")
    if nguon == "Phục vụ":
        kiem_khu_phuc_vu(conn, ng, order_id)
    with giao_dich(conn):
        o = mot(conn, "SELECT * FROM don_goi_mon WHERE id = ?", (order_id,))
        if o["trang_thai"] != "Đang mở":
            raise xung_dot("Order không còn mở", "QT-BG-03")
        bay_gio = dong_ho.bay_gio(conn)
        con: dict[int, float] = {}            # tồn khả dụng còn lại trong lần gửi, theo nguyên liệu
        da_gui, bi_chan, nl_doi = [], [], set()

        def ghi_bi_chan(mon_id: int, so_luong: int, con_lai: int) -> None:
            them(conn, "nhat_ky_goi_bi_chan", {"ngay_kd": o["ngay_kd"], "thoi_diem": bay_gio, "don_goi_mon_id": order_id,
                                               "mon_id": mon_id, "so_luong_goi": so_luong, "so_phan_con_lai": con_lai,
                                               "nguon": nguon, "nhan_vien_id": ng.nhan_vien_id if ng else None})
        for i, x in enumerate(dong):
            m = mot(conn, "SELECT m.*, g.gia FROM mon m LEFT JOIN v_gia_hien_hanh g ON g.mon_id = m.id WHERE m.id = ?",
                    (x["mon_id"],))
            if m is None:
                raise khong_hop_le(f"Không có món {x['mon_id']}", [{"truong": f"dong[{i}].monId", "message": "Không có món"}])
            if m["trang_thai"] != "Đang bán":
                if m["trang_thai"] == "Tạm ngưng":       # khách vẫn hỏi món đang hết: tính vào số lần bị chặn (QT-BC-05)
                    ghi_bi_chan(m["id"], x["so_luong"], 0)
                bi_chan.append({"monId": m["id"], "ten": m["ten"], "soLuongGoi": x["so_luong"], "soPhanConLai": 0,
                                "lyDo": f"Món {m['trang_thai'].lower()}" + (f" ({m['ly_do_tam_ngung']})" if m["ly_do_tam_ngung"] else "")})
                continue
            if m["gia"] is None:
                raise vi_pham("QT-TD-01", f"Món {m['ten']} chưa có giá hiện hành")
            dm = nhieu(conn, "SELECT nguyen_lieu_id, luong_dung FROM v_dinh_muc_hien_hanh WHERE mon_id = ?", (m["id"],)) \
                if m["co_dinh_muc"] else []
            for r in dm:
                if r["nguyen_lieu_id"] not in con:
                    con[r["nguyen_lieu_id"]] = ton_kho.ton_kha_dung(conn, r["nguyen_lieu_id"])
            thieu = [r for r in dm if round(x["so_luong"] * r["luong_dung"], 3) > round(con[r["nguyen_lieu_id"]], 3) + 0.0005]
            if thieu:
                # cùng cách tính với v_thuc_don.so_phan_con_ban; chia lấy nguyên số thực thì 4,0 // 0,4 = 9
                con_lai = min(int((max(con[r["nguyen_lieu_id"]], 0) + 0.0005) / r["luong_dung"]) for r in dm)
                ghi_bi_chan(m["id"], x["so_luong"], con_lai)
                bi_chan.append({"monId": m["id"], "ten": m["ten"], "soLuongGoi": x["so_luong"], "soPhanConLai": con_lai,
                                "lyDo": "Không đủ tồn (QT-BG-03)"})
                continue
            qr = nguon == "QR"
            d_id = them(conn, "dong_order", {
                "don_goi_mon_id": order_id, "mon_id": m["id"], "so_luong_goi": x["so_luong"], "gia_luc_goi": m["gia"],
                "ghi_chu": x.get("ghi_chu"), "nguon": nguon, "nguoi_goi_id": ng.nhan_vien_id if ng else None,
                "tai_khoan_khach_id": tai_khoan_khach_id, "thoi_diem_goi": bay_gio,
                "han_ra_mon": None if qr else dong_ho.cong_phut(bay_gio, m["thoi_gian_chuan_phut"]),
                "trang_thai": "Chờ xác nhận" if qr else "Chờ làm"})
            for r in dm:
                q = round(x["so_luong"] * r["luong_dung"], 3)
                them(conn, "giu_ton", {"dong_order_id": d_id, "nguyen_lieu_id": r["nguyen_lieu_id"],
                                       "luong_moi_don_vi": r["luong_dung"], "luong_giu": q, "thoi_diem_giu": bay_gio})
                con[r["nguyen_lieu_id"]] -= q
                nl_doi.add(r["nguyen_lieu_id"])
            da_gui.append({"dongOrderId": d_id, "monId": m["id"], "ten": m["ten"], "soLuong": x["so_luong"]})
        if da_gui:
            huy_hoa_don_tam(conn, [order_id], "Gọi thêm món")
            ve_dang_phuc_vu(conn, order_id)
            conn.execute("UPDATE don_goi_mon SET phien_ban = phien_ban + 1 WHERE id = ?", (order_id,))
        hq = ton_kho.sau_khi_doi_ton(conn, nl_doi, "Giữ tồn", ng) if nl_doi else {"monTamNgung": []}
        if nguon == "QR" and da_gui:
            khu = {b["khu_vuc_id"] for b in ban_cua_order(conn, order_id)}
            ban_chinh = gia_tri(conn, "SELECT ma FROM ban WHERE id = ?", (o["ban_id"],))
            thong_bao.gui(conn, phuc_vu_khu(conn, khu), "Gọi món QR",
                          f"Bàn {ban_chinh} gọi qua QR {len(da_gui)} món, chờ xác nhận", "don_goi_mon", order_id)
        nhat_ky.ghi(conn, ng, "don_goi_mon", order_id, "Gửi món", moi={"daGui": da_gui, "biChan": bi_chan, "nguon": nguon})
    return {"daGui": da_gui, "biChan": bi_chan, "monTamNgung": hq["monTamNgung"]}


# --------------------------------------------------------------------------- hủy, trả lại, xác nhận (7.3, 7.4, 7.13)
def dong(conn, dong_id: int) -> dict:
    d = _dong_order(conn, "d.id = ?", (dong_id,))
    if not d:
        raise khong_tim_thay("dòng order")
    return d[0]


def _dong_cua(conn, dong_id: int) -> dict:
    d = dong(conn, dong_id)
    if gia_tri(conn, "SELECT trang_thai FROM don_goi_mon WHERE id = ?", (d["don_goi_mon_id"],)) != "Đang mở":
        raise xung_dot("Order đã đóng", "QT-BG-04")
    return d


def _tra_giu(conn, dong_id: int, so_luong: int) -> set[int]:
    nl = set()
    for g in nhieu(conn, "SELECT * FROM v_giu_ton WHERE dong_order_id = ?", (dong_id,)):
        conn.execute("UPDATE giu_ton SET luong_da_tra = round(luong_da_tra + ?, 3) WHERE dong_order_id = ? AND nguyen_lieu_id = ?",
                     (round(so_luong * g["luong_moi_don_vi"], 3), dong_id, g["nguyen_lieu_id"]))
        nl.add(g["nguyen_lieu_id"])
    return nl


def huy_ngay(conn, ng: NguoiGoi | None, d: dict, so_luong: int, giai_doan: str, ly_do: str) -> None:
    """Hủy có hiệu lực ngay (trước chế biến, từ chối hoặc khách hủy dòng QR): huy_mon Đã hủy, trả giữ tồn."""
    huy_hoa_don_tam(conn, [d["don_goi_mon_id"]], "Hủy món")
    them(conn, "huy_mon", {"dong_order_id": d["id"], "so_luong": so_luong, "giai_doan": giai_doan, "ly_do": ly_do,
                           "nguoi_de_nghi_id": ng.nhan_vien_id if ng else None, "thoi_diem_de_nghi": dong_ho.bay_gio(conn),
                           "trang_thai": "Đã hủy"})
    if so_luong == d["so_luong_tinh"]:
        conn.execute("UPDATE dong_order SET trang_thai = 'Đã hủy' WHERE id = ?", (d["id"],))
    nl = _tra_giu(conn, d["id"], so_luong)
    conn.execute("UPDATE don_goi_mon SET phien_ban = phien_ban + 1 WHERE id = ?", (d["don_goi_mon_id"],))
    if nl:
        ton_kho.sau_khi_doi_ton(conn, nl, "Trả tồn giữ", ng)
    if d["trang_thai"] == "Chờ làm":                     # dòng Chờ xác nhận chưa tới màn hình bếp
        _bao_tram(conn, d, f"hủy {so_luong} {d['ten']}, không làm nữa ({ly_do})")


def huy_truoc_che_bien(conn, ng: NguoiGoi, dong_id: int, so_luong: int, ly_do: str) -> None:
    d = _dong_cua(conn, dong_id)
    kiem_khu_phuc_vu(conn, ng, d["don_goi_mon_id"])
    with giao_dich(conn):
        if d["trang_thai"] != "Chờ làm":
            raise vi_pham("QT-BG-04", f"Dòng đang {d['trang_thai']}; " + ("đề nghị hủy sau chế biến để quản lý ca duyệt"
                                                                          if d["trang_thai"] in ("Đang làm", "Đã xong")
                                                                          else "không hủy được"))
        if so_luong > d["so_luong_tinh"]:
            raise khong_hop_le(f"Chỉ còn {d['so_luong_tinh']} phần")
        huy_ngay(conn, ng, d, so_luong, "Trước chế biến", ly_do)
        nhat_ky.ghi(conn, ng, "dong_order", dong_id, "Hủy trước chế biến", moi={"soLuong": so_luong}, ly_do=ly_do)


def de_nghi_huy(conn, ng: NguoiGoi, dong_id: int, so_luong: int, ly_do: str, cach_xu_ly: str | None = None) -> int:
    """Hủy món bếp đang làm hoặc đã xong (QT-BG-04). Có `cach_xu_ly` là khách trả món đã bưng ra (QT-BG-14)."""
    d = _dong_cua(conn, dong_id)
    kiem_khu_phuc_vu(conn, ng, d["don_goi_mon_id"])
    with giao_dich(conn):
        if cach_xu_ly and d["trang_thai"] != "Đã phục vụ":
            raise vi_pham("QT-BG-14", f"Dòng đang {d['trang_thai']}; món chưa ra bàn thì hủy món, không phải khách trả món")
        if not cach_xu_ly and d["trang_thai"] == "Đã phục vụ":
            raise vi_pham("QT-BG-04", "Món đã ra bàn; dùng Khách trả món")
        if not cach_xu_ly and d["trang_thai"] not in ("Đang làm", "Đã xong"):
            raise vi_pham("QT-BG-04", f"Dòng đang {d['trang_thai']}; " + (
                "dòng Chờ làm thì hủy ngay" if d["trang_thai"] == "Chờ làm" else "chỉ đề nghị hủy món đang làm hoặc đã xong"))
        if gia_tri(conn, "SELECT 1 FROM huy_mon WHERE dong_order_id = ? AND trang_thai = 'Chờ duyệt'", (dong_id,)):
            raise xung_dot("Dòng đã có đề nghị hủy đang chờ duyệt")
        da_tra = gia_tri(conn, "SELECT coalesce(sum(dh.so_luong), 0) FROM dong_hoa_don dh JOIN hoa_don h ON h.id = dh.hoa_don_id"
                               " AND h.trang_thai = 'Đã thanh toán' WHERE dh.dong_order_id = ?", (dong_id,))
        if da_tra and so_luong > d["so_luong_tinh"] - da_tra:
            raise vi_pham("QT-HD-05", "Món đã nằm trong hóa đơn tách đã thanh toán; dùng phiếu hoàn tiền")
        if so_luong > d["so_luong_tinh"]:
            raise khong_hop_le(f"Chỉ còn {d['so_luong_tinh']} phần")
        id_ = them(conn, "huy_mon", {"dong_order_id": dong_id, "so_luong": so_luong, "giai_doan": "Sau chế biến",
                                     "ly_do": ly_do, "nguoi_de_nghi_id": ng.nhan_vien_id,
                                     "thoi_diem_de_nghi": dong_ho.bay_gio(conn), "trang_thai": "Chờ duyệt",
                                     "cach_xu_ly": cach_xu_ly})
        viec = f"khách trả {so_luong} {d['ten']}, {cach_xu_ly.lower()}" if cach_xu_ly else f"đề nghị hủy {so_luong} {d['ten']}"
        thong_bao.gui(conn, quan_ly_ca_trong_ca(conn), "Chờ duyệt", f"Bàn {_ma_ban(conn, d['don_goi_mon_id'])} {viec}: {ly_do}",
                      "huy_mon", id_)
        if d["trang_thai"] == "Đang làm":
            _bao_tram(conn, d, f"khách xin hủy {so_luong} {d['ten']}, tạm dừng chờ quản lý ca duyệt")
        nhat_ky.ghi(conn, ng, "huy_mon", id_, "Thêm", moi={"dongOrderId": dong_id, "soLuong": so_luong}, ly_do=ly_do)
    return id_


def huy_cho_duyet(conn) -> list[dict]:
    return [{"id": h["id"], "ban": h["ban"], "soOrder": h["so_order"], "mon": h["ten"], "dongOrderId": h["dong_order_id"],
             "trangThaiDong": h["tt_dong"], "soLuong": h["so_luong"], "lyDo": h["ly_do"],
             "cachXuLy": h["cach_xu_ly"], "nguoiDeNghi": kieu_nguoi(h["nguoi_de_nghi_id"], h["ho_ten"]), "thoiDiem": h["thoi_diem_de_nghi"],
             "giaTriUocTinh": h["so_luong"] * h["gia_luc_goi"]} for h in nhieu(
        conn, "SELECT h.*, m.ten, d.trang_thai AS tt_dong, d.gia_luc_goi, o.so_order, b.ma AS ban, nv.ho_ten FROM huy_mon h"
              " JOIN dong_order d ON d.id = h.dong_order_id JOIN mon m ON m.id = d.mon_id"
              " JOIN don_goi_mon o ON o.id = d.don_goi_mon_id JOIN ban b ON b.id = o.ban_id"
              " LEFT JOIN nhan_vien nv ON nv.id = h.nguoi_de_nghi_id WHERE h.trang_thai = 'Chờ duyệt'"
              " ORDER BY h.thoi_diem_de_nghi")]


def duyet_huy(conn, ng: NguoiGoi, huy_id: int, duyet: bool, ly_do: str | None) -> dict:
    """7.3 sau chế biến: tách dòng nếu hủy một phần, huy_mon Đã duyệt, dòng Hủy sau chế biến, xuất hao hụt theo lô."""
    h = mot(conn, "SELECT * FROM huy_mon WHERE id = ?", (huy_id,))
    if h is None:
        raise khong_tim_thay("đề nghị hủy món")
    if h["trang_thai"] != "Chờ duyệt":
        raise xung_dot(f"Đề nghị đang {h['trang_thai']}")
    if h["nguoi_de_nghi_id"] == ng.nhan_vien_id:
        raise vi_pham("QT-BG-04", "Không tự duyệt đề nghị của mình")
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        if not duyet:
            conn.execute("UPDATE huy_mon SET trang_thai = 'Từ chối', ly_do_tu_choi = ?, nguoi_duyet_id = ?, thoi_diem_duyet = ?"
                         " WHERE id = ?", (ly_do, ng.nhan_vien_id, bay_gio, huy_id))
            thong_bao.gui(conn, [h["nguoi_de_nghi_id"]], "Hủy món", f"Đề nghị hủy món bị từ chối: {ly_do}", "huy_mon", huy_id)
            d = dong(conn, h["dong_order_id"])
            if d["trang_thai"] == "Đang làm":
                _bao_tram(conn, d, f"không hủy {h['so_luong']} {d['ten']}, làm tiếp")
            nhat_ky.ghi(conn, ng, "huy_mon", huy_id, "Từ chối", ly_do=ly_do)
            return {"trangThai": "Từ chối"}
        d = dong(conn, h["dong_order_id"])
        huy_hoa_don_tam(conn, [d["don_goi_mon_id"]], "Hủy món sau chế biến")
        dong_huy, hao_hut = huy_sau_che_bien(conn, ng, h)
        if h["cach_xu_ly"] == "Làm lại":
            _lam_lai(conn, ng, h, d)
        elif d["trang_thai"] == "Đang làm":
            _bao_tram(conn, d, f"đã duyệt hủy {h['so_luong']} {d['ten']}, dừng làm", dong_huy)
        thong_bao.gui(conn, [h["nguoi_de_nghi_id"]], "Hủy món", f"Đã duyệt hủy {h['so_luong']} {d['ten']}"
                      + (", bếp làm lại phần mới" if h["cach_xu_ly"] == "Làm lại" else ""), "huy_mon", huy_id)
        nhat_ky.ghi(conn, ng, "huy_mon", huy_id, "Duyệt", moi={"dongHuy": dong_huy, "giaTriHaoHut": hao_hut})
    return {"trangThai": "Đã duyệt", "dongHuyId": dong_huy, "giaTriHaoHut": hao_hut}


def huy_sau_che_bien(conn, ng: NguoiGoi, h: dict) -> tuple[int, int]:
    """Cho đề nghị hủy `h` có hiệu lực: tách dòng nếu hủy một phần, xuất hao hụt. Trả (dòng đã hủy, giá trị hao hụt).
    Gọi trong giao dịch của người gọi."""
    bay_gio, huy_id = dong_ho.bay_gio(conn), h["id"]
    d = dong(conn, h["dong_order_id"])
    if h["so_luong"] > d["so_luong_tinh"]:
        raise vi_pham("QT-BG-04", f"Dòng chỉ còn {d['so_luong_tinh']} phần")
    dong_huy = d["id"]
    if h["so_luong"] < d["so_luong_tinh"] or d["so_luong_tra_lai"] or d["so_luong_huy"]:
        dong_huy = tach_dong_order(conn, d, h["so_luong"], d["don_goi_mon_id"])
        conn.execute("UPDATE huy_mon SET dong_order_id = ? WHERE id = ?", (dong_huy, huy_id))
    conn.execute("UPDATE huy_mon SET trang_thai = 'Đã duyệt', nguoi_duyet_id = ?, thoi_diem_duyet = ? WHERE id = ?",
                 (ng.nhan_vien_id, bay_gio, huy_id))
    conn.execute("UPDATE dong_order SET trang_thai = 'Hủy sau chế biến' WHERE id = ?", (dong_huy,))
    hao_hut, nl = 0, set()
    for g in nhieu(conn, "SELECT g.*, nl.loai, nl.gia_von_binh_quan FROM v_giu_ton g JOIN nguyen_lieu nl"
                         " ON nl.id = g.nguyen_lieu_id WHERE g.dong_order_id = ?", (dong_huy,)):
        q = round(g["luong_con_giu"], 3)
        if q <= 0:
            continue
        conn.execute("UPDATE giu_ton SET luong_da_xuat = round(luong_da_xuat + ?, 3) WHERE dong_order_id = ?"
                     " AND nguyen_lieu_id = ?", (q, dong_huy, g["nguyen_lieu_id"]))
        lo = ton_kho.phan_lo_fefo(conn, g["nguyen_lieu_id"], q, dong_ho.ngay_kd_cua(d["thoi_diem_goi"])) \
            if g["loai"] == "Có hạn sử dụng" else [(None, q)]
        for ma_lo, sl in lo:
            conn.execute("INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von,"
                         " huy_mon_id, nhan_vien_id) VALUES (?, ?, ?, ?, 'Xuất hao hụt', ?, ?, ?, ?)",
                         (bay_gio, dong_ho.ngay_kd_cua(bay_gio), g["nguyen_lieu_id"], ma_lo, -sl,
                          round(g["gia_von_binh_quan"], 2), huy_id, ng.nhan_vien_id))
        hao_hut += round(q * g["gia_von_binh_quan"])
        nl.add(g["nguyen_lieu_id"])
    conn.execute("UPDATE huy_mon SET gia_tri_hao_hut = ? WHERE id = ?", (hao_hut, huy_id))
    conn.execute("UPDATE don_goi_mon SET phien_ban = phien_ban + 1 WHERE id = ?", (d["don_goi_mon_id"],))
    if nl:
        ton_kho.sau_khi_doi_ton(conn, nl, "Xuất kho", ng)
    return dong_huy, hao_hut


def _lam_lai(conn, ng: NguoiGoi, h: dict, d: dict) -> None:
    """QT-BG-14: khách trả món và muốn đổi phần khác: dòng mới cùng món, cùng giá lúc gọi, giữ tồn như món gọi mới."""
    dm = nhieu(conn, "SELECT nguyen_lieu_id, luong_dung FROM v_dinh_muc_hien_hanh WHERE mon_id = ?", (d["mon_id"],)) \
        if gia_tri(conn, "SELECT co_dinh_muc FROM mon WHERE id = ?", (d["mon_id"],)) else []
    if gia_tri(conn, "SELECT trang_thai FROM mon WHERE id = ?", (d["mon_id"],)) != "Đang bán" and not dm or any(
            round(h["so_luong"] * r["luong_dung"], 3) > ton_kho.ton_kha_dung(conn, r["nguyen_lieu_id"]) + 0.0005 for r in dm):
        raise vi_pham("QT-BG-14", f"Không còn đủ nguyên liệu để làm lại {d['ten']}; từ chối rồi chọn bỏ khỏi hóa đơn")
    bay_gio = dong_ho.bay_gio(conn)
    moi = them(conn, "dong_order", {
        "don_goi_mon_id": d["don_goi_mon_id"], "mon_id": d["mon_id"], "so_luong_goi": h["so_luong"], "gia_luc_goi": d["gia_luc_goi"],
        "ghi_chu": f"Làm lại: {h['ly_do']}"[:200], "nguon": "Phục vụ", "nguoi_goi_id": h["nguoi_de_nghi_id"], "thoi_diem_goi": bay_gio,
        "han_ra_mon": dong_ho.cong_phut(bay_gio, d["thoi_gian_chuan_phut"]), "trang_thai": "Chờ làm"})
    for r in dm:
        them(conn, "giu_ton", {"dong_order_id": moi, "nguyen_lieu_id": r["nguyen_lieu_id"], "luong_moi_don_vi": r["luong_dung"],
                               "luong_giu": round(h["so_luong"] * r["luong_dung"], 3), "thoi_diem_giu": bay_gio})
    if dm:
        ton_kho.sau_khi_doi_ton(conn, {r["nguyen_lieu_id"] for r in dm}, "Giữ tồn", ng)
    ve_dang_phuc_vu(conn, d["don_goi_mon_id"])
    _bao_tram(conn, d, f"làm lại {h['so_luong']} {d['ten']} ({h['ly_do']})", moi)


def tra_lai(conn, ng: NguoiGoi, dong_id: int, so_luong: int) -> None:
    """QT-BG-06: trả lại đồ uống chưa mở; trả giữ tồn, không ghi sổ cái vì hàng chưa rời sổ sách."""
    d = _dong_cua(conn, dong_id)
    kiem_khu_phuc_vu(conn, ng, d["don_goi_mon_id"])
    with giao_dich(conn):
        if not _dong_chai(d):
            raise vi_pham("QT-BG-06", "Chỉ trả lại đồ uống đóng chai, đóng lon chưa mở")
        if d["trang_thai"] not in ("Đã xong", "Đã phục vụ"):
            raise vi_pham("QT-BG-06", f"Dòng đang {d['trang_thai']}; dòng chưa ra thì hủy")
        if so_luong > d["so_luong_tinh"]:
            raise khong_hop_le(f"Chỉ còn {d['so_luong_tinh']} phần")
        huy_hoa_don_tam(conn, [d["don_goi_mon_id"]], "Trả lại đồ uống")
        them(conn, "tra_lai_do_uong", {"dong_order_id": dong_id, "so_luong": so_luong, "thoi_diem": dong_ho.bay_gio(conn),
                                       "nguoi_ghi_id": ng.nhan_vien_id})
        nl = _tra_giu(conn, dong_id, so_luong)
        conn.execute("UPDATE don_goi_mon SET phien_ban = phien_ban + 1 WHERE id = ?", (d["don_goi_mon_id"],))
        if nl:
            ton_kho.sau_khi_doi_ton(conn, nl, "Trả tồn giữ", ng)
        nhat_ky.ghi(conn, ng, "dong_order", dong_id, "Trả lại", moi={"soLuong": so_luong})


def xac_nhan_qr(conn, ng: NguoiGoi, dong_id: int, dong_y: bool, ly_do: str | None) -> None:
    d = _dong_cua(conn, dong_id)
    kiem_khu_phuc_vu(conn, ng, d["don_goi_mon_id"])
    with giao_dich(conn):
        if d["trang_thai"] != "Chờ xác nhận":
            raise xung_dot(f"Dòng đang {d['trang_thai']}", "QT-KQ-08")
        if dong_y:
            bay_gio = dong_ho.bay_gio(conn)
            conn.execute("UPDATE dong_order SET trang_thai = 'Chờ làm', nguoi_xac_nhan_id = ?, thoi_diem_xac_nhan = ?,"
                         " han_ra_mon = ? WHERE id = ?",
                         (ng.nhan_vien_id, bay_gio, dong_ho.cong_phut(bay_gio, d["thoi_gian_chuan_phut"]), dong_id))
            huy_hoa_don_tam(conn, [d["don_goi_mon_id"]], "Gọi thêm món")
            ve_dang_phuc_vu(conn, d["don_goi_mon_id"])
        else:
            huy_ngay(conn, ng, d, d["so_luong_tinh"], "Phục vụ từ chối dòng QR", ly_do or "Phục vụ từ chối")
        nhat_ky.ghi(conn, ng, "dong_order", dong_id, "Xác nhận QR" if dong_y else "Từ chối QR", ly_do=ly_do)


def khach_huy_qr(conn, dong_id: int, order_id: int) -> None:
    d = _dong_cua(conn, dong_id)
    if d["don_goi_mon_id"] != order_id:
        raise khong_du_quyen("Dòng không thuộc bàn này")
    with giao_dich(conn):
        if d["trang_thai"] != "Chờ xác nhận":
            raise xung_dot("Món đã được nhận, nhờ phục vụ nếu cần hủy", "QT-KQ-08")
        huy_ngay(conn, None, d, d["so_luong_tinh"], "Khách hủy dòng QR", "Khách tự hủy trên app")


def da_phuc_vu(conn, ng: NguoiGoi, dong_id: int) -> None:
    d = _dong_cua(conn, dong_id)
    kiem_khu_phuc_vu(conn, ng, d["don_goi_mon_id"])
    with giao_dich(conn):
        if d["trang_thai"] != "Đã xong":
            raise xung_dot(f"Dòng đang {d['trang_thai']}", "QT-BG-09")
        conn.execute("UPDATE dong_order SET trang_thai = 'Đã phục vụ', thoi_diem_phuc_vu = ?, nguoi_phuc_vu_id = ? WHERE id = ?",
                     (dong_ho.bay_gio(conn), ng.nhan_vien_id, dong_id))


# --------------------------------------------------------------------------- F1.2.4 bếp và bar
def tram_cua(ng: NguoiGoi, tram: str | None) -> str:
    if ng.loai_may == "Bếp":
        return "Bếp"
    if ng.loai_may == "Quầy bar":
        return "Bar"
    if tram not in TRAM:
        raise khong_hop_le("Chọn trạm: Bếp hoặc Bar")
    return tram


def phieu_che_bien(conn, tram: str) -> list[dict]:
    """Không hiện giá bán (F1.2.4). Dòng Chờ làm, Đang làm theo giờ gọi; dòng Đã xong trong 30 phút gần nhất."""
    bay_gio = dong_ho.bay_gio(conn)
    noi = TRAM[tram]
    dau = ",".join("?" for _ in noi)
    ds = _dong_order(conn, f"m.noi_che_bien IN ({dau}) AND (d.trang_thai IN ('Chờ làm', 'Đang làm') OR (d.trang_thai = 'Đã xong'"
                           " AND d.thoi_diem_xong >= ?)) ORDER BY coalesce(d.thoi_diem_xac_nhan, d.thoi_diem_goi), d.id",
                     (*noi, dong_ho.cong_phut(bay_gio, -30)))
    kq = []
    for d in ds:
        b = mot(conn, "SELECT b.ma FROM don_goi_mon o JOIN ban b ON b.id = o.ban_id WHERE o.id = ?", (d["don_goi_mon_id"],))
        kq.append({"id": d["id"], "ban": b["ma"], "mon": d["ten"], "noiCheBien": d["noi_che_bien"], "soLuong": d["so_luong_tinh"],
                   "ghiChu": d["ghi_chu"], "trangThai": d["trang_thai"], "thoiDiemGoi": d["thoi_diem_xac_nhan"] or d["thoi_diem_goi"],
                   "hanRaMon": d["han_ra_mon"], "thoiDiemXong": d["thoi_diem_xong"], "mau": _mau(conn, d, bay_gio),
                   "huyChoDuyet": gia_tri(conn, "SELECT so_luong FROM huy_mon WHERE dong_order_id = ? AND trang_thai = 'Chờ duyệt'",
                                          (d["id"],))})
    return kq


def vua_huy(conn, tram: str) -> list[dict]:
    """Món của trạm bị hủy trong ít phút gần nhất, để người nấu biết phiếu nào vừa rút khỏi màn hình (QT-BG-04)."""
    noi = TRAM[tram]
    return [{"id": h["id"], "ban": h["ban"], "mon": h["ten"], "soLuong": h["so_luong"], "lyDo": h["ly_do"], "thoiDiem": h["luc"]}
            for h in nhieu(
        conn, "SELECT h.id, h.so_luong, h.ly_do, coalesce(h.thoi_diem_duyet, h.thoi_diem_de_nghi) AS luc, m.ten, b.ma AS ban FROM huy_mon h"
              " JOIN dong_order d ON d.id = h.dong_order_id JOIN mon m ON m.id = d.mon_id"
              " JOIN don_goi_mon o ON o.id = d.don_goi_mon_id JOIN ban b ON b.id = o.ban_id"
              " WHERE (h.giai_doan = 'Trước chế biến' OR (h.trang_thai = 'Đã duyệt' AND d.thoi_diem_xong IS NULL))"
              f" AND m.noi_che_bien IN ({','.join('?' for _ in noi)}) AND luc >= ? ORDER BY luc DESC, h.id DESC",
        (*noi, dong_ho.cong_phut(dong_ho.bay_gio(conn), -PHUT_HIEN_VUA_HUY)))]


def mon_cua_tram(conn, tram: str) -> list[dict]:
    """Món của trạm cho khối Báo hết món (F1.2.4); không kèm giá. Món tạm ngưng xếp trước."""
    noi = TRAM[tram]
    return [{"id": m["id"], "ten": m["ten"], "noiCheBien": m["noi_che_bien"], "trangThai": m["trang_thai"],
             "lyDoTamNgung": m["ly_do_tam_ngung"]} for m in nhieu(
        conn, "SELECT id, ten, noi_che_bien, trang_thai, ly_do_tam_ngung FROM mon WHERE trang_thai IN ('Đang bán', 'Tạm ngưng')"
              f" AND noi_che_bien IN ({','.join('?' for _ in noi)}) ORDER BY trang_thai DESC, ma", noi)]


def doi_trang_thai_che_bien(conn, ng: NguoiGoi, dong_id: int, moi: str) -> None:
    d = _dong_cua(conn, dong_id)
    if ng.loai_may in ("Bếp", "Quầy bar") and d["noi_che_bien"] not in TRAM["Bếp" if ng.loai_may == "Bếp" else "Bar"]:
        raise khong_du_quyen("Món không thuộc trạm của máy này")
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        if moi == "Đang làm":
            if d["trang_thai"] != "Chờ làm":
                raise xung_dot(f"Dòng đang {d['trang_thai']}", "QT-BG-09")
            conn.execute("UPDATE dong_order SET trang_thai = 'Đang làm', thoi_diem_bat_dau = ? WHERE id = ?", (bay_gio, dong_id))
        else:
            # Đồ uống ở quầy bar lấy ra ngay nên được báo xong một chạm; món bếp phải qua Đang làm, vì từ đó hủy món
            # cần quản lý ca duyệt và tính hao hụt (QT-BG-04)
            if d["trang_thai"] != "Đang làm" and not (d["trang_thai"] == "Chờ làm" and d["noi_che_bien"] == "Bar"):
                raise xung_dot(f"Dòng đang {d['trang_thai']}" + ("; bấm Bắt đầu làm trước" if d["trang_thai"] == "Chờ làm" else ""),
                               "QT-BG-09")
            conn.execute("UPDATE dong_order SET trang_thai = 'Đã xong', thoi_diem_bat_dau = coalesce(thoi_diem_bat_dau, ?),"
                         " thoi_diem_xong = ? WHERE id = ?", (bay_gio, bay_gio, dong_id))
            khu = {b["khu_vuc_id"] for b in ban_cua_order(conn, d["don_goi_mon_id"])}
            ban = gia_tri(conn, "SELECT b.ma FROM don_goi_mon o JOIN ban b ON b.id = o.ban_id WHERE o.id = ?",
                          (d["don_goi_mon_id"],))
            thong_bao.gui(conn, phuc_vu_khu(conn, khu), "Món đã xong", f"Bàn {ban}: {d['ten']} × {d['so_luong_tinh']} đã xong",
                          "dong_order", dong_id)
        nhat_ky.ghi(conn, ng, "dong_order", dong_id, "Đổi trạng thái", {"trang_thai": d["trang_thai"]}, {"trang_thai": moi})


# --------------------------------------------------------------------------- F1.2.1 bàn của tôi, F1.2.5 theo dõi ra món
def ban_cua_toi(conn, ng: NguoiGoi) -> dict:
    khu = gia_tri(conn, "SELECT khu_vuc_id FROM phan_ca WHERE id = ?", (ng.phan_ca_id,)) if ng.phan_ca_id else None
    if khu is None and not co_mot_quyen(conn, ng, "QUAN_LY_CA"):
        raise khong_du_quyen("Bạn chưa được phân khu vực trong ca")
    from app.ban.dich_vu_ban import ban as ds_ban
    ban = ds_ban(conn, str(khu)) if khu else ds_ban(conn)
    for b in ban:
        if b["order"]:
            oid = b["order"]["id"]
            b["order"]["choXacNhanQr"] = gia_tri(conn, "SELECT count(*) FROM dong_order WHERE don_goi_mon_id = ?"
                                                       " AND trang_thai = 'Chờ xác nhận'", (oid,))
            b["order"]["choBung"] = gia_tri(conn, "SELECT count(*) FROM dong_order WHERE don_goi_mon_id = ?"
                                                  " AND trang_thai = 'Đã xong'", (oid,))
            b["order"]["khachGoiThanhToan"] = bool(gia_tri(
                conn, "SELECT 1 FROM thong_bao WHERE loai = 'Khách gọi thanh toán' AND bang_lien_quan = 'don_goi_mon'"
                      " AND ban_ghi_lien_quan_id = ? AND da_huy = 0", (oid,)))
    tb = nhieu(conn, "SELECT * FROM thong_bao WHERE nhan_vien_id = ? AND da_doc = 0 AND da_huy = 0 ORDER BY id DESC LIMIT 50",
               (ng.nhan_vien_id,)) if ng.nhan_vien_id else []
    return {"khuVucId": khu, "ban": ban, "thongBao": [{"id": t["id"], "loai": t["loai"], "noiDung": t["noi_dung"],
                                                       "thoiDiem": t["thoi_diem"], "bangLienQuan": t["bang_lien_quan"],
                                                       "banGhiLienQuanId": t["ban_ghi_lien_quan_id"]} for t in tb]}


def theo_doi_ra_mon(conn) -> dict:
    bay_gio = dong_ho.bay_gio(conn)
    ds = _dong_order(conn, "d.trang_thai IN ('Chờ làm', 'Đang làm') AND d.don_goi_mon_id IN"
                           " (SELECT id FROM don_goi_mon WHERE trang_thai = 'Đang mở') ORDER BY d.han_ra_mon", ())
    tre = []
    for d in ds:
        mau = _mau(conn, d, bay_gio)
        if mau:
            b = gia_tri(conn, "SELECT b.ma FROM don_goi_mon o JOIN ban b ON b.id = o.ban_id WHERE o.id = ?", (d["don_goi_mon_id"],))
            tre.append({"id": d["id"], "ban": b, "mon": d["ten"], "soLuong": d["so_luong_tinh"], "trangThai": d["trang_thai"],
                        "hanRaMon": d["han_ra_mon"], "mau": mau, "noiCheBien": d["noi_che_bien"],
                        "treHanPhut": max(0, dong_ho.so_phut(d["han_ra_mon"], bay_gio)) if mau == "Đỏ" else 0})
    phut_qr = tham_so(conn, "PHUT_CHO_XAC_NHAN_QR", 5)
    qr = [{"id": d["id"], "mon": d["ten"], "soLuong": d["so_luong_tinh"], "thoiDiemGoi": d["thoi_diem_goi"],
           "ban": gia_tri(conn, "SELECT b.ma FROM don_goi_mon o JOIN ban b ON b.id = o.ban_id WHERE o.id = ?",
                          (d["don_goi_mon_id"],)), "choPhut": dong_ho.so_phut(d["thoi_diem_goi"], bay_gio)}
          for d in _dong_order(conn, "d.trang_thai = 'Chờ xác nhận' AND d.thoi_diem_goi < ?",     # quá, không tính đúng mốc
                               (dong_ho.cong_phut(bay_gio, -phut_qr),))]
    ngay = dong_ho.ngay_kd_cua(bay_gio)
    chan = [{"monId": m["id"], "ten": m["ten"], "lyDo": m["ly_do_tam_ngung"], "soLanBiChan": m["so_lan"],
             "lanGanNhat": m["gan_nhat"]} for m in nhieu(
        conn, "SELECT m.id, m.ten, m.ly_do_tam_ngung, count(c.id) AS so_lan, max(c.thoi_diem) AS gan_nhat FROM mon m"
              " LEFT JOIN nhat_ky_goi_bi_chan c ON c.mon_id = m.id AND c.ngay_kd = ? WHERE m.trang_thai = 'Tạm ngưng'"
              " AND m.ly_do_tam_ngung IN ('Hết tồn', 'Lô hết hạn') GROUP BY m.id ORDER BY m.ten", (ngay,))]
    return {"dongTre": tre, "demTheoMau": {"Đỏ": sum(t["mau"] == "Đỏ" for t in tre), "Vàng": sum(t["mau"] == "Vàng" for t in tre)},
            "qrChoLau": qr, "monBiChan": chan}


def so_tien_tam_tinh(conn, order_id: int) -> int:
    return gia_tri(conn, "SELECT coalesce(sum(so_luong_tinh * gia_luc_goi), 0) FROM v_dong_order WHERE don_goi_mon_id = ?",
                   (order_id,))


def lam_tron_luong(x: float) -> float:
    return lam_tron(x)


def _bao_ban_dang_cho(conn, m: dict) -> list[dict]:
    """QT-TD-03: báo hết món thì phục vụ từng khu phải biết bàn nào của mình đã gọi mà bếp chưa làm, để hỏi khách đổi món."""
    cho = [{"dongOrderId": d["id"], "orderId": d["don_goi_mon_id"], "ban": _ma_ban(conn, d["don_goi_mon_id"]),
            "soLuong": d["so_luong_tinh"], "trangThai": d["trang_thai"]}
           for d in _dong_order(conn, "d.mon_id = ? AND d.trang_thai IN ('Chờ xác nhận', 'Chờ làm') AND d.don_goi_mon_id IN"
                                      " (SELECT id FROM don_goi_mon WHERE trang_thai = 'Đang mở') ORDER BY d.thoi_diem_goi, d.id", (m["id"],))]
    nguoi_nhan: dict[int, list[dict]] = {}
    for x in cho:
        for nv in {*phuc_vu_khu(conn, {b["khu_vuc_id"] for b in ban_cua_order(conn, x["orderId"])}), *quan_ly_ca_trong_ca(conn)}:
            nguoi_nhan.setdefault(nv, []).append(x)
    for nv, ds in nguoi_nhan.items():
        thong_bao.gui(conn, [nv], "Hết món, bàn đang chờ", f"Hết {m['ten']}, bàn đang chờ: "
                      + ", ".join(f"{x['ban']} × {x['soLuong']}" for x in ds) + "; hỏi khách đổi món hoặc hủy", "mon", m["id"])
    return cho


def bao_het_mon(conn, ng: NguoiGoi, mon_id: int, bao_het: bool, ly_do: str | None) -> dict:
    """F1.2.4: bếp, bar báo hết món của trạm mình, và mở bán lại món mình đã báo hết (QT-TD-03)."""
    m = mot(conn, "SELECT * FROM mon WHERE id = ?", (mon_id,))
    if m is None:
        raise khong_tim_thay("món")
    if ng.loai_may in ("Bếp", "Quầy bar") and m["noi_che_bien"] not in TRAM["Bếp" if ng.loai_may == "Bếp" else "Bar"]:
        raise khong_du_quyen("Món không thuộc trạm của máy này")
    cho = []
    with giao_dich(conn):
        if bao_het:
            if m["trang_thai"] != "Đang bán":
                raise xung_dot(f"Món đang {m['trang_thai']}", "QT-TD-03")
            ton_kho.doi_trang_thai_mon(conn, mon_id, "Tạm ngưng", "Bếp báo hết", "Bếp báo hết", ly_do, ng)
            thong_bao.gui(conn, thong_bao.nguoi_theo_vi_tri(conn, "PHUC_VU", "QUAN_LY_CA", chi_trong_ca=True), "Món tạm ngưng",
                          f"Bếp báo hết {m['ten']}" + (f": {ly_do}" if ly_do else ""), "mon", mon_id)
            cho = _bao_ban_dang_cho(conn, m)
        else:
            if m["trang_thai"] != "Tạm ngưng" or m["ly_do_tam_ngung"] != "Bếp báo hết":
                raise vi_pham("QT-TD-03", "Bếp chỉ mở bán lại món do bếp báo hết")
            if ton_kho.so_phan_con_ban(conn, mon_id) == 0:
                raise vi_pham("QT-KH-06", "Món chưa có số phần còn bán")
            ton_kho.doi_trang_thai_mon(conn, mon_id, "Đang bán", None, "Mở bán lại", None, ng)
    return {"id": mon_id, "ten": m["ten"], "trangThai": "Tạm ngưng" if bao_het else "Đang bán", "banDangCho": cho}
