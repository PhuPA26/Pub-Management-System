"""Luồng đúng và biên của F1.1 (bàn, đặt bàn, decor): kiểm cả phản hồi lẫn dữ liệu trong CSDL.

Căn cứ: thiết kế mục 17, 4.2, 4.5; QT-BG-01, 02, 10, 11, 12; QT-HD-09; QT-KH-12.
"""
from __future__ import annotations

import pytest

from tests.api.test_09_bien_trang_anh_bao_cao import PNG
from tests.api.tien_ich import (CHU_QUAN, MAI, NAM, PHUC_VU, QLC_B, TN_BAN, TN_TT, chup, goi_mon, hd, khong_doi, loi, mo_ban, mot_gt, ok, BIA)

PHONG = {"kenh": "Điện thoại", "tenKhach": "Chị Hương", "sdtKhach": "0988777666", "soKhach": 8, "gioHen": "2026-11-15 19:00:00", "banId": 29,
         "goiDecorId": 1, "dip": "Sinh nhật", "chuTheHien": "MỪNG THỌ", "mauChuDao": "Đỏ"}


def _dong(may, bang, id_):
    return may.sql(f"SELECT * FROM {bang} WHERE id = ?", (id_,))[0]


def _dat(may, **kw):
    than = {"loai": "Đặt trước", "kenh": "Điện thoại", "tenKhach": "Anh Bình", "sdtKhach": "0911000222", "soKhach": 4, "gioHen": "2026-11-16 19:00:00",
            "banId": 7, **kw}
    return ok(may.post(TN_BAN, "/dat-ban", than), 201)


def _viec(may, **kw):
    """Đặt phòng P03 có gói Cơ bản, thu cọc. Trả (id đặt bàn, id yêu cầu, id việc)."""
    d = ok(may.post(QLC_B, "/dat-phong", {**PHONG, **kw}), 201)
    y = d["yeuCauDecor"]["id"]
    ok(may.post(TN_TT, f"/yeu-cau-decor/{y}/thu-coc", {"phuongThucTtId": 1}), 201)
    return d["id"], y, mot_gt(may, "SELECT id FROM viec_decor WHERE yeu_cau_decor_id = ?", (y,))


# =============================================================================================== bàn
@pytest.mark.parametrize("ban,sk,token", [("B05", 1, TN_BAN), ("B05", 3, TN_BAN), ("B05", 6, TN_BAN), ("P01", 10, QLC_B), ("P04", 1, QLC_B)])
def test_xep_ban_so_khach_tu_1_toi_so_cho(may, ban, sk, token):
    d = ok(may.post(token, f"/ban/{ban}/xep", {"soKhach": sk}))
    o = _dong(may, "don_goi_mon", d["order"]["id"])
    assert o["so_khach"] == sk and o["trang_thai"] != "Đã đóng" and o["ngay_kd"] == "2026-11-14" and o["thoi_diem_mo"].startswith("2026-11-14 20:0")
    assert mot_gt(may, "SELECT trang_thai FROM ban WHERE ma = ?", (ban,)) == "Đang phục vụ"


@pytest.mark.parametrize("than,co", [({"soKhach": 8}, "8 khách đang ở quầy"), ({"soKhach": 10, "ban": "P02"}, "muốn phòng P02")],
                         ids=["phong-nao-cung-duoc", "chon-p02"])
def test_chuyen_yeu_cau_vip_cho_quan_ly_ca(may, than, co):
    """QT-BG-01: yêu cầu phòng VIP từ quầy tới quản lý ca đang trong ca, không tới quản lý ca khác."""
    assert ok(may.post(TN_BAN, "/ban/yeu-cau-vip", than))["quanLyCa"] == ["Đỗ Minh Tuấn"]
    tb = may.sql("SELECT * FROM thong_bao WHERE loai = 'Yêu cầu phòng VIP'")
    assert [t["nhan_vien_id"] for t in tb] == [2] and co in tb[0]["noi_dung"]
    assert mot_gt(may, "SELECT trang_thai FROM ban WHERE ma = 'P02'") == "Trống"          # chỉ báo, không xếp


def test_chuyen_yeu_cau_vip_sai(may):
    truoc = chup(may, "thong_bao")
    loi(may.post(TN_BAN, "/ban/yeu-cau-vip", {"soKhach": 4, "ban": "B05"}), 422)     # bàn thường
    loi(may.post(TN_BAN, "/ban/yeu-cau-vip", {"soKhach": 4, "ban": "P99"}), 404)
    khong_doi(may, truoc)

def test_yeu_cau_thanh_toan_va_don_ban(may):
    """17/18: bàn → Chờ thanh toán, báo thu ngân; gọi lần hai hoặc trên bàn trống bị chặn."""
    loi(may.post(NAM, "/ban/B05/yeu-cau-thanh-toan"), 409)                           # bàn trống
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 2})
    tb = mot_gt(may, "SELECT count(*) FROM thong_bao WHERE nhan_vien_id = 6")
    ok(may.post(NAM, "/ban/B05/yeu-cau-thanh-toan"))
    assert mot_gt(may, "SELECT trang_thai FROM ban WHERE ma = 'B05'") == "Chờ thanh toán"
    assert mot_gt(may, "SELECT count(*) FROM thong_bao WHERE nhan_vien_id = 6") == tb + 1     # báo thu ngân thanh toán
    loi(may.post(NAM, "/ban/B05/don-xong"), 409)                                     # chưa trả tiền thì chưa dọn
    loi(may.post(MAI, "/ban/B05/yeu-cau-thanh-toan"), 403)                           # phục vụ khu sân


# =============================================================================================== đặt bàn
def test_tu_choi_dat_ban(may):
    """Đặt bàn 3 (yêu cầu online phòng VIP, Chờ xác nhận)."""
    loi(may.post(TN_BAN, "/dat-ban/3/tu-choi", {"lyDo": "Hết phòng"}), 403)           # VIP là việc của quản lý ca
    for ld in ("", "   "):
        loi(may.post(QLC_B, "/dat-ban/3/tu-choi", {"lyDo": ld}), 422)
    ok(may.post(QLC_B, "/dat-ban/3/tu-choi", {"lyDo": "Hết phòng"}))
    d = _dong(may, "dat_ban", 3)
    assert d["trang_thai"] == "Bị từ chối" and d["ly_do_tu_choi"] == "Hết phòng"
    truoc = chup(may, "dat_ban")
    for u, than in (("tu-choi", {"lyDo": "x"}), ("xac-nhan", {"banId": 27}), ("huy", {"lyDo": "x", "benHuy": "Khách"}), ("khong-den", None)):
        loi(may.post(QLC_B, f"/dat-ban/3/{u}", than), 409)
    khong_doi(may, truoc)


def test_khach_khong_den(may):
    d = _dat(may, gioHen="2026-11-14 21:30:00")["id"]
    may.dat_gio("2026-11-14 21:50:00")
    ok(may.post(TN_BAN, f"/dat-ban/{d}/khong-den"))
    assert _dong(may, "dat_ban", d)["trang_thai"] == "Không đến"
    assert mot_gt(may, "SELECT trang_thai FROM ban WHERE id = 7") == "Trống"
    loi(may.post(TN_BAN, f"/dat-ban/{d}/khong-den"), 409)
    loi(may.post(TN_BAN, "/ban/B07/xep", {"soKhach": 4, "nhanDatTruoc": True, "datBanId": d}), 409)     # đặt bàn đã kết thúc


def test_khach_khong_den_truoc_gio_hen(may):
    """Chưa tới giờ hẹn thì chưa thể kết luận khách không đến."""
    d = _dat(may, gioHen="2026-11-16 19:00:00")["id"]
    truoc = chup(may, "dat_ban", "ban")
    loi(may.post(TN_BAN, f"/dat-ban/{d}/khong-den"), 409)
    khong_doi(may, truoc)


def test_xac_nhan_yeu_cau_vip_va_nhan_ban(may):
    ok(may.post(QLC_B, "/dat-ban/3/xac-nhan", {"banId": 27}))
    d = _dong(may, "dat_ban", 3)
    assert (d["trang_thai"], d["ban_id"], d["nguoi_xac_nhan_id"]) == ("Chờ đến", 27, 2)
    loi(may.post(QLC_B, "/dat-ban/3/xac-nhan", {"banId": 27}), 409)


@pytest.mark.parametrize("sk", [1, 4])
def test_dat_ban_luu_dung_noi_dung(may, sk):
    d = _dat(may, soKhach=sk, ghiChu="Gần cửa sổ")
    r = _dong(may, "dat_ban", d["id"])
    assert (r["so_khach"], r["ban_id"], r["gio_hen"], r["trang_thai"], r["ghi_chu"]) == (sk, 7, "2026-11-16 19:00:00", "Chờ đến", "Gần cửa sổ")
    assert r["chan_den"] == "2026-11-16 21:00:00"                                    # GIO_KHUNG_DAT_TRUNG = 2
    assert r["sdt_khach"] == "0911000222"


def test_sua_dat_ban(may):
    d = _dat(may)["id"]
    ok(may.patch(TN_BAN, f"/dat-ban/{d}", {"gioHen": "2026-11-17 18:30:00", "soKhach": 6, "banId": 5, "ghiChu": None}))
    r = _dong(may, "dat_ban", d)
    assert (r["gio_hen"], r["so_khach"], r["ban_id"], r["ghi_chu"], r["ten_khach"]) == ("2026-11-17 18:30:00", 6, 5, None, "Anh Bình")
    assert r["chan_den"] == "2026-11-17 20:30:00"


# =============================================================================================== decor
def test_vong_doi_viec_decor(may):
    """QT-BG-12: giao việc → bắt đầu → đánh dấu hạng mục → ảnh → báo xong → trả lại → báo xong → hoàn tất."""
    dat, y, v = _viec(may)
    u = f"/decor/viec/{v}"
    ct = ok(may.get(QLC_B, u))
    assert ct["ban"] == "P03" and ct["gioPhaiXong"] == "2026-11-15 18:30:00" and ct["gioBatDauChuanBi"] == "2026-11-15 17:30:00"
    assert ct["tienDo"]["xong"] == 0 and ct["tienDo"]["tong"] == len(ct["hangMuc"]) == 2 and ct["yeuCauDecor"]["trangThai"] == "Đã xác nhận"
    # người phục vụ để giao việc: ngày tiệc đã có lịch thì chỉ người có ca hôm đó (nv009 không có ca 15/11)
    pv = {p["id"] for p in ok(may.get(QLC_B, "/decor/phuc-vu", params={"ngay": "2026-11-15"}))}
    assert pv == {7, 8, 10}
    loi(may.put(QLC_B, f"{u}/phan-cong", {"nhanVienIds": [12]}), (409, 422))          # pha chế không phải phục vụ
    ok(may.put(QLC_B, f"{u}/phan-cong", {"nhanVienIds": [7]}))
    assert [x["nhan_vien_id"] for x in may.sql("SELECT * FROM phan_cong_decor WHERE viec_decor_id = ?", (v,))] == [7]
    assert [x["id"] for x in ok(may.get(NAM, "/decor/viec-cua-toi"))] == [v]
    assert ok(may.get(MAI, "/decor/viec-cua-toi")) == []
    loi(may.post(MAI, f"{u}/bat-dau"), (403, 409))                                   # không được giao
    ok(may.post(NAM, f"{u}/bat-dau"))
    assert _dong(may, "yeu_cau_decor", y)["trang_thai"] == "Đang làm"
    px = may.sql("SELECT * FROM phieu_xuat WHERE viec_decor_id = ?", (v,))[0]
    assert (px["loai"], px["trang_thai"], px["nguoi_lap_id"]) == ("Xuất vật tư decor", "Chờ xác nhận", None)      # 9.10
    for h in ct["hangMuc"]:
        loi(may.post(MAI, f"/decor/hang-muc/{h['id']}", {"daXong": True}), (403, 409))
        ok(may.post(NAM, f"/decor/hang-muc/{h['id']}", {"daXong": True}))
        r = _dong(may, "hang_muc_decor", h["id"])
        assert (r["da_xong"], r["nguoi_danh_dau_id"]) == (1, 7) and r["gio_xong"].startswith("2026-11-14 20:0")
    ok(may.post(NAM, f"/decor/hang-muc/{ct['hangMuc'][0]['id']}", {"daXong": False}))
    loi(may.post(NAM, f"{u}/bao-xong"), 409)                                         # còn hạng mục chưa xong
    ok(may.post(NAM, f"/decor/hang-muc/{ct['hangMuc'][0]['id']}"))                   # thân trống: mặc định đã xong
    loi(may.post(NAM, f"{u}/bao-xong"), 409)                                         # chưa có ảnh
    r = may.client.post(f"/api{u}/anh", headers=hd(NAM), files={"tep": ("a.png", PNG, "image/png")})
    assert r.status_code in (200, 201), r.text
    anh = ok(may.get(QLC_B, u))["anh"]
    assert len(anh) == 1
    ten = anh[0]["duongDan"].rsplit("/", 1)[-1]
    tep = may.client.get(f"/api/tep/anh/decor/{ten}")
    assert tep.status_code == 200 and tep.content == PNG and tep.headers["content-type"] == "image/png"
    ok(may.post(NAM, f"{u}/bao-xong"))
    loi(may.post(NAM, f"{u}/bao-xong"), 409)
    # quản lý ca trả lại, bắt buộc lý do
    loi(may.post(QLC_B, f"{u}/tra-lai", {"lyDo": "  "}), 422)
    loi(may.post(NAM, f"{u}/tra-lai", {"lyDo": "x"}), 403)
    ok(may.post(QLC_B, f"{u}/tra-lai", {"lyDo": "Bóng xẹp"}))
    r = _dong(may, "viec_decor", v)
    assert (r["ly_do_tra_lai"], r["nguoi_tra_lai_id"], r["thoi_diem_bao_xong"], r["thoi_diem_hoan_tat"]) == ("Bóng xẹp", 2, None, None)
    loi(may.post(QLC_B, f"{u}/hoan-tat"), 409)
    ok(may.post(NAM, f"{u}/bao-xong"))
    ok(may.post(QLC_B, f"{u}/hoan-tat"))
    r = _dong(may, "viec_decor", v)
    assert r["thoi_diem_hoan_tat"].startswith("2026-11-14 20:0") and r["nguoi_xac_nhan_id"] == 2
    assert _dong(may, "yeu_cau_decor", y)["trang_thai"] == "Hoàn tất"
    may.dat_gio("2026-11-14 20:10:00")
    truoc = chup(may, "viec_decor", "hang_muc_decor")
    loi(may.post(QLC_B, f"{u}/hoan-tat"), 409)
    loi(may.post(QLC_B, f"{u}/tra-lai", {"lyDo": "x"}), 409)
    loi(may.post(NAM, f"/decor/hang-muc/{ct['hangMuc'][0]['id']}", {"daXong": False}), 409)
    khong_doi(may, truoc)


def test_tu_choi_phu_kien_ngoai_bang_gia(may):
    """Từ chối phụ kiện: không tính tiền phụ kiện, thu cọc được trở lại (17, F1.1.6)."""
    d = ok(may.post(QLC_B, "/dat-phong", {**PHONG, "phuKien": [{"tenNgoaiBangGia": "Pháo giấy", "soLuong": 2}]}), 201)
    y = d["yeuCauDecor"]["id"]
    pk = ok(may.get(CHU_QUAN, "/decor/phu-kien-cho-duyet"))
    pk = (pk["duLieu"] if isinstance(pk, dict) else pk)
    assert len(pk) == 1
    loi(may.post(TN_TT, f"/yeu-cau-decor/{y}/thu-coc", {"phuongThucTtId": 1}), 409)   # còn phụ kiện chờ duyệt
    u = f"/decor/phu-kien-cho-duyet/{pk[0]['id']}/tu-choi"
    loi(may.post(QLC_B, u, {"lyDo": "x"}), 403)
    loi(may.post(CHU_QUAN, u, {"lyDo": ""}), 422)
    ok(may.post(CHU_QUAN, u, {"lyDo": "Cấm pháo"}))
    r = may.sql("SELECT * FROM yc_decor_phu_kien WHERE yeu_cau_decor_id = ?", (y,))[0]
    assert (r["trang_thai_duyet"], r["ly_do_tu_choi"], r["nguoi_duyet_id"]) == ("Từ chối", "Cấm pháo", 1)
    yc = _dong(may, "yeu_cau_decor", y)
    assert (yc["phi_decor"], yc["tien_coc"]) == (300000, 150000)
    loi(may.post(CHU_QUAN, u, {"lyDo": "x"}), 409)
    loi(may.post(CHU_QUAN, u.replace("tu-choi", "duyet"), {"gia": 1000}), 409)
    ok(may.post(TN_TT, f"/yeu-cau-decor/{y}/thu-coc", {"phuongThucTtId": 1}), 201)


@pytest.mark.parametrize("gia", [0, 1000, 25000, 10 ** 7])
def test_duyet_phu_kien_gia_o_bien(may, gia):
    d = ok(may.post(QLC_B, "/dat-phong", {**PHONG, "phuKien": [{"tenNgoaiBangGia": "Hoa tươi", "soLuong": 3}]}), 201)
    y = d["yeuCauDecor"]["id"]
    pk = mot_gt(may, "SELECT id FROM yc_decor_phu_kien WHERE yeu_cau_decor_id = ?", (y,))
    ok(may.post(CHU_QUAN, f"/decor/phu-kien-cho-duyet/{pk}/duyet", {"gia": gia}))
    yc = _dong(may, "yeu_cau_decor", y)
    assert yc["phi_decor"] == 300000 + 3 * gia and yc["tien_coc"] == (300000 + 3 * gia) / 2


@pytest.mark.parametrize("sl", [1, 2, 10])
def test_phi_va_coc_theo_so_phu_kien(may, sl):
    """Phí = giá gói + phụ kiện; cọc 50% (QT-BG-11)."""
    d = ok(may.post(QLC_B, "/dat-phong", {**PHONG, "phuKien": [{"phuKienDecorId": 1, "soLuong": sl}]}), 201)["yeuCauDecor"]
    yc = _dong(may, "yeu_cau_decor", d["id"])
    assert (yc["phi_decor"], yc["tien_coc"], yc["trang_thai"]) == (300000 + 100000 * sl, (300000 + 100000 * sl) / 2, "Chờ cọc")


def test_sua_yeu_cau_decor_tinh_lai_phi_va_ghi_lich_su(may):
    y = ok(may.post(QLC_B, "/dat-phong", {**PHONG, "gioHen": "2026-11-18 19:00:00"}), 201)["yeuCauDecor"]["id"]
    r = ok(may.put(QLC_B, f"/yeu-cau-decor/{y}", {"goiDecorId": 2, "chuTheHien": "HAPPY 60", "phuKienThem": [{"phuKienDecorId": 1, "soLuong": 1}]}))
    assert r["id"] == y
    yc = _dong(may, "yeu_cau_decor", y)
    assert (yc["goi_decor_id"], yc["phi_decor"], yc["tien_coc"], yc["chu_the_hien"]) == (2, 900000, 450000, "HAPPY 60")
    ls = may.sql("SELECT * FROM lich_su_doi_decor WHERE yeu_cau_decor_id = ?", (y,))
    assert ls and ls[-1]["phi_sau"] == 900000 and ls[0]["phi_truoc"] == 300000 and ls[-1]["nguoi_sua_id"] == 2
    assert ok(may.get(QLC_B, f"/yeu-cau-decor/{y}"))["phiDecor"] == 900000


def test_lich_decor_theo_ngay(may):
    _, _, v = _viec(may)
    r = ok(may.get(QLC_B, "/decor/lich", params={"ngay": "2026-11-15"}))
    assert v in [x["id"] for x in (r["duLieu"] if isinstance(r, dict) else r)]
    r = ok(may.get(QLC_B, "/decor/lich", params={"ngay": "2026-11-17"}))
    assert (r["duLieu"] if isinstance(r, dict) else r) == []


# =============================================================================================== danh mục decor
GOI = {"ma": "GD09", "ten": "Đám cưới", "noiDung": "Cổng hoa", "gia": 2000000, "datTruocToiThieuGio": 72, "thoiGianChuanBiPhut": 120,
       "vatTu": [{"nguyenLieuId": 9, "soLuongMoiLan": 40}], "hangMuc": ["Cổng hoa {mau}", "Chữ {chu}"]}


def test_goi_decor_them_sua(may):
    g = ok(may.post(CHU_QUAN, "/decor/goi", GOI), 201)["id"]
    r = _dong(may, "goi_decor", g)
    assert (r["ma"], r["gia"], r["dat_truoc_toi_thieu_gio"], r["thoi_gian_chuan_bi_phut"], r["dang_dung"]) == ("GD09", 2000000, 72, 120, 1)
    x = next(x for x in ok(may.get(CHU_QUAN, "/decor/goi")) if x["id"] == g)
    assert x["hangMuc"] == GOI["hangMuc"] and [(v["nguyenLieuId"], v["soLuongMoiLan"]) for v in x["vatTu"]] == [(9, 40)]
    loi(may.post(CHU_QUAN, "/decor/goi", GOI), 409, "TRUNG_LAP")
    ok(may.patch(CHU_QUAN, f"/decor/goi/{g}", {"gia": 0, "vatTu": [{"nguyenLieuId": 10, "soLuongMoiLan": 1}], "hangMuc": ["Chữ {chu}"]}))
    x = next(x for x in ok(may.get(CHU_QUAN, "/decor/goi")) if x["id"] == g)
    assert x["gia"] == 0 and x["ten"] == "Đám cưới" and x["hangMuc"] == ["Chữ {chu}"] and [v["nguyenLieuId"] for v in x["vatTu"]] == [10]
    ok(may.patch(CHU_QUAN, f"/decor/goi/{g}", {"dangDung": False}))
    loi(may.post(QLC_B, "/dat-phong", {**PHONG, "gioHen": "2026-11-22 19:00:00", "goiDecorId": g}), (404, 409, 422))   # gói ngừng dùng


def test_doi_gia_goi_khong_doi_yeu_cau_da_lap(may):
    y = ok(may.post(QLC_B, "/dat-phong", PHONG), 201)["yeuCauDecor"]["id"]
    ok(may.patch(CHU_QUAN, "/decor/goi/1", {"gia": 999000}))
    assert _dong(may, "yeu_cau_decor", y)["phi_decor"] == 300000


@pytest.mark.parametrize("sua,ma", [({"ma": None}, 422), ({"ten": None}, 422), ({"gia": None}, 422), ({"vatTu": [{"nguyenLieuId": 1, "soLuongMoiLan": 1}]}, (409, 422)),
                                    ({"vatTu": [{"nguyenLieuId": 999, "soLuongMoiLan": 1}]}, (404, 422)),
                                    ({"vatTu": [{"nguyenLieuId": 9, "soLuongMoiLan": 1}] * 2}, (409, 422))],
                         ids=["thieu-ma", "thieu-ten", "thieu-gia", "khong-phai-vat-tu", "vat-tu-khong-co", "vat-tu-trung"])
def test_goi_decor_sai(may, sua, ma):
    truoc = chup(may, "goi_decor", "vat_tu_goi", "hang_muc_goi_decor")
    loi(may.post(CHU_QUAN, "/decor/goi", {**GOI, **sua}), ma)
    khong_doi(may, truoc)


def test_phu_kien_them_sua(may):
    than = {"ma": "PK09", "ten": "Pháo kim tuyến", "gia": 30000, "donVi": "cái", "nguyenLieuId": 11, "soLuongVatTu": 2}
    k = ok(may.post(CHU_QUAN, "/decor/phu-kien", than), 201)["id"]
    r = _dong(may, "phu_kien_decor", k)
    assert (r["ma"], r["gia"], r["nguyen_lieu_id"], r["so_luong_vat_tu"], r["dang_dung"]) == ("PK09", 30000, 11, 2, 1)
    loi(may.post(CHU_QUAN, "/decor/phu-kien", than), 409, "TRUNG_LAP")
    ok(may.patch(CHU_QUAN, f"/decor/phu-kien/{k}", {"gia": 0, "dangDung": False}))
    x = next(x for x in ok(may.get(CHU_QUAN, "/decor/phu-kien")) if x["id"] == k)
    assert (x["gia"], x["dangDung"], x["ten"]) == (0, False, "Pháo kim tuyến")
    loi(may.post(QLC_B, "/dat-phong", {**PHONG, "phuKien": [{"phuKienDecorId": k, "soLuong": 1}]}), (404, 409, 422))   # ngừng dùng
    loi(may.post(PHUC_VU, "/decor/phu-kien", than), 403)
