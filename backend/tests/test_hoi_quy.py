"""Ca thử hồi quy cho các lỗi gặp khi sửa đợt sau kiểm thử."""
import pytest

from tests.conftest import CHU_QUAN, MAY_KHO, QLC_B
from tests.test_hoa_don import TN_BAN, TN_TT, _order_b05, _tra


def test_hoa_don_da_tra_giu_ten_ban_khi_chuyen_ban(may):
    """DEF-037: trả một hóa đơn tách ở B05 rồi chuyển phần còn lại sang B07."""
    o, dong = _order_b05(may)
    h1, h2 = may.post(TN_TT, f"/order/{o}/hoa-don", {"tach": [
        [{"dongOrderId": dong[7], "soLuong": 2}], [{"dongOrderId": dong[4], "soLuong": 2}, {"dongOrderId": dong[8], "soLuong": 10}]]}).json()
    assert _tra(may, h1, [{"ma": "TM", "soTien": h1["tongPhaiTra"]}]).status_code == 200
    may.dat_gio("2026-11-14 20:10:00")
    assert may.post(TN_BAN, "/ban/B05/chuyen", {"banDich": "B07"}).status_code == 200
    may.dat_gio("2026-11-14 20:20:00")
    h3 = may.post(TN_TT, f"/order/{o}/hoa-don", {}).json()[0]
    assert h3["ban"] == "B07" and h3["tongPhaiTra"] == h2["tongPhaiTra"]
    assert _tra(may, h3, [{"ma": "TM", "soTien": h3["tongPhaiTra"]}]).status_code == 200
    assert may.get(TN_TT, f"/hoa-don/{h1['id']}").json()["ban"] == "B05"
    assert may.get(TN_TT, f"/hoa-don/{h3['id']}").json()["ban"] == "B07"
    theo_ban = {b: [x["id"] for x in may.get(TN_TT, "/hoa-don", params={"ban": b, "trangThai": "Đã thanh toán"}).json()["duLieu"]]
                for b in ("B05", "B07")}
    assert h1["id"] in theo_ban["B05"] and h1["id"] not in theo_ban["B07"]
    assert h3["id"] in theo_ban["B07"] and h3["id"] not in theo_ban["B05"]


def test_ca_bat_dau_truoc_6_gio_van_nhan_duoc_may(may_that):
    """DEF-241: lúc 05:50 ngày kinh doanh còn là hôm trước, nhưng ca 04:00 của hôm nay đang chạy."""
    may_that.sql("INSERT INTO ca_lam_viec (id, ma, ten, gio_bat_dau, gio_ket_thuc) VALUES (9, 'SOM', 'Ca sớm', '04:00', '10:00')")
    may_that.sql("INSERT INTO phan_ca (nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id, vai_thu_ngan) VALUES (6, '2026-11-15', 9, 3, 'Cả hai')")
    may_that.dat_gio("2026-11-15 05:50:00")
    ma = may_that.sql("SELECT ma_dinh_danh FROM thiet_bi WHERE id = 9")[0]["ma_dinh_danh"]
    r = may_that.post(None, "/auth/may", {"may": "may-thu-ngan", "maDinhDanh": ma, "matKhau": "songque123",
                                          "nguoiTruc": "nv006", "maPin": "123456"})
    assert r.status_code == 200, r.text
    r = may_that.post(None, "/auth/may", {"may": "may-thu-ngan", "maDinhDanh": ma, "matKhau": "songque123",
                                          "nguoiTruc": "nv005", "maPin": "123456"})
    assert r.status_code == 409 and r.json()["quyTac"] == "QT-NV-07"           # ca B hôm trước đã hết


@pytest.mark.parametrize("token,duong_dan", [
    (CHU_QUAN, "/bao-cao/bao-cao-ngay/2026-02-30"),
    (CHU_QUAN, "/khach-hang/bao-cao?tuNgay=2026-02-01&denNgay=2026-02-30"),
    (MAY_KHO, "/kho/bao-cao-hang-tuoi?nguyenLieuId=7&tuNgay=2026-11-20&denNgay=2026-11-01")])
def test_ngay_khong_co_that_hoac_khoang_nguoc(may, token, duong_dan):
    """DEF-033, DEF-034: tham số ngày bắt buộc cũng phải qua bộ kiểm ngày."""
    assert may.get(token, duong_dan).status_code == 422


def test_huy_phong_dung_moc_24_gio_tinh_theo_phut(may):
    """QT-BG-11: hủy trong phút đúng mốc 24 giờ vẫn được hoàn cọc, và lập được phiếu hoàn."""
    d = may.post(QLC_B, "/dat-phong", {"kenh": "Điện thoại", "tenKhach": "Anh Huy", "sdtKhach": "0912000222", "soKhach": 8,
                                       "gioHen": "2026-11-16 12:00:00", "banId": 29, "goiDecorId": 1}).json()
    y = d["yeuCauDecor"]["id"]
    assert may.post(TN_TT, f"/yeu-cau-decor/{y}/thu-coc", {"phuongThucTtId": 1}).status_code == 201
    may.sql("UPDATE dat_ban SET gio_hen = '2026-11-15 21:00:00' WHERE id = ?", (d["id"],))
    may.dat_gio("2026-11-14 21:00:20")
    assert may.post(QLC_B, f"/dat-ban/{d['id']}/huy", {"lyDo": "Bận", "benHuy": "Khách"}).status_code == 200
    c = may.sql("SELECT id, trang_thai FROM phieu_thu_coc")[-1]
    assert c["trang_thai"] == "Đang giữ"
    r = may.post(TN_TT, f"/phieu-thu-coc/{c['id']}/hoan-coc", {"phuongThucTtId": 1})        # DEF-245: trigger so tới giây
    assert r.status_code == 201, r.text


def _phong_da_coc(may, goi=1, pt=1):
    """Phòng P03 hẹn 18/11 19:00, gói `goi` và một bóng số 100.000, đã thu cọc."""
    d = may.post(QLC_B, "/dat-phong", {"kenh": "Điện thoại", "tenKhach": "Chị Hương", "sdtKhach": "0988777666", "soKhach": 10,
                                       "gioHen": "2026-11-18 19:00:00", "banId": 29, "goiDecorId": goi,
                                       "phuKien": [{"phuKienDecorId": 1, "soLuong": 1}]}).json()
    y = may.post(TN_TT, f"/yeu-cau-decor/{d['yeuCauDecor']['id']}/thu-coc", {"phuongThucTtId": pt, "maGiaoDich": "FT-COC"}).json()
    assert y["trangThai"] == "Đã xác nhận"
    return d["id"], y


def test_doi_goi_decor_sau_khi_coc(may):
    """DEF-040: lên gói thì thu bù cho đủ 50%; hủy đủ sớm thì hoàn cả hai phiếu cọc."""
    d, y = _phong_da_coc(may)
    r = may.put(QLC_B, f"/yeu-cau-decor/{y['id']}", {"goiDecorId": 3})
    assert r.status_code == 200, r.text
    z = r.json()
    assert (z["goi"]["id"], z["phiDecor"], z["tienCoc"], z["cocDangGiu"], z["cocConThieu"], z["trangThai"]) == \
        (3, 1600000, 800000, 200000, 600000, "Chờ cọc")
    assert z["lichSuDoi"][-1]["phiTruoc"] == 400000 and z["lichSuDoi"][-1]["phiSau"] == 1600000
    viec = may.sql("SELECT h.noi_dung FROM hang_muc_decor h JOIN viec_decor v ON v.id = h.viec_decor_id WHERE v.yeu_cau_decor_id = ?", (y["id"],))
    mau = may.sql("SELECT count(*) AS n FROM hang_muc_goi_decor WHERE goi_decor_id = 3")[0]["n"]
    assert len(viec) == mau + 1                       # hạng mục theo gói mới, cộng phụ kiện; không còn hạng mục gói cũ
    # quá giờ chuẩn bị mà chưa thu bù: quán đang giữ tiền của khách nên không tự hủy
    from app.chung import viec_tu_dong
    from app.chung.ket_noi import mo_ket_noi
    may.sql("INSERT INTO lich_ca_tuan (tuan_bat_dau, nguoi_lap_id, thoi_diem_lap) VALUES ('2026-11-16', 2, '2026-11-14 20:00:00')")
    may.sql("INSERT INTO phan_ca (nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id) SELECT 2, '2026-11-18', 2, vi_tri_id FROM nhan_vien WHERE id = 2")
    may.dat_gio("2026-11-18 18:40:00")
    conn = mo_ket_noi(may.duong_dan)
    kq = viec_tu_dong.quet(conn, "ban.dat_ban")["ban.dat_ban"]
    conn.close()
    assert kq["huyQuaHanCoc"] == [] and kq["baoChuaBuCoc"] == [y["soPhieu"]]
    may.dat_gio("2026-11-14 20:10:00")
    z = may.post(TN_TT, f"/yeu-cau-decor/{y['id']}/thu-coc", {"phuongThucTtId": 2, "maGiaoDich": "FT-BU"}).json()
    assert (z["trangThai"], z["phieuThuCoc"]["soTien"], z["cocDangGiu"], z["cocConThieu"]) == ("Đã xác nhận", 600000, 800000, 0)
    assert may.post(TN_TT, f"/yeu-cau-decor/{y['id']}/thu-coc", {"phuongThucTtId": 1}).status_code == 409
    may.post(QLC_B, f"/dat-ban/{d}/huy", {"lyDo": "Khách đổi lịch"})
    assert sorted(x["phieuThuCoc"]["soTien"] for x in may.get(TN_TT, "/hoan-coc").json()["canHoan"]) == [200000, 600000]


def test_ha_goi_decor_sau_khi_coc(may):
    """DEF-040, VL-20: xuống gói rẻ hơn thì giữ xác nhận, phần cọc dư trừ vào hóa đơn, kể cả khi cọc vượt phí gói mới."""
    _, y = _phong_da_coc(may, goi=2)                  # phí 900.000, cọc 450.000
    r = may.put(QLC_B, f"/yeu-cau-decor/{y['id']}", {"goiDecorId": 1})
    assert r.status_code == 200, r.text
    z = r.json()
    assert (z["phiDecor"], z["tienCoc"], z["cocDangGiu"], z["trangThai"]) == (400000, 200000, 450000, "Đã xác nhận")


def test_tu_choi_hoan_coc_khong_mat_coc(may):
    """DEF-137: từ chối phiếu hoàn chỉ trả về lập lại, cọc vẫn là tiền phải hoàn cho khách."""
    d, _ = _phong_da_coc(may, pt=2)
    may.post(QLC_B, f"/dat-ban/{d}/huy", {"lyDo": "Khách đổi lịch"})
    t = may.get(TN_TT, "/hoan-coc").json()["canHoan"][0]["phieuThuCoc"]["id"]
    h = may.post(TN_TT, f"/phieu-thu-coc/{t}/hoan-coc", {"phuongThucTtId": 2}).json()["id"]
    assert may.post(QLC_B, f"/hoan-coc/{h}/tu-choi", {"lyDo": "Chưa gọi lại khách"}).json()["trangThai"] == "Từ chối"
    assert may.sql("SELECT trang_thai FROM phieu_thu_coc WHERE id = ?", (t,))[0]["trang_thai"] == "Đang giữ"
    p = next(x for x in may.get(TN_TT, "/hoan-coc").json()["phieu"] if x["id"] == h)
    assert p["lyDoTuChoi"] == "Chưa gọi lại khách"
    assert may.post(TN_TT, f"/hoan-coc/{h}/chi").status_code == 409
    assert may.post(TN_TT, f"/phieu-thu-coc/{t}/hoan-coc", {"phuongThucTtId": 2}).json()["id"] == h      # cùng phiếu, gửi lại
    assert may.post(TN_TT, f"/phieu-thu-coc/{t}/hoan-coc", {"phuongThucTtId": 2}).status_code == 409     # đang chờ duyệt
    assert may.post(QLC_B, f"/hoan-coc/{h}/duyet").json()["trangThai"] == "Đã duyệt"
    r = may.post(TN_TT, f"/hoan-coc/{h}/chi", {"maGiaoDich": "FT-HOAN"})
    assert r.status_code == 200, r.text
    assert may.sql("SELECT trang_thai FROM phieu_thu_coc WHERE id = ?", (t,))[0]["trang_thai"] == "Đã hoàn"


def test_ly_do_tu_choi_hoan_tien_duoc_luu(may):
    """DEF-235."""
    o, dong = _order_b05(may)
    h = may.post(TN_TT, f"/order/{o}/hoa-don").json()[0]
    h = _tra(may, h, [{"ma": "TM", "soTien": h["tongPhaiTra"]}]).json()
    p = may.post(TN_TT, f"/hoa-don/{h['id']}/hoan-tien", {"phuongThucTtId": 1, "lyDo": "Thử", "dong": [
        {"dongHoaDonId": h["dong"][0]["id"], "soLuong": 1}]}).json()
    assert may.post(QLC_B, f"/hoan-tien/{p['id']}/tu-choi", {"lyDo": "Món không lỗi"}).json()["lyDoTuChoi"] == "Món không lỗi"


def test_hoan_ca_hoa_don_khong_vuot_tong(may):
    """DEF-132: từng dòng làm tròn lên cộng lại vẫn không quá số khách đã trả."""
    o, _ = _order_b05(may)
    h = may.post(TN_TT, f"/order/{o}/hoa-don").json()[0]
    h = _tra(may, h, [{"ma": "TM", "soTien": h["tongPhaiTra"]}]).json()
    r = may.post(TN_TT, f"/hoa-don/{h['id']}/hoan-tien", {"phuongThucTtId": 1, "lyDo": "Hoàn cả bàn", "dong": [
        {"dongHoaDonId": d["id"], "soLuong": d["soLuong"]} for d in h["dong"]]})
    assert r.status_code == 201, r.text
    assert h["tongCong"] - 1000 * len(h["dong"]) < r.json()["soTienHoan"] <= h["tongCong"]


def test_lo_het_han_khi_mon_dang_giu_ton(may):
    """DEF-092: cả kho bia là lô vừa hết hạn sau khi khách gọi; khách vẫn trả tiền được, món mới thì bị chặn."""
    o, _ = _order_b05(may)
    may.sql("UPDATE lo_hang SET trang_thai = 'Hết hạn' WHERE nguyen_lieu_id = 1")
    h = may.post(TN_TT, f"/order/{o}/hoa-don").json()[0]
    r = _tra(may, h, [{"ma": "TM", "soTien": h["tongPhaiTra"]}])
    assert r.status_code == 200, r.text
    o2 = may.post(TN_BAN, "/ban/B06/xep", {"soKhach": 2}).json()["order"]["id"]
    from tests.test_hoa_don import NAM
    r = may.post(NAM, f"/order/{o2}/gui-mon", {"dong": [{"monId": 8, "soLuong": 1}]})
    assert r.json()["biChan"] and not r.json()["daGui"]


def test_lo_con_han_xuat_truoc_lo_het_han(may):
    """DEF-092: còn lô dùng được thì không đụng tới lô hết hạn dù hạn của nó sớm hơn."""
    from app.chung.ket_noi import mo_ket_noi
    from app.kho import ton_kho
    may.sql("INSERT INTO lo_hang (nguyen_lieu_id, ma_lo, han_su_dung, so_luong_nhap, trang_thai) VALUES (1, 'CU', '2026-11-10', 5, 'Hết hạn')")
    may.sql("INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von)"
            " VALUES ('2026-11-14 06:00:00', '2026-11-14', 1, 'CU', 'Tồn đầu kỳ', 5, 12000)")
    conn = mo_ket_noi(may.duong_dan)
    assert "CU" not in [lo for lo, _ in ton_kho.phan_lo_fefo(conn, 1, 3, "2026-11-09")]
    conn.close()


def test_lo_het_han_tu_truoc_khi_goi_thi_khong_xuat(may):
    """DEF-244: lô đã hết hạn từ trước lúc gọi món thì không được xuất bán hay ghi hao hụt, kể cả khi trạng thái lô cập nhật trễ."""
    from tests.test_hoa_don import NAM
    o, dong = _order_b05(may)
    may.sql("UPDATE lo_hang SET trang_thai = 'Hết hạn', han_su_dung = '2026-11-13' WHERE nguyen_lieu_id = 1")
    h = may.post(TN_TT, f"/order/{o}/hoa-don").json()[0]
    r = _tra(may, h, [{"ma": "TM", "soTien": h["tongPhaiTra"]}])
    assert r.status_code == 409 and r.json()["quyTac"] == "QT-KH-08"
    assert may.get(TN_TT, f"/hoa-don/{h['id']}").json()["trangThai"] == "Tạm"
    may.sql("UPDATE lo_hang SET han_su_dung = '2026-11-14' WHERE nguyen_lieu_id = 1")      # ngày 14/11 lúc gọi là ngày cuối còn hạn
    assert _tra(may, h, [{"ma": "TM", "soTien": h["tongPhaiTra"]}]).status_code == 200


def test_mon_goi_sau_nhan_lo_con_han(may):
    """DEF-244: một hóa đơn có món gọi trước và sau lúc lô hết hạn: món gọi sau chỉ lấy lô còn hạn, món gọi trước lấy lô cũ."""
    from app.chung.ket_noi import mo_ket_noi
    from tests.test_hoa_don import NAM
    lo = may.sql("SELECT ma_lo, ton_lo, han_su_dung FROM lo_hang WHERE nguyen_lieu_id = 1 AND trang_thai <> 'Hết hạn' ORDER BY han_su_dung")
    o = may.post(TN_BAN, "/ban/B05/xep", {"soKhach": 6}).json()["order"]["id"]
    d1, d2 = [may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": 8, "soLuong": 4}]}).json()["daGui"][0]["dongOrderId"] for _ in range(2)]
    conn = mo_ket_noi(may.duong_dan)
    conn.execute("UPDATE lo_hang SET trang_thai = 'Hết hạn', han_su_dung = '2026-11-13' WHERE nguyen_lieu_id = 1")
    conn.execute("INSERT INTO lo_hang (nguyen_lieu_id, ma_lo, han_su_dung, so_luong_nhap, trang_thai) VALUES (1, 'MOI', '2027-11-10', 4, 'Bình thường')")
    conn.execute("INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von)"
                 " VALUES ('2026-11-14 06:00:00', '2026-11-14', 1, 'MOI', 'Tồn đầu kỳ', 4, 12000)")
    goi = conn.execute("SELECT sql FROM sqlite_master WHERE type = 'trigger' AND tbl_name = 'dong_order' AND sql LIKE '%BEFORE UPDATE%'").fetchall()
    ten = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'trigger' AND tbl_name = 'dong_order' AND sql LIKE '%BEFORE UPDATE%'")]
    for t in ten:
        conn.execute(f"DROP TRIGGER {t}")
    conn.execute("UPDATE dong_order SET thoi_diem_goi = '2026-11-13 23:00:00' WHERE id = ?", (d1,))
    for r in goi:
        conn.execute(r[0])
    conn.close()
    h = may.post(TN_TT, f"/order/{o}/hoa-don").json()[0]
    r = _tra(may, h, [{"ma": "TM", "soTien": h["tongPhaiTra"]}])
    assert r.status_code == 200, r.text
    xuat = may.sql("SELECT dh.dong_order_id AS d, k.ma_lo, -k.so_luong AS sl FROM giao_dich_kho k JOIN dong_hoa_don dh ON dh.id = k.dong_hoa_don_id"
                   " WHERE dh.hoa_don_id = ?", (h["id"],))
    assert {x["d"]: x["ma_lo"] for x in xuat if x["d"] == d2} == {d2: "MOI"}
    assert sum(x["sl"] for x in xuat if x["d"] == d1) == 4 and all(x["ma_lo"] in {y["ma_lo"] for y in lo} for x in xuat if x["d"] == d1)


def test_voucher_theo_nhom_mon(may):
    """DEF-212."""
    mau = {"ma": "MV77", "ten": "Giảm 10% lẩu", "loaiGiam": "%", "mucGiam": 10, "hoaDonToiThieu": 0, "soNgayHieuLuc": 30,
           "nguon": "Đợt phát"}
    assert may.post(CHU_QUAN, "/mau-voucher", {**mau, "phamVi": "Không có nhóm này"}).status_code == 422
    r = may.post(CHU_QUAN, "/mau-voucher", {**mau, "phamVi": "Lẩu"})
    assert r.status_code == 201 and r.json()["phamVi"] == "Lẩu", r.text
    r = may.patch(CHU_QUAN, f"/mau-voucher/{r.json()['id']}", {"phamVi": "Đồ uống"})
    assert r.json()["phamVi"] == "Đồ uống"
    assert may.sql("SELECT nhom_mon_id FROM mau_voucher WHERE ma = 'MV77'")[0]["nhom_mon_id"] is None


def test_phu_thu_bang_0(may):
    """DEF-149."""
    r = may.patch(CHU_QUAN, "/phu-thu/1", {"giaTri": 0})
    assert r.status_code == 200 and next(p for p in r.json()["phuThu"] if p["id"] == 1)["giaTri"] == 0
    assert may.patch(CHU_QUAN, "/phu-thu/1", {"giaTri": -1}).status_code == 422


def test_canh_bao_lam_lien_tuc_qua_12_gio(may):
    """DEF-162: ca A nối ca B là 14 giờ; hai ca có nghỉ giữa thì không nhắc."""
    may.sql("INSERT INTO phan_ca (nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id, khu_vuc_id) SELECT 7, p.ngay, 3 - p.ca_lam_viec_id,"
            " p.vi_tri_id, p.khu_vuc_id FROM phan_ca p WHERE p.nhan_vien_id = 7 AND p.ngay = '2026-11-14' AND p.ca_lam_viec_id IN (1, 2)")
    cb = [c for c in may.get(QLC_B, "/nhan-vien/lich-ca", params={"tuan": "2026-11-09"}).json()["canhBao"]
          if c["loai"] == "Làm liên tục quá lâu"]
    assert [(c["ngay"], c["ca"]) for c in cb if "14 giờ" in c["noiDung"]] == [("2026-11-14", "A + B")], cb


def test_nang_cap_csdl_cu(tmp_path):
    """S8: CSDL tạo từ bản trước nâng cấp tại chỗ ra đúng định nghĩa của CSDL tạo mới, không đổi dữ liệu."""
    import sqlite3
    from app.chung import bo_sung_csdl
    from tao_csdl import nang_cap, tao
    moi = tao(tmp_path / "moi.db")
    ham = bo_sung_csdl.nang_cap
    bo_sung_csdl.nang_cap = lambda conn: []           # tạo như bản trước khi có S8
    try:
        cu = tao(tmp_path / "cu.db")
    finally:
        bo_sung_csdl.nang_cap = ham
    c, m = sqlite3.connect(cu), sqlite3.connect(moi)
    assert not bo_sung_csdl.con_thieu(m)
    assert {"phieu_hoan_tien.ma_giao_dich", "ma_xac_nhan_sms", "trg_hoa_don_thanh_toan"} <= set(bo_sung_csdl.con_thieu(c))   # cột, CHECK, trigger
    truoc = c.execute("SELECT * FROM voucher").fetchall()
    c.close()
    da_doi, sao_luu = nang_cap(cu)
    assert da_doi and sao_luu.exists()
    c = sqlite3.connect(cu)
    xem = "SELECT name, sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY name"
    gon = lambda k: [(t, " ".join(s.split())) for t, s in k.execute(xem)]
    assert gon(c) == gon(m)
    assert c.execute("SELECT thoi_diem_chi FROM phieu_hoan_tien").fetchall() == [("2026-11-14 21:15:00",)]    # trước S10 duyệt là chi luôn
    assert [r[:len(truoc[0])] for r in c.execute("SELECT * FROM voucher").fetchall()] == truoc
    assert c.execute("PRAGMA integrity_check").fetchone()[0] == "ok" and not c.execute("PRAGMA foreign_key_check").fetchall()
    c.close(), m.close()
    assert nang_cap(cu) == ([], None)                 # chạy lại không đổi gì, không để lại file sao lưu thừa
    assert sao_luu.exists()                           # và không xóa bản sao lưu của lần trước


def test_nang_cap_trigger_han_su_dung_ban_truoc(tmp_path):
    """VL-46: CSDL đã nâng cấp trước ngày 28/12/2026 còn so hạn bằng dấu >; nâng cấp lại phải ra đúng CSDL tạo mới."""
    import sqlite3
    from app.chung import bo_sung_csdl
    from tao_csdl import nang_cap, tao
    f = tao(tmp_path / "quan.db")
    dn = lambda k: {t: s for t, s in k.execute("SELECT name, sql FROM sqlite_master WHERE name IN ('trg_hoa_don_sau_thanh_toan', 'trg_gdk_lo')")}
    c = sqlite3.connect(f)
    moi = dn(c)
    for ten, mau in (("trg_hoa_don_sau_thanh_toan", bo_sung_csdl._LO_CON_HAN), ("trg_gdk_lo", bo_sung_csdl._GOI_KHI_CON_HAN)):
        assert mau.format(ss=">=") in moi[ten]
        c.execute(f"DROP TRIGGER {ten}")
        c.execute(moi[ten].replace(mau.format(ss=">="), mau.format(ss=">")))
    c.commit()
    assert set(bo_sung_csdl.con_thieu(c)) == set(moi) and dn(c) != moi
    c.close()
    nang_cap(f)
    c = sqlite3.connect(f)
    assert dn(c) == moi and not bo_sung_csdl.con_thieu(c)
    c.close()

def test_nang_cap_bo_cot_vi_pham_bcnf(tmp_path):
    """Thiết kế CSDL 12.2: CSDL đã lên bản S10 đầu tiên còn ba cột suy được từ cột khác. Nâng cấp lại thì bỏ cột mà không mất
    dữ liệu, ra đúng định nghĩa của CSDL tạo mới; phiếu hoàn đã duyệt mà chưa chi vẫn là chưa chi."""
    import sqlite3
    from app.chung import bo_sung_csdl as bs
    from tao_csdl import nang_cap, tao
    f, moi = tao(tmp_path / "quan.db"), tao(tmp_path / "moi.db")
    khoa = "trg_hoan_tien_khoa"
    c = sqlite3.connect(f)
    c.execute("ALTER TABLE phieu_hoan_tien ADD COLUMN cho_chi INTEGER CHECK (cho_chi IN (0, 1))")
    c.execute("ALTER TABLE phieu_hoan_tien ADD COLUMN nguoi_chi_id INTEGER REFERENCES nhan_vien(id)")
    c.execute("ALTER TABLE phieu_doi_ca ADD COLUMN quan_ly_xep_id INTEGER REFERENCES nhan_vien(id)")
    sql = c.execute("SELECT sql FROM sqlite_master WHERE name = ?", (khoa,)).fetchone()[0]
    for ten in (khoa, "trg_doi_ca_khoa"):
        khoa_doi_ca = c.execute("SELECT sql FROM sqlite_master WHERE name = ?", (ten,)).fetchone()[0]
        c.execute(f"DROP TRIGGER {ten}")
    c.execute("UPDATE phieu_hoan_tien SET thoi_diem_chi = NULL")                               # phiếu 1 có từ trước S10: ba cột trống
    c.execute("UPDATE phieu_doi_ca SET quan_ly_xep_id = nguoi_duyet_id, xep_thay = 0")
    c.execute("INSERT INTO phieu_hoan_tien (id, so_phieu, hoa_don_id, ngay_kd, so_tien_hoan, phuong_thuc_tt_id, ly_do, nguoi_de_nghi_id,"
              " thoi_diem_lap, cap_duyet) VALUES (2, 'HT-CHO', 1, '2026-11-14', 1000, 1, 'x', 6, '2026-11-14 21:20:00', 'Quản lý ca')")
    c.execute("UPDATE phieu_hoan_tien SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-14 21:21:00',"
              " phan_ca_id = 12, cho_chi = 1 WHERE id = 2")
    dau = sql.index(bs._KHOA_HOAN)
    c.execute(sql[:dau] + bs._KHOA_HOAN + bs._CHI_CU + sql[sql.index("BEGIN"):])
    c.execute(khoa_doi_ca)
    c.commit()
    assert set(bs.con_thieu(c)) == {f"{b}.{x} (phải bỏ)" for b, x in bs.COT_BO[:3]} | {khoa}
    c.close()
    nang_cap(f)
    c, m = sqlite3.connect(f), sqlite3.connect(moi)
    gon = lambda k: [(t, " ".join(s.split())) for t, s in k.execute("SELECT name, sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY name")]
    assert gon(c) == gon(m) and not bs.con_thieu(c)
    assert c.execute("SELECT id, thoi_diem_chi FROM phieu_hoan_tien ORDER BY id").fetchall() == [(1, "2026-11-14 21:15:00"), (2, None)]
    assert c.execute("SELECT xep_thay, nguoi_duyet_id FROM phieu_doi_ca WHERE id = 1").fetchone() == (1, 2)
    c.close(), m.close()
    assert nang_cap(f) == ([], None)

def _them_lai_cot_ghi_lap(f, lech: bool):
    """Dựng lại bản trước 30/12/2026: ba bảng còn ghi lặp giờ, người của chứng từ gốc, kèm CHECK và trigger nhắc tới cột đó."""
    import sqlite3
    from app.chung import bo_sung_csdl as bs
    c = sqlite3.connect(f, isolation_level=None)
    ten_tg = ("trg_giu_ton_luong_them", "trg_giu_ton_luong_sua", "trg_thu_coc_khoa", "trg_ktt_sua", "trg_hoa_don_thanh_toan",
              "trg_hoa_don_sau_thanh_toan")
    sql = {t: c.execute("SELECT sql FROM sqlite_master WHERE name = ?", (t,)).fetchone()[0] for t in ten_tg}
    for t in ten_tg:
        c.execute(f"DROP TRIGGER {t}")
    for bang, cot, nguon in (
            ("giu_ton", "thoi_diem_giu", "SELECT thoi_diem_goi FROM dong_order WHERE id = dong_order_id"),
            ("khoan_thanh_toan", "thoi_diem", "SELECT thoi_diem_thanh_toan FROM hoa_don WHERE id = hoa_don_id"),
            ("khoan_thanh_toan", "thu_ngan_id", "SELECT p.nhan_vien_id FROM hoa_don h JOIN phan_ca p ON p.id = h.phan_ca_id WHERE h.id = hoa_don_id"),
            ("phieu_thu_coc", "thu_ngan_id", "SELECT nhan_vien_id FROM phan_ca WHERE id = phan_ca_id"),
            ("phieu_thu_coc", "hoa_don_id", "SELECT h.id FROM hoa_don h WHERE h.yeu_cau_decor_id = phieu_thu_coc.yeu_cau_decor_id"
                                            " AND phieu_thu_coc.trang_thai = 'Đã trừ vào hóa đơn'")):
        kieu = {"thu_ngan_id": "INTEGER REFERENCES nhan_vien(id)", "hoa_don_id": "INTEGER REFERENCES hoa_don(id)"}.get(cot, "TEXT")
        c.execute(f"ALTER TABLE {bang} ADD COLUMN {cot} {kieu}")
        c.execute(f"UPDATE {bang} SET {cot} = ({nguon})")
    c.execute("CREATE INDEX ix_phieu_thu_coc_hoa_don_id ON phieu_thu_coc(hoa_don_id)")
    if lech:
        c.execute("UPDATE khoan_thanh_toan SET thu_ngan_id = 3 WHERE id = 1")
    c.execute("PRAGMA writable_schema = ON")
    for bang, cot in (("giu_ton", "thoi_diem_giu"), ("khoan_thanh_toan", "thoi_diem")):
        cu = c.execute("SELECT sql FROM sqlite_master WHERE name = ?", (bang,)).fetchone()[0]
        dau = cu.rindex("\n) STRICT")
        c.execute("UPDATE sqlite_master SET sql = ? WHERE type = 'table' AND name = ?", (cu[:dau] + bs._CK_GIO.format(cot=cot) + cu[dau:], bang))
    ck = next(cu for bang, cu, _ in bs.CHECK_NOI if bang == "phieu_thu_coc")
    moc = "    CHECK ((trang_thai = 'Đã chuyển doanh thu')"
    c.execute("UPDATE sqlite_master SET sql = replace(sql, ?, ?) WHERE type = 'table' AND name = 'phieu_thu_coc'", (moc, ck + moc))
    c.execute(f"PRAGMA schema_version = {c.execute('PRAGMA schema_version').fetchone()[0] + 1}")
    c.execute("PRAGMA writable_schema = RESET")
    doi = dict(bs.TRIGGER_DOI)
    for t in ten_tg:
        for cu, moi in doi.get(t, []):
            if moi and ("giu_ton" in t or "hoa_don_id" in cu):
                sql[t] = sql[t].replace(moi, cu)
        c.execute(sql[t].replace("<> OLD.luong_moi_don_vi;", "<> OLD.luong_moi_don_vi OR NEW.thoi_diem_giu <> OLD.thoi_diem_giu;")
                  .replace("<> OLD.ngay_kd\n", "<> OLD.ngay_kd OR NEW.thu_ngan_id <> OLD.thu_ngan_id\n"))
    thieu = set(bs.con_thieu(c))
    c.close()
    return thieu


def test_nang_cap_bo_cot_ghi_lap_cua_chung_tu_goc(tmp_path):
    """Thiết kế CSDL 12.2: bỏ cột ghi lặp ở khoan_thanh_toan, phieu_thu_coc, giu_ton ra đúng định nghĩa của CSDL tạo mới;
    phiếu hoàn đã duyệt mà chưa chi không bị ghi nhầm là đã chi."""
    import sqlite3
    from app.chung import bo_sung_csdl as bs
    from tao_csdl import nang_cap, tao
    f, moi = tao(tmp_path / "quan.db"), tao(tmp_path / "moi.db")
    c = sqlite3.connect(f)
    c.execute("INSERT INTO phieu_hoan_tien (id, so_phieu, hoa_don_id, ngay_kd, so_tien_hoan, phuong_thuc_tt_id, ly_do, nguoi_de_nghi_id,"
              " thoi_diem_lap, cap_duyet) VALUES (2, 'HT-CHO', 1, '2026-11-14', 1000, 1, 'x', 6, '2026-11-14 21:20:00', 'Quản lý ca')")
    c.execute("UPDATE phieu_hoan_tien SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-14 21:21:00', phan_ca_id = 12 WHERE id = 2")
    c.commit(), c.close()
    assert _them_lai_cot_ghi_lap(f, lech=False) == {f"{b}.{x} (phải bỏ)" for b, x in bs.LECH_GOC} | {
        "khoan_thanh_toan", "giu_ton", "phieu_thu_coc", "trg_giu_ton_luong_them", "trg_giu_ton_luong_sua", "trg_thu_coc_khoa",
        "trg_hoa_don_thanh_toan", "trg_hoa_don_sau_thanh_toan"}
    nang_cap(f)
    c, m = sqlite3.connect(f), sqlite3.connect(moi)
    gon = lambda k: [(t, " ".join(s.split())) for t, s in k.execute("SELECT name, sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY name")]
    assert gon(c) == gon(m) and not bs.con_thieu(c)
    for bang in ("khoan_thanh_toan", "phieu_thu_coc", "giu_ton"):
        assert c.execute(f"SELECT * FROM {bang}").fetchall() == m.execute(f"SELECT * FROM {bang}").fetchall()
    assert c.execute("SELECT thoi_diem_chi FROM phieu_hoan_tien WHERE id = 2").fetchone() == (None,)
    c.close(), m.close()
    assert nang_cap(f) == ([], None)


def test_nang_cap_dung_khi_cot_ghi_lap_lech_chung_tu_goc(tmp_path):
    """Dòng ghi khác chứng từ gốc thì bỏ cột là mất dữ liệu: dừng, giữ nguyên CSDL."""
    import sqlite3
    from tao_csdl import nang_cap, tao
    f = tao(tmp_path / "quan.db")
    _them_lai_cot_ghi_lap(f, lech=True)
    with pytest.raises(RuntimeError, match="khoan_thanh_toan.thu_ngan_id: 1 dòng"):
        nang_cap(f)
    c = sqlite3.connect(f)
    assert c.execute("SELECT thu_ngan_id FROM khoan_thanh_toan WHERE id = 1").fetchone() == (3,)
    c.close()


@pytest.mark.parametrize("lech", [False, True])
def test_nang_cap_bo_nha_cung_cap_ghi_lap(tmp_path, lech):
    """Thiết kế CSDL 12.2: phiếu trả cũ ghi cả phiếu nhập gốc lẫn nhà cung cấp thì để trống nhà cung cấp; ghi lệch thì dừng."""
    import sqlite3
    from app.chung import bo_sung_csdl as bs
    from tao_csdl import nang_cap, tao
    f = tao(tmp_path / "quan.db")
    c = sqlite3.connect(f, isolation_level=None)
    gon = lambda: [(t, " ".join(s.split())) for t, s in c.execute("SELECT name, sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY name")]
    moi_tinh = gon()
    cu, moi = next((a, b) for bang, a, b in bs.CHECK_NOI if bang == "phieu_xuat")
    c.execute("PRAGMA writable_schema = ON")
    c.execute("UPDATE sqlite_master SET sql = replace(sql, ?, ?) WHERE type = 'table' AND name = 'phieu_xuat'", (moi, cu))
    c.execute(f"PRAGMA schema_version = {c.execute('PRAGMA schema_version').fetchone()[0] + 1}")
    c.execute("PRAGMA writable_schema = RESET")
    pn, ncc = c.execute("SELECT id, nha_cung_cap_id FROM phieu_nhap ORDER BY id LIMIT 1").fetchone()
    sai = c.execute("SELECT id FROM nha_cung_cap WHERE id <> ?", (ncc,)).fetchone()[0]
    for i, (n, p) in enumerate(((sai if lech else ncc, pn), (ncc, None))):
        c.execute("INSERT INTO phieu_xuat (id, so_phieu, loai, ngay_kd, thoi_diem_lap, nguoi_lap_id, nha_cung_cap_id, phieu_nhap_id, trang_thai)"
                  " VALUES (?, ?, 'Trả nhà cung cấp', '2026-11-16', '2026-11-16 10:00:00', 13, ?, ?, 'Nháp')", (900 + i, f"TR-CU-{i}", n, p))
    c.execute("UPDATE phieu_xuat SET trang_thai = 'Đã hủy' WHERE id = 900")          # phiếu đã khóa vẫn phải sửa được lúc nâng cấp
    luu = lambda: c.execute("SELECT nha_cung_cap_id, phieu_nhap_id FROM phieu_xuat WHERE id >= 900 ORDER BY id").fetchall()
    assert bs.con_thieu(c) == ["phieu_xuat"]
    if lech:
        with pytest.raises(RuntimeError, match="1 phiếu trả khác nhà cung cấp"):
            nang_cap(f)
        assert luu() == [(sai, pn), (ncc, None)] and bs.con_thieu(c) == ["phieu_xuat"]
    else:
        nang_cap(f)
        assert luu() == [(None, pn), (ncc, None)] and gon() == moi_tinh and not bs.con_thieu(c)
        assert nang_cap(f) == ([], None)
    c.close()
