"""Việc tự động của kho (thiết kế backend 6.8)."""
from __future__ import annotations

from app.chung import dong_ho, nhat_ky, thong_bao
from app.chung.ket_noi import nhieu
from app.chung.viec_tu_dong import viec_dinh_ky
from app.kho import ton_kho


@viec_dinh_ky("kho.danh_dau_lo", "Đánh dấu lô cận hạn, khóa lô hết hạn", luc="06:00")
def danh_dau_lo(conn, ky: str, nguoi=None) -> dict:
    """QT-KH-09, 10: chạy cho ngày kinh doanh `ky`."""
    het, can, binh_thuong = [], [], []
    for l in nhieu(conn, "SELECT l.*, nl.nguong_can_han_ngay, nl.ten FROM lo_hang l JOIN nguyen_lieu nl"
                         " ON nl.id = l.nguyen_lieu_id WHERE l.ton_lo > 0 OR l.trang_thai <> 'Hết hạn'"):
        con = (dong_ho.doc(l["han_su_dung"] + " 00:00:00") - dong_ho.doc(ky + " 00:00:00")).days
        moi = "Hết hạn" if con <= 0 else ("Cận hạn" if l["nguong_can_han_ngay"] and con <= l["nguong_can_han_ngay"]
                                          else "Bình thường")
        if moi == l["trang_thai"] or l["trang_thai"] == "Hết hạn":
            continue
        conn.execute("UPDATE lo_hang SET trang_thai = ? WHERE nguyen_lieu_id = ? AND ma_lo = ?",
                     (moi, l["nguyen_lieu_id"], l["ma_lo"]))
        {"Hết hạn": het, "Cận hạn": can, "Bình thường": binh_thuong}[moi].append((l["nguyen_lieu_id"], l["ma_lo"], l["ten"]))
    kq = ton_kho.sau_khi_doi_ton(conn, [x[0] for x in het], "Lô hết hạn") if het else {"monTamNgung": []}
    nhan = thong_bao.nguoi_theo_vi_tri(conn, "THU_KHO", "QUAN_LY_CA")
    if het:
        thong_bao.gui(conn, nhan, "Lô hết hạn", "Lô hết hạn, đã khóa: " + ", ".join(f"{t} ({lo})" for _, lo, t in het))
    if can:
        thong_bao.gui(conn, nhan, "Lô cận hạn", "Lô cận hạn: " + ", ".join(f"{t} ({lo})" for _, lo, t in can))
    for nl, lo, _ in het + can + binh_thuong:
        nhat_ky.ghi(conn, None, "lo_hang", nl, "Đổi trạng thái", moi={"maLo": lo}, ly_do="Việc tự động đầu ngày")
    return {"soBanGhi": len(het) + len(can) + len(binh_thuong), "loHetHan": [x[1] for x in het],
            "loCanHan": [x[1] for x in can], "monTamNgung": kq["monTamNgung"]}


@viec_dinh_ky("kho.doi_chieu_cache", "Đối chiếu tồn lưu sẵn với sổ cái", luc="03:00")
def doi_chieu_cache(conn, ky: str, nguoi=None) -> dict:
    """NFR-03, thiết kế CSDL 6.4: chỉ báo, không tự sửa."""
    lech = nhieu(conn, "SELECT nl.id, nl.ten, nl.ton_so_sach, coalesce(g.tong, 0) AS so_cai FROM nguyen_lieu nl"
                       " LEFT JOIN (SELECT nguyen_lieu_id, sum(so_luong) AS tong FROM giao_dich_kho GROUP BY nguyen_lieu_id) g"
                       " ON g.nguyen_lieu_id = nl.id WHERE round(nl.ton_so_sach - coalesce(g.tong, 0), 3) <> 0")
    lech += nhieu(conn, "SELECT l.nguyen_lieu_id AS id, l.ma_lo AS ten, l.ton_lo AS ton_so_sach, coalesce(g.tong, 0) AS so_cai"
                        " FROM lo_hang l LEFT JOIN (SELECT nguyen_lieu_id, ma_lo, sum(so_luong) AS tong FROM giao_dich_kho"
                        " GROUP BY nguyen_lieu_id, ma_lo) g ON g.nguyen_lieu_id = l.nguyen_lieu_id AND g.ma_lo = l.ma_lo"
                        " WHERE round(l.ton_lo - coalesce(g.tong, 0), 3) <> 0")
    if lech:
        for r in lech:
            nhat_ky.ghi(conn, None, "nguyen_lieu", r["id"], "Đối chiếu cache", cu={"cache": r["ton_so_sach"]},
                        moi={"soCai": r["so_cai"]}, ly_do=f"Lệch {r['ten']}")
        thong_bao.gui(conn, thong_bao.nguoi_co_vai_tro(conn, "CHU_QUAN"), "Lệch cache",
                      f"Đối chiếu tồn kho {ky}: {len(lech)} chỗ lệch với sổ cái")
    return {"soBanGhi": len(lech), "lech": [r["ten"] for r in lech]}
