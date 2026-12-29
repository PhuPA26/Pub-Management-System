"""Lập hóa đơn tạm và tính tiền (thiết kế CSDL 7.6; QT-HD-01, 02, 03, 09, 10; QT-KQ-02, 06).

Một hóa đơn tối đa một ưu đãi: chương trình giảm giá hoặc voucher, lấy mức lợi hơn cho khách. Giảm ngoài chương trình
đã duyệt cộng thêm (không đi cùng voucher). Phụ thu tính trên số tiền sau giảm. Phí decor và trừ cọc vào hóa đơn tách
đầu tiên. Số tiền làm tròn theo DON_VI_LAM_TRON; phần lẻ khi phân bổ dồn vào dòng, hóa đơn cuối.
"""
from __future__ import annotations

from datetime import date

from app.ban.chung import tham_so
from app.chung import dong_ho
from app.chung.ket_noi import gia_tri, mot, nhieu, them
from app.chung.kieu import che_sdt
from app.chung.loi import khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi
from app.hoa_don.hoa_don_tam import BAN_HOA_DON, huy_hoa_don_tam


def lam_tron(conn, x: float) -> int:
    dv = int(tham_so(conn, "DON_VI_LAM_TRON", 1000)) or 1
    return int((x + dv / 2) // dv * dv) if x > 0 else 0


def _phan_bo(tong: int, trong_so: list[float], dv: int = 1) -> list[int]:
    """Chia `tong` theo trọng số, làm tròn xuống theo `dv`, phần lẻ dồn vào phần tử cuối có trọng số."""
    s = sum(trong_so)
    if tong <= 0 or s <= 0:
        return [0] * len(trong_so)
    kq = [int(tong * w / s // dv * dv) for w in trong_so]
    cuoi = max(i for i, w in enumerate(trong_so) if w > 0)
    kq[cuoi] += tong - sum(kq)
    return kq


def _chia_giam(conn, tong: int, trong_so: list[int]) -> list[int]:
    """QT-HD-10: chia số tiền giảm của cả order theo giá trị món, làm tròn từng phần, phần lẻ dồn vào phần cuối."""
    s, con = sum(trong_so), tong
    kq = [0] * len(trong_so)
    co = [i for i, w in enumerate(trong_so) if w > 0]
    for i in co[:-1]:
        kq[i] = min(lam_tron(conn, tong * trong_so[i] / s), con)
        con -= kq[i]
    if co:
        kq[co[-1]] = con
    return kq


def con_phai_tinh(conn, order_id: int) -> dict[int, dict]:
    """Dòng order còn phần chưa nằm trên hóa đơn đã thanh toán: {dong_order_id: dòng kèm so_con}."""
    kq = {}
    for d in nhieu(conn, "SELECT d.*, m.ten, m.nhom_mon_id, n.loai AS loai_nhom FROM v_dong_order d JOIN mon m ON m.id = d.mon_id"
                         " JOIN nhom_mon n ON n.id = m.nhom_mon_id WHERE d.don_goi_mon_id = ? AND d.so_luong_tinh > 0"
                         " ORDER BY d.id", (order_id,)):
        da = gia_tri(conn, "SELECT coalesce(sum(dh.so_luong), 0) FROM dong_hoa_don dh JOIN hoa_don h ON h.id = dh.hoa_don_id"
                           " AND h.trang_thai = 'Đã thanh toán' WHERE dh.dong_order_id = ?", (d["id"],))
        if d["so_luong_tinh"] - da > 0:
            kq[d["id"]] = {**d, "so_con": d["so_luong_tinh"] - da}
    return kq


# --------------------------------------------------------------------------- ưu đãi
def _thu(ngay: str) -> str:
    return str(date.fromisoformat(ngay).isoweekday() + 1)      # thứ Hai = 2 … Chủ nhật = 8


def chuong_trinh_hop_le(conn, bay_gio: str, tam_tinh_order: int) -> list[dict]:
    gio, ngay = bay_gio[11:16], dong_ho.ngay_kd_cua(bay_gio)
    kq = []
    for c in nhieu(conn, "SELECT * FROM chuong_trinh_giam_gia WHERE dang_dung = 1 AND hieu_luc_tu <= ?"
                         " AND (hieu_luc_den IS NULL OR hieu_luc_den > ?) AND hoa_don_toi_thieu <= ?",
                   (bay_gio, bay_gio, tam_tinh_order)):
        if c["gio_tu"] and not (c["gio_tu"] <= gio < c["gio_den"] if c["gio_tu"] < c["gio_den"]
                                else gio >= c["gio_tu"] or gio < c["gio_den"]):       # khung qua nửa đêm
            continue
        if c["thu_ap_dung"] and _thu(ngay) not in c["thu_ap_dung"]:
            continue
        c["nhom"] = {r["nhom_mon_id"] for r in nhieu(conn, "SELECT nhom_mon_id FROM ctgg_nhom_mon WHERE chuong_trinh_giam_gia_id = ?",
                                                      (c["id"],))}
        c["mon"] = {r["mon_id"] for r in nhieu(conn, "SELECT mon_id FROM ctgg_mon WHERE chuong_trinh_giam_gia_id = ?", (c["id"],))}
        kq.append(c)
    return kq


def _trong_pham_vi_ct(c: dict, d: dict) -> bool:
    return c["pham_vi"] == "Toàn hóa đơn" or (c["pham_vi"] == "Theo nhóm món" and d["nhom_mon_id"] in c["nhom"]) \
        or (c["pham_vi"] == "Theo món" and d["mon_id"] in c["mon"])


def _trong_pham_vi_voucher(v: dict, d: dict) -> bool:
    return v["pham_vi"] in ("Tất cả", d["loai_nhom"]) or (v["nhom_mon_id"] is not None and v["nhom_mon_id"] == d["nhom_mon_id"])


def _muc_giam(conn, loai: str, muc: float, toi_da: int | None, nen: int) -> int:
    if nen <= 0:
        return 0
    g = nen * muc / 100 if loai == "%" else muc
    if toi_da:
        g = min(g, toi_da)
    return min(lam_tron(conn, g), nen)


def voucher_dung_duoc(conn, tai_khoan_khach_id: int | None, ngay_kd: str) -> list[dict]:
    if not tai_khoan_khach_id:
        return []
    return nhieu(conn, "SELECT v.*, n.ten AS ten_nhom FROM voucher v LEFT JOIN nhom_mon n ON n.id = v.nhom_mon_id"
                       " WHERE v.tai_khoan_khach_id = ? AND v.trang_thai = 'Còn hiệu lực' AND v.han_dung >= ?"
                       " ORDER BY v.han_dung, v.id", (tai_khoan_khach_id, ngay_kd))


def _giam_da_tra(conn, order_id: int, ct: dict) -> list[int]:
    """Giá trị món thuộc chương trình trên từng hóa đơn tách đã thanh toán của order, theo thứ tự tách."""
    return [sum(d["sl"] * d["gia_luc_goi"] for d in nhieu(
        conn, "SELECT dh.so_luong AS sl, d.gia_luc_goi, d.mon_id, m.nhom_mon_id FROM dong_hoa_don dh JOIN dong_order d"
              " ON d.id = dh.dong_order_id JOIN mon m ON m.id = d.mon_id WHERE dh.hoa_don_id = ?", (h["id"],))
        if _trong_pham_vi_ct(ct, d)) for h in nhieu(
            conn, "SELECT id FROM hoa_don WHERE don_goi_mon_id = ? AND trang_thai = 'Đã thanh toán' ORDER BY thu_tu_tach", (order_id,))]


def _giam_ngoai_ct(conn, order_id: int, tam_tinh: int) -> int:
    """Giảm ngoài chương trình đã duyệt: mức % tính lại theo tạm tính hiện tại, mức số tiền giữ nguyên (QT-HD-02)."""
    return sum(lam_tron(conn, tam_tinh * g["muc_giam"] / 100) if g["loai_giam"] == "%" else g["so_tien_giam"]
               for g in nhieu(conn, "SELECT * FROM de_nghi_giam_gia WHERE don_goi_mon_id = ? AND trang_thai = 'Đã duyệt'",
                              (order_id,)))


def ly_do_khong_ap_voucher(conn, h_id: int, voucher_id: int) -> str | None:
    """Vì sao voucher khách chọn không nằm trên hóa đơn vừa lập; None nếu đã áp."""
    h = mot(conn, "SELECT h.*, c.ma AS ma_ct FROM v_hoa_don h LEFT JOIN chuong_trinh_giam_gia c ON c.id = h.chuong_trinh_giam_gia_id"
                  " WHERE h.id = ?", (h_id,))
    if h["voucher_id"]:
        return None
    v = mot(conn, "SELECT v.*, n.ten AS ten_nhom FROM voucher v LEFT JOIN nhom_mon n ON n.id = v.nhom_mon_id WHERE v.id = ?",
            (voucher_id,))
    tien = lambda x: f"{x:,}đ".replace(",", ".")
    if h["tam_tinh"] < v["hoa_don_toi_thieu"]:
        return f"Không áp voucher: hóa đơn {tien(h['tam_tinh'])} chưa đạt mức tối thiểu {tien(v['hoa_don_toi_thieu'])} của voucher"
    if h["ma_ct"]:
        return f"Giữ chương trình vì có lợi hơn: {h['ma_ct']} giảm {tien(h['tien_giam_uu_dai'])}. Voucher không bị trừ"
    return f"Không áp voucher: hóa đơn không có món thuộc phạm vi {(v['ten_nhom'] or v['pham_vi']).lower()} của voucher"


# --------------------------------------------------------------------------- lập hóa đơn
def _so_hoa_don(conn, ngay: str) -> str:
    goc = f"HD-{ngay.replace('-', '')}-"
    so = [int(r["s"][len(goc):]) for r in nhieu(conn, "SELECT so_hoa_don AS s FROM hoa_don WHERE so_hoa_don LIKE ?", (goc + "%",))
          if r["s"][len(goc):].isdigit()]
    return f"{goc}{(max(so) if so else 0) + 1:04d}"


def tim_khach(conn, ma_thanh_vien: str | None, sdt: str | None) -> tuple[int, str] | None:
    """Trả (id khách, cách gắn). QT-KQ-02: chỉ mã QR có chữ ký của máy chủ mới là "QR" (dùng được voucher); gõ tay mã thành
    viên thì như gắn bằng số điện thoại, chỉ tích điểm."""
    if ma_thanh_vien:
        from app.khach_hang.dich_vu import ma_qr_thanh_vien
        ma, cham, chu_ky = ma_thanh_vien.strip().upper().partition(".")
        k = mot(conn, "SELECT id, ma_thanh_vien, trang_thai FROM tai_khoan_khach WHERE ma_thanh_vien = ?", (ma,))
        if k and cham and ma_qr_thanh_vien(k) != f"{ma}.{chu_ky}":
            raise khong_hop_le("Mã QR thành viên không hợp lệ; nhờ khách mở lại mã trên trang tài khoản")
        cach = "QR" if cham else "SĐT"
    elif sdt:
        from app.khach_hang.dich_vu import chuan_sdt
        k = mot(conn, "SELECT id, trang_thai FROM tai_khoan_khach WHERE sdt = ?", (chuan_sdt(sdt),))
        cach = "SĐT"
    else:
        return None
    if k is None:
        raise khong_hop_le("Không tìm thấy tài khoản khách; tạo nhanh bằng số điện thoại")
    if k["trang_thai"] in ("Đã khóa", "Đã xóa"):
        raise vi_pham("QT-KQ-01", f"Tài khoản khách {k['trang_thai'].lower()}")
    return k["id"], cach


def lap_hoa_don(conn, ng: NguoiGoi, order_id: int, tach: list[list[dict]] | None, khach: tuple[int, str] | None,
                voucher_id: int | None) -> list[int]:
    """Gọi trong giao dịch. Hủy hóa đơn tạm cũ của order rồi lập lại (7.6 bước 2)."""
    o = mot(conn, "SELECT * FROM don_goi_mon WHERE id = ?", (order_id,))
    if o is None:
        raise khong_tim_thay("order")
    if o["trang_thai"] != "Đang mở":
        raise xung_dot("Order không còn mở", "QT-HD-01")
    if gia_tri(conn, "SELECT 1 FROM dong_order WHERE don_goi_mon_id = ? AND trang_thai = 'Chờ xác nhận'", (order_id,)):
        raise vi_pham("QT-KQ-08", "Còn món gọi qua QR chờ phục vụ xác nhận")
    huy_hoa_don_tam(conn, [order_id], "Lập lại hóa đơn")
    con = con_phai_tinh(conn, order_id)
    if not con:
        raise vi_pham("QT-HD-01", "Order không còn món cần tính tiền")
    if tach is None:
        tach = [[{"dong_order_id": k, "so_luong": v["so_con"]} for k, v in con.items()]]
    da_chia: dict[int, int] = {}
    for i, hd in enumerate(tach):
        if not hd:
            raise khong_hop_le(f"Hóa đơn tách thứ {i + 1} chưa có dòng nào")
        for x in hd:
            if x["dong_order_id"] not in con:
                raise khong_hop_le(f"Dòng order {x['dong_order_id']} không còn phải tính tiền")
            da_chia[x["dong_order_id"]] = da_chia.get(x["dong_order_id"], 0) + x["so_luong"]
    for k, sl in da_chia.items():
        if sl > con[k]["so_con"]:
            raise vi_pham("QT-HD-10", f"{con[k]['ten']}: chia {sl} vượt {con[k]['so_con']} phần còn phải tính")
    sot = [f"{v['ten']} × {v['so_con'] - da_chia.get(k, 0)}" for k, v in con.items() if da_chia.get(k, 0) < v["so_con"]]
    if sot:
        raise vi_pham("QT-HD-10", "Còn món chưa chia vào hóa đơn nào: " + ", ".join(sot))
    bay_gio = dong_ho.bay_gio(conn)
    ngay = dong_ho.ngay_kd_cua(bay_gio)
    tam_tinh_order = gia_tri(conn, "SELECT coalesce(sum(so_luong_tinh * gia_luc_goi), 0) FROM v_dong_order"
                                   " WHERE don_goi_mon_id = ?", (order_id,))
    cac_ct = chuong_trinh_hop_le(conn, bay_gio, tam_tinh_order)
    # giảm ngoài chương trình đã duyệt của order, chưa dùng ở hóa đơn đã thanh toán
    ngoai_ct = 0
    if not gia_tri(conn, "SELECT 1 FROM hoa_don WHERE don_goi_mon_id = ? AND trang_thai = 'Đã thanh toán'"
                         " AND tien_giam_ngoai_ct > 0", (order_id,)):
        ngoai_ct = _giam_ngoai_ct(conn, order_id, tam_tinh_order)
    # phí decor, trừ cọc: hóa đơn tách đầu tiên nếu chưa hóa đơn đã thanh toán nào nhận
    y = mot(conn, "SELECT * FROM yeu_cau_decor WHERE dat_ban_id = ? AND trang_thai <> 'Đã hủy'", (o["dat_ban_id"],)) \
        if o["dat_ban_id"] else None
    if y and gia_tri(conn, "SELECT 1 FROM hoa_don WHERE don_goi_mon_id = ? AND trang_thai = 'Đã thanh toán'"
                           " AND yeu_cau_decor_id IS NOT NULL", (order_id,)):
        y = None
    tru_coc = gia_tri(conn, "SELECT coalesce(sum(so_tien), 0) FROM phieu_thu_coc WHERE yeu_cau_decor_id = ?"
                            " AND trang_thai = 'Đang giữ'", (y["id"],)) if y else 0
    khu = mot(conn, "SELECT k.* FROM ban b JOIN khu_vuc k ON k.id = b.khu_vuc_id WHERE b.id = ?", (o["ban_id"],))
    pt_phong = mot(conn, "SELECT p.* FROM phu_thu p JOIN phu_thu_khu_vuc x ON x.phu_thu_id = p.id WHERE x.khu_vuc_id = ?"
                         " AND p.loai = 'Phòng riêng' AND p.dang_dung = 1 AND (p.hieu_luc_tu IS NULL OR p.hieu_luc_tu <= ?)"
                         " AND (p.hieu_luc_den IS NULL OR p.hieu_luc_den > ?)", (khu["id"], bay_gio, bay_gio)) \
        if khu["la_phong_rieng"] else None
    pt_le = mot(conn, "SELECT p.* FROM ngay_le n JOIN phu_thu p ON p.id = n.phu_thu_id WHERE n.ngay = ? AND p.dang_dung = 1",
                (ngay,))
    thu_tu = gia_tri(conn, "SELECT coalesce(max(thu_tu_tach), 0) FROM hoa_don WHERE don_goi_mon_id = ?"
                           " AND trang_thai <> 'Đã hủy'", (order_id,))
    gia_tri_hd = [sum(x["so_luong"] * con[x["dong_order_id"]]["gia_luc_goi"] for x in hd) for hd in tach]
    ngoai_ct_hd = _phan_bo(ngoai_ct, gia_tri_hd, int(tham_so(conn, "DON_VI_LAM_TRON", 1000)))
    # số tiền giảm của từng chương trình tính trên cả order rồi phân bổ cho các hóa đơn tách (QT-HD-10)
    giam_theo_ct = {}
    for c in cac_ct:
        da_tra = _giam_da_tra(conn, order_id, c)
        nen = da_tra + [sum(x["so_luong"] * con[x["dong_order_id"]]["gia_luc_goi"] for x in hd
                            if _trong_pham_vi_ct(c, con[x["dong_order_id"]])) for hd in tach]
        giam_theo_ct[c["id"]] = _chia_giam(conn, _muc_giam(conn, c["loai_giam"], c["muc_giam"], c["giam_toi_da"], sum(nen)),
                                           nen)[len(da_tra):]
    ids = []
    for i, hd in enumerate(tach):
        h_id = them(conn, "hoa_don", {
            "so_hoa_don": _so_hoa_don(conn, ngay), "don_goi_mon_id": order_id, "thu_tu_tach": thu_tu + i + 1, "ngay_kd": ngay,
            "so_khach": o["so_khach"] if len(tach) == 1 else max(1, o["so_khach"] // len(tach)),
            "tai_khoan_khach_id": khach[0] if khach and i == 0 else None,
            "cach_gan_tai_khoan": khach[1] if khach and i == 0 else None,
            "nguoi_lap_id": ng.nhan_vien_id, "thoi_diem_lap": bay_gio})
        dong = []
        for x in hd:
            d = con[x["dong_order_id"]]
            dh = them(conn, "dong_hoa_don", {"hoa_don_id": h_id, "dong_order_id": d["id"], "so_luong": x["so_luong"]})
            dong.append({**d, "dh_id": dh, "sl": x["so_luong"], "tien": x["so_luong"] * d["gia_luc_goi"]})
        tam_tinh = sum(d["tien"] for d in dong)
        # chương trình lợi nhất
        ct_tot, giam_ct, dong_ct = None, 0, []
        for c in cac_ct:
            trong = [d for d in dong if _trong_pham_vi_ct(c, d)]
            g = min(giam_theo_ct[c["id"]][i], sum(d["tien"] for d in trong))
            if g > giam_ct:
                ct_tot, giam_ct, dong_ct = c, g, trong
        # voucher khách chọn (chỉ hóa đơn tách đầu tiên, khách gắn bằng QR, không có giảm ngoài chương trình)
        v_tot, giam_v, dong_v = None, 0, []
        if voucher_id and i == 0:
            v = mot(conn, "SELECT * FROM voucher WHERE id = ?", (voucher_id,))
            if v is None or not khach or v["tai_khoan_khach_id"] != khach[0]:
                raise vi_pham("QT-KQ-02", "Voucher không thuộc tài khoản khách đã gắn")
            if khach[1] != "QR":
                raise vi_pham("QT-KQ-02", "Voucher chỉ dùng khi gắn tài khoản bằng quét QR thành viên")
            if v["trang_thai"] != "Còn hiệu lực" or v["han_dung"] < ngay:
                raise vi_pham("QT-KQ-05", f"Voucher {v['trang_thai'].lower() if v['trang_thai'] != 'Còn hiệu lực' else 'hết hạn'}")
            if ngoai_ct_hd[i] > 0:
                raise vi_pham("QT-KQ-06", "Hóa đơn có giảm ngoài chương trình đã duyệt, không dùng voucher")
            if tam_tinh >= v["hoa_don_toi_thieu"]:
                trong = [d for d in dong if _trong_pham_vi_voucher(v, d)]
                giam_v = _muc_giam(conn, v["loai_giam"], v["muc_giam"], v["giam_toi_da"], sum(d["tien"] for d in trong))
                v_tot, dong_v = v, trong
        if v_tot and giam_v > giam_ct:
            giam, dong_giam, ct_id = giam_v, dong_v, None
        else:
            giam, dong_giam, ct_id = giam_ct, dong_ct, ct_tot["id"] if ct_tot else None
            v_tot = None
        ngoai = min(ngoai_ct_hd[i], tam_tinh - giam)
        sau_giam = tam_tinh - giam - ngoai
        pt_p = lam_tron(conn, sau_giam * pt_phong["gia_tri"] / 100 if pt_phong["cach_tinh"] == "%" else pt_phong["gia_tri"]) \
            if pt_phong else 0
        pt_l = lam_tron(conn, sau_giam * pt_le["gia_tri"] / 100 if pt_le["cach_tinh"] == "%" else pt_le["gia_tri"]) \
            if pt_le else 0
        decor = y if (y and i == 0) else None
        # QT-HD-09: hạ gói sau khi cọc thì cọc có thể nhiều hơn cả hóa đơn; phần dư trả lại khách lúc thanh toán
        tru = min(tru_coc, sau_giam + pt_p + pt_l + decor["phi_decor"]) if decor else 0
        # phân bổ xuống dòng (báo cáo món bán chạy, hoàn tiền theo dòng)
        pb_giam = _phan_bo(giam, [d["tien"] if d in dong_giam else 0 for d in dong])
        pb_ngoai = _phan_bo(ngoai, [d["tien"] for d in dong])
        pb_pt = _phan_bo(pt_p + pt_l, [d["tien"] for d in dong])
        for d, g1, g2, p in zip(dong, pb_giam, pb_ngoai, pb_pt):
            conn.execute("UPDATE dong_hoa_don SET thuoc_dien_giam = ?, giam_gia_phan_bo = ?, phu_thu_phan_bo = ? WHERE id = ?",
                         (int(d in dong_giam), min(g1 + g2, d["tien"]), p, d["dh_id"]))
        conn.execute("UPDATE hoa_don SET chuong_trinh_giam_gia_id = ?, tien_giam_uu_dai = ?, tien_giam_ngoai_ct = ?,"
                     " phu_thu_phong_rieng = ?, phu_thu_ngay_le = ?, yeu_cau_decor_id = ?, phi_decor = ?, tru_coc = ?, coc_du_tra_khach = ?,"
                     " phien_ban = phien_ban + 1 WHERE id = ?",
                     (ct_id, giam, ngoai, pt_p, pt_l, decor["id"] if decor else None, decor["phi_decor"] if decor else 0,
                      tru, tru_coc - tru if decor else 0, h_id))
        if v_tot:
            conn.execute("UPDATE voucher SET trang_thai = 'Đang dùng', hoa_don_id = ? WHERE id = ?", (h_id, v_tot["id"]))
        ids.append(h_id)
    conn.execute("UPDATE don_goi_mon SET phien_ban = phien_ban + 1 WHERE id = ?", (order_id,))
    return ids


def gan_khach(conn, h_id: int, khach: tuple[int, str] | None) -> None:
    """QT-KQ-02: gắn (hoặc bỏ) tài khoản khách của một hóa đơn tạm, kể cả hóa đơn tách thứ hai trở đi. Gọi trong giao dịch."""
    h = mot(conn, "SELECT * FROM v_hoa_don WHERE id = ?", (h_id,))
    if h["trang_thai"] != "Tạm":
        raise xung_dot(f"Hóa đơn đang {h['trang_thai']}", "QT-HD-05")
    if h["voucher_id"] and (khach is None or khach[0] != h["tai_khoan_khach_id"]):
        raise vi_pham("QT-KQ-02", "Hóa đơn đang dùng voucher của khách đã gắn; bỏ voucher trước khi đổi khách")
    conn.execute("UPDATE hoa_don SET tai_khoan_khach_id = ?, cach_gan_tai_khoan = ?, phien_ban = phien_ban + 1 WHERE id = ?",
                 (*(khach or (None, None)), h_id))


def chi_tiet(conn, h_id: int) -> dict:
    h = mot(conn, "SELECT h.*, b.ma AS ban, o.so_order, c.ma AS ma_ct, c.ten AS ten_ct, v.ma_voucher, k.ma_thanh_vien,"
                  " k.ho_ten AS ten_khach, k.sdt AS sdt_khach, k.diem_hien_co, hv.ten AS hang, nv.ho_ten AS ten_lap FROM v_hoa_don h"
                  " JOIN don_goi_mon o ON o.id = h.don_goi_mon_id JOIN ban b ON b.id = " + BAN_HOA_DON +
                  " LEFT JOIN chuong_trinh_giam_gia c ON c.id = h.chuong_trinh_giam_gia_id"
                  " LEFT JOIN voucher v ON v.id = h.voucher_id LEFT JOIN tai_khoan_khach k ON k.id = h.tai_khoan_khach_id"
                  " LEFT JOIN hang_thanh_vien hv ON hv.id = k.hang_thanh_vien_id LEFT JOIN nhan_vien nv ON nv.id = h.nguoi_lap_id"
                  " WHERE h.id = ?", (h_id,))
    if h is None:
        raise khong_tim_thay("hóa đơn")
    dong = nhieu(conn, "SELECT dh.*, d.gia_luc_goi, d.trang_thai = 'Đã phục vụ' OR d.thoi_diem_phuc_vu IS NOT NULL AS da_phuc_vu, m.ten FROM dong_hoa_don dh JOIN dong_order d ON d.id = dh.dong_order_id"
                       " JOIN mon m ON m.id = d.mon_id WHERE dh.hoa_don_id = ? ORDER BY dh.id", (h_id,))
    khoan = nhieu(conn, "SELECT k.*, p.ma, p.ten FROM v_khoan_thanh_toan k JOIN phuong_thuc_tt p ON p.id = k.phuong_thuc_tt_id"
                        " WHERE k.hoa_don_id = ? ORDER BY k.id", (h_id,))
    phuc_vu = [r["ho_ten"] for r in nhieu(
        conn, "SELECT DISTINCT nv.ho_ten FROM dong_hoa_don dh JOIN dong_order d ON d.id = dh.dong_order_id"
              " JOIN nhan_vien nv ON nv.id = coalesce(d.nguoi_phuc_vu_id, d.nguoi_xac_nhan_id, d.nguoi_goi_id)"
              " WHERE dh.hoa_don_id = ? ORDER BY nv.ho_ten", (h_id,))]
    return {
        "phucVu": phuc_vu,
        "id": h["id"], "soHoaDon": h["so_hoa_don"], "orderId": h["don_goi_mon_id"], "soOrder": h["so_order"], "ban": h["ban"],
        "thuTuTach": h["thu_tu_tach"], "ngayKd": h["ngay_kd"], "soKhach": h["so_khach"], "trangThai": h["trang_thai"],
        "soLanIn": h["so_lan_in"], "phienBan": h["phien_ban"],
        "dong": [{"id": d["id"], "dongOrderId": d["dong_order_id"], "ten": d["ten"], "soLuong": d["so_luong"],
                  "donGia": d["gia_luc_goi"], "thanhTien": d["so_luong"] * d["gia_luc_goi"],
                  "thuocDienGiam": bool(d["thuoc_dien_giam"]), "giamGiaPhanBo": d["giam_gia_phan_bo"],
                  "phuThuPhanBo": d["phu_thu_phan_bo"], "daPhucVu": bool(d["da_phuc_vu"])} for d in dong],
        "tamTinh": h["tam_tinh"], "loaiUuDai": h["loai_uu_dai"],
        "chuongTrinh": {"id": h["chuong_trinh_giam_gia_id"], "ma": h["ma_ct"], "ten": h["ten_ct"]} if h["ma_ct"] else None,
        "voucher": {"id": h["voucher_id"], "ma": h["ma_voucher"]} if h["voucher_id"] else None,
        "tienGiamUuDai": h["tien_giam_uu_dai"], "tienGiamNgoaiCt": h["tien_giam_ngoai_ct"],
        "phuThuPhongRieng": h["phu_thu_phong_rieng"], "phuThuNgayLe": h["phu_thu_ngay_le"], "phiDecor": h["phi_decor"],
        "truCoc": h["tru_coc"], "cocDuTraKhach": h["coc_du_tra_khach"], "tongCong": h["tong_cong"], "tongPhaiTra": h["tong_phai_tra"],
        "khach": {"id": h["tai_khoan_khach_id"], "maThanhVien": h["ma_thanh_vien"], "hoTen": h["ten_khach"], "sdt": che_sdt(h["sdt_khach"]), "hang": h["hang"],
                  "diemHienCo": h["diem_hien_co"], "cachGan": h["cach_gan_tai_khoan"]} if h["tai_khoan_khach_id"] else None,
        "diemCong": h["diem_cong"], "nguoiLap": {"id": h["nguoi_lap_id"], "hoTen": h["ten_lap"]},
        "thoiDiemLap": h["thoi_diem_lap"], "thoiDiemThanhToan": h["thoi_diem_thanh_toan"], "phanCaId": h["phan_ca_id"],
        "khoan": [{"id": k["id"], "phuongThuc": {"id": k["phuong_thuc_tt_id"], "ma": k["ma"], "ten": k["ten"]},
                   "soTien": k["so_tien"], "tienKhachDua": k["tien_khach_dua"], "tienThua": k["tien_thua"],
                   "maGiaoDich": k["ma_giao_dich"], "thoiDiem": h["thoi_diem_thanh_toan"]} for k in khoan],
        "lyDoHuy": h["ly_do_huy"], "donViLamTron": int(tham_so(conn, "DON_VI_LAM_TRON", 1000)) or 1,
    }
