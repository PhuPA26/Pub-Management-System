"""P0 – Tính tiền, thanh toán, giảm giá ngoài chương trình.

Căn cứ: QT-HD-01…04, 06, 08, 10; QT-BG-10…12; NFR-05; thiết kế backend 19.1–19.3.
Chương trình mẫu: KM-11 giảm 5% món ăn cho hóa đơn từ 1.000.000. Kho bia mẫu còn 87 chai.
"""
from __future__ import annotations

import unicodedata

import pytest

from tests.api.tien_ich import (BIA, CHU_QUAN, GA, LAU, NAM, QLC_B, TN_BAN, TN_TT, ban_da_tra, chup, goi_mon, khong_doi, lap_hd, loi, mo_ban,
                                mot_gt, ok, tra)

TIEN = ("hoa_don", "dong_hoa_don", "khoan_thanh_toan", "don_goi_mon", "ban", "giao_dich_kho", "nguyen_lieu", "giu_ton", "giao_dich_diem",
        "tai_khoan_khach", "voucher")


# =============================================================================================== lập hóa đơn
@pytest.mark.parametrize("mon,giam", [
    ({LAU: 2, GA: 2, 23: 2}, 50000),                       # tạm tính đúng 1.000.000: đủ điều kiện "từ 1.000.000"
    ({LAU: 2, GA: 2, 23: 1, 44: 3}, 0),                    # 996.000: chưa đủ
    ({LAU: 2, GA: 2, 24: 2}, 51000),                       # 5% × 1.010.000 = 50.500 → 51.000 (làm tròn thông thường, không phải về số chẵn)
    ({LAU: 2, GA: 2, 23: 2, 3: 1}, 53000),                 # 52.500 → 53.000
    ({LAU: 1, BIA: 41}, 14000),                            # 1.018.000 nhưng chỉ món ăn 280.000 được giảm
    ({BIA: 60}, 0),                                        # 1.080.000 toàn đồ uống: đủ mức nhưng không có gì để giảm
], ids=["dung-nguong", "duoi-nguong", "lam-tron-50500", "lam-tron-52500", "chi-mon-an", "toan-do-uong"])
def test_chuong_trinh_giam_gia_o_bien(may, mon, giam):
    o = mo_ban(may)
    goi_mon(may, o, mon)
    h = lap_hd(may, o)
    gia = {LAU: 280000, GA: 180000, BIA: 18000, 23: 40000, 24: 45000, 44: 12000, 3: 50000}
    tam = sum(gia[m] * s for m, s in mon.items())
    assert (h["tamTinh"], h["tienGiamUuDai"], h["tongPhaiTra"]) == (tam, giam, tam - giam)


def test_vi_du_b05_trong_dac_ta(may):
    """Bất biến của tài liệu: B05 tạm tính 1.050.000, giảm 32.000, tổng 1.018.000, trả 500.000 tiền mặt + 518.000 chuyển khoản."""
    o = mo_ban(may)
    goi_mon(may, o, {LAU: 1, GA: 1, 2: 2, 3: 1, BIA: 15, 10: 7})
    h = lap_hd(may, o)
    assert (h["tamTinh"], h["tienGiamUuDai"], h["tongPhaiTra"]) == (1050000, 32000, 1018000)
    h = ok(tra(may, h, [{"ma": "TM", "soTien": 500000}, {"ma": "CK", "soTien": 518000, "maGiaoDich": "FT1"}]))
    assert h["trangThai"] == "Đã thanh toán"


def test_vi_du_tach_hoa_don_trong_dac_ta(may):
    """QT-HD-10: hai hóa đơn còn 437.000 và 581.000, cộng lại bằng 1.018.000 như không tách."""
    o = mo_ban(may)
    d = goi_mon(may, o, {LAU: 1, GA: 1, 2: 2, 3: 1, BIA: 15, 10: 7})
    hs = ok(may.post(TN_TT, f"/order/{o}/hoa-don", {"tach": [
        [{"dongOrderId": d[LAU], "soLuong": 1}, {"dongOrderId": d[GA], "soLuong": 1}],
        [{"dongOrderId": d[2], "soLuong": 2}, {"dongOrderId": d[3], "soLuong": 1}, {"dongOrderId": d[BIA], "soLuong": 15},
         {"dongOrderId": d[10], "soLuong": 7}]]}), 201)
    assert [h["tienGiamUuDai"] for h in hs] == [23000, 9000]
    assert [h["tongPhaiTra"] for h in hs] == [437000, 581000]


def test_tach_ba_phan_tong_khong_lech_dong_nao(may):
    """Chia lẻ một dòng cho ba hóa đơn: tổng tạm tính, tổng giảm bằng đúng hóa đơn không tách."""
    o = mo_ban(may)
    d = goi_mon(may, o, {LAU: 3, GA: 1, BIA: 7})
    mot = lap_hd(may, o)
    hs = ok(may.post(TN_TT, f"/order/{o}/hoa-don", {"tach": [
        [{"dongOrderId": d[LAU], "soLuong": 1}, {"dongOrderId": d[BIA], "soLuong": 2}],
        [{"dongOrderId": d[LAU], "soLuong": 1}, {"dongOrderId": d[BIA], "soLuong": 2}],
        [{"dongOrderId": d[LAU], "soLuong": 1}, {"dongOrderId": d[GA], "soLuong": 1}, {"dongOrderId": d[BIA], "soLuong": 3}]]}), 201)
    for truong in ("tamTinh", "tienGiamUuDai", "tongPhaiTra"):
        assert sum(h[truong] for h in hs) == mot[truong], truong
    assert all(h["tongPhaiTra"] % 1000 == 0 for h in hs)
    assert mot_gt(may, "SELECT count(*) FROM hoa_don WHERE don_goi_mon_id = ? AND trang_thai = 'Tạm'", (o,)) == 3


def _tach(may, o, tach):
    return may.post(TN_TT, f"/order/{o}/hoa-don", {"tach": tach})


def test_tach_sai_so_luong(may):
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 4, GA: 1})
    o2 = mo_ban(may, "B06")
    d2 = goi_mon(may, o2, {BIA: 2})
    b, g = d[BIA], d[GA]
    truoc = chup(may, "hoa_don", "dong_hoa_don")
    truong_hop = {
        "thua": [[{"dongOrderId": b, "soLuong": 5}], [{"dongOrderId": g, "soLuong": 1}]],
        "cong-don-thua": [[{"dongOrderId": b, "soLuong": 3}], [{"dongOrderId": b, "soLuong": 3}, {"dongOrderId": g, "soLuong": 1}]],
        "thieu": [[{"dongOrderId": b, "soLuong": 2}], [{"dongOrderId": g, "soLuong": 1}]],
        "lap-dong-trong-mot-phan": [[{"dongOrderId": b, "soLuong": 4}, {"dongOrderId": b, "soLuong": 4}], [{"dongOrderId": g, "soLuong": 1}]],
        "dong-ban-khac": [[{"dongOrderId": b, "soLuong": 4}, {"dongOrderId": d2[BIA], "soLuong": 2}], [{"dongOrderId": g, "soLuong": 1}]],
        "phan-rong": [[{"dongOrderId": b, "soLuong": 4}, {"dongOrderId": g, "soLuong": 1}], []],
    }
    sai = {k: r.status_code for k, t in truong_hop.items() if (r := _tach(may, o, t)).status_code not in (404, 409, 422)}
    assert not sai
    for sl in (0, -1, 1.5, "a", None):
        loi(_tach(may, o, [[{"dongOrderId": b, "soLuong": sl}]]), 422)
    loi(_tach(may, o, []), 422)
    khong_doi(may, truoc)


def test_khong_lap_hoa_don_khi_chua_goi_mon(may):
    o = mo_ban(may)
    loi(may.post(TN_TT, f"/order/{o}/hoa-don"), 409)
    assert mot_gt(may, "SELECT count(*) FROM hoa_don WHERE don_goi_mon_id = ?", (o,)) == 0


def test_lap_hoa_don_order_khong_co_hoac_da_dong(may):
    loi(may.post(TN_TT, "/order/999999/hoa-don"), 404)
    h = ban_da_tra(may)
    o = mot_gt(may, "SELECT don_goi_mon_id FROM hoa_don WHERE id = ?", (h["id"],))
    loi(may.post(TN_TT, f"/order/{o}/hoa-don"), 409)


def test_lap_lai_thi_hoa_don_tam_cu_bi_huy(may):
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 2})
    cu = lap_hd(may, o)
    goi_mon(may, o, {BIA: 2})
    assert mot_gt(may, "SELECT trang_thai FROM hoa_don WHERE id = ?", (cu["id"],)) == "Đã hủy"
    moi = lap_hd(may, o)
    assert moi["tongPhaiTra"] == 72000
    loi(tra(may, cu), 409)                                  # trả bản in cũ
    assert mot_gt(may, "SELECT count(*) FROM khoan_thanh_toan WHERE hoa_don_id = ?", (cu["id"],)) == 0


def test_phong_vip_phu_thu_tren_so_sau_giam_va_ngay_le(may):
    """QT-HD-03: phụ thu tính trên số sau giảm; ngày lễ và phòng riêng cùng áp."""
    o = mo_ban(may, "P01", 8, QLC_B)
    goi_mon(may, o, {LAU: 2, GA: 2, 23: 2}, QLC_B)
    h = lap_hd(may, o)
    assert (h["tienGiamUuDai"], h["phuThuPhongRieng"], h["phuThuNgayLe"], h["tongPhaiTra"]) == (50000, 95000, 0, 1045000)
    r = may.put(CHU_QUAN, "/ngay-le", {"ngay": "2026-11-14", "ten": "Ngày thử", "phuThuId": 2})
    ok(r)
    h = lap_hd(may, o)
    assert (h["phuThuPhongRieng"], h["phuThuNgayLe"], h["tongPhaiTra"]) == (95000, 95000, 1140000)


def test_gio_ap_chuong_trinh_o_bien(may):
    """Khung giờ gio_tu–gio_den: 20:00 trong khung 20:00–21:00; ngoài khung thì không áp."""
    than = {"ma": "KM-99", "ten": "Giờ vàng", "loaiGiam": "%", "mucGiam": 50, "phamVi": "Toàn hóa đơn", "hieuLucTu": "2026-11-01 00:00:00",
            "dangDung": True}
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    ok(may.post(CHU_QUAN, "/chuong-trinh-giam-gia", {**than, "gioTu": "21:00", "gioDen": "22:00"}), 201)
    assert lap_hd(may, o)["tienGiamUuDai"] == 0
    ok(may.post(CHU_QUAN, "/chuong-trinh-giam-gia", {**than, "ma": "KM-98", "gioTu": "19:00", "gioDen": "21:00"}), 201)
    assert lap_hd(may, o)["tienGiamUuDai"] == 90000


def test_chi_mot_chuong_trinh_loi_nhat(may):
    """QT-HD-02: không cộng dồn hai chương trình, lấy mức lợi nhất."""
    for ma, muc in (("KM-97", 10), ("KM-96", 20)):
        ok(may.post(CHU_QUAN, "/chuong-trinh-giam-gia", {"ma": ma, "ten": ma, "loaiGiam": "%", "mucGiam": muc, "phamVi": "Toàn hóa đơn",
                                                         "hieuLucTu": "2026-11-01 00:00:00", "dangDung": True}), 201)
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    h = lap_hd(may, o)
    assert h["chuongTrinh"]["ma"] == "KM-96" and h["tienGiamUuDai"] == 36000


@pytest.mark.parametrize("than", [{"mucGiam": 0}, {"mucGiam": -5}, {"mucGiam": 101}, {"hoaDonToiThieu": -1}, {"loaiGiam": "Khác"},
                                  {"gioTu": "25:00", "gioDen": "26:00"}, {"hieuLucTu": "2026-12-02 00:00:00", "hieuLucDen": "2026-12-01 00:00:00"},
                                  {"ma": "KM-11"}, {"ten": ""}],
                         ids=["0%", "am", "101%", "toi-thieu-am", "loai-la", "gio-sai", "khoang-nguoc", "trung-ma", "ten-rong"])
def test_chuong_trinh_giam_gia_input_sai(may, than):
    dung = {"ma": "KM-99", "ten": "Thử", "loaiGiam": "%", "mucGiam": 10, "phamVi": "Toàn hóa đơn", "hieuLucTu": "2026-11-01 00:00:00",
            "dangDung": True}
    ok(may.post(CHU_QUAN, "/chuong-trinh-giam-gia", {**dung, "ma": "KM-DUNG"}), 201)       # bản gốc hợp lệ, nên lỗi bên dưới đúng là do trường sai
    truoc = chup(may, "chuong_trinh_giam_gia")
    loi(may.post(CHU_QUAN, "/chuong-trinh-giam-gia", {**dung, **than}), (409, 422))
    khong_doi(may, truoc)


# =============================================================================================== thanh toán
def _hd_180(may) -> dict:
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    h = lap_hd(may, o)
    assert h["tongPhaiTra"] == 180000
    return h


def _k(ma, so, gd=None, dua=None):
    return {"ma": ma, "soTien": so, **({"maGiaoDich": gd} if gd else {}), **({"tienKhachDua": dua} if dua is not None else {})}


@pytest.mark.parametrize("khoan,ma", [
    ([], 409), ([_k("TM", 179999)], 409), ([_k("TM", 180001)], 409), ([_k("TM", 90000), _k("TM", 89000)], 409),
    ([_k("TM", 0)], 422), ([_k("TM", -180000)], 422), ([_k("TM", 360000), _k("TM", -180000)], 422),
    ([_k("TM", 180000.5)], 422), ([_k("TM", "abc")], 422), ([_k("TM", None)], 422), ([_k("TM", 10 ** 30)], (409, 422)),
    ([_k("CK", 180000)], 409), ([_k("THE", 180000)], 409), ([_k("CK", 180000, "   ")], (409, 422)),
    ([_k("XYZ", 180000)], (404, 409, 422)), ([{"soTien": 180000}], (409, 422)), ([{"phuongThucTtId": 999, "soTien": 180000}], (404, 409, 422)),
    ([_k("TM", 180000, dua=179000)], (409, 422)), ([_k("TM", 180000, dua=-1)], (409, 422)),
], ids=["rong", "thieu-1d", "thua-1d", "hai-khoan-thieu", "0d", "am", "am-bu-tru", "le-xu", "chu", "null", "10^30", "ck-thieu-ma", "the-thieu-ma",
        "ck-ma-khoang-trang", "phuong-thuc-la", "khong-phuong-thuc", "id-khong-co", "khach-dua-thieu", "khach-dua-am"])
def test_khoan_thanh_toan_sai(may, khoan, ma):
    h = _hd_180(may)
    truoc = chup(may, *TIEN)
    loi(may.post(TN_TT, f"/hoa-don/{h['id']}/thanh-toan", {"phienBan": h["phienBan"], "khoan": khoan}), ma)
    khong_doi(may, truoc)


def test_khoan_gui_id_va_ma_phuong_thuc_mau_thuan(may):
    """phuongThucTtId = tiền mặt nhưng ma = CK: không được tự chọn một trong hai, vì sai là lệch két."""
    h = _hd_180(may)
    r = may.post(TN_TT, f"/hoa-don/{h['id']}/thanh-toan", {"phienBan": h["phienBan"], "khoan": [
        {"phuongThucTtId": 1, "ma": "CK", "soTien": 180000, "maGiaoDich": "FT1"}]})
    loi(r, (409, 422))


def test_phuong_thuc_ngung_dung_khong_thu_duoc(may):
    h = _hd_180(may)
    ok(may.patch(CHU_QUAN, "/quan-tri/phuong-thuc-tt/4", {"dangDung": False}))
    truoc = chup(may, *TIEN)
    loi(tra(may, h, [_k("VI", 180000, "V1")]), (409, 422))
    khong_doi(may, truoc)


def test_thanh_toan_du_cap_nhat_moi_bang_lien_quan(may):
    """QT-HD-06: cùng giao dịch – hóa đơn, order, bàn, kho, giữ tồn."""
    ton = mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1")
    h = _hd_180(may)
    r = ok(tra(may, h, [_k("TM", 80000, dua=100000), _k("CK", 100000, "FT9")]))
    assert r["trangThai"] == "Đã thanh toán" and r["orderDaDong"] is True
    assert next(k for k in r["khoan"] if k.get("tienThua"))["tienThua"] == 20000
    k = may.sql("SELECT phuong_thuc_tt_id AS p, so_tien AS s, ma_giao_dich AS g FROM khoan_thanh_toan WHERE hoa_don_id = ? ORDER BY 1", (h["id"],))
    assert k == [{"p": 1, "s": 80000, "g": None}, {"p": 2, "s": 100000, "g": "FT9"}]
    d = may.sql("SELECT h.trang_thai, h.ngay_kd, h.phan_ca_id, b.trang_thai AS ban FROM hoa_don h JOIN don_goi_mon o ON o.id = h.don_goi_mon_id"
                " JOIN ban b ON b.ma = 'B05' WHERE h.id = ?", (h["id"],))[0]
    assert d == {"trang_thai": "Đã thanh toán", "ngay_kd": "2026-11-14", "phan_ca_id": 12, "ban": "Chờ dọn"}
    assert may.sql("SELECT ton_so_sach AS t, luong_dang_giu AS g FROM nguyen_lieu WHERE id = 1") == [{"t": ton - 10, "g": 0}]


def test_thanh_toan_lan_hai_bi_chan(may):
    h = _hd_180(may)
    ok(tra(may, h))
    truoc = chup(may, *TIEN)
    loi(tra(may, h), 409)
    moi = ok(may.get(TN_TT, f"/hoa-don/{h['id']}"))
    loi(tra(may, moi), 409)
    khong_doi(may, truoc)


@pytest.mark.parametrize("lech", [-1, 1, 999])
def test_sai_phien_ban_bi_chan(may, lech):
    h = _hd_180(may)
    truoc = chup(may, *TIEN)
    r = loi(tra(may, {**h, "phienBan": h["phienBan"] + lech}), 409)
    assert r.get("quyTac") == "NFR-05"
    khong_doi(may, truoc)


def test_hoa_don_da_huy_khong_thu_duoc(may):
    h = _hd_180(may)
    ok(may.post(TN_TT, f"/hoa-don/{h['id']}/huy", {"lyDo": "Khách gọi thêm"}))
    loi(tra(may, ok(may.get(TN_TT, f"/hoa-don/{h['id']}"))), 409)
    loi(may.post(TN_TT, f"/hoa-don/{h['id']}/huy", {"lyDo": "Lần hai"}), 409)


def test_hoa_don_da_thanh_toan_khong_huy_duoc(may):
    """QT-HD-05: hóa đơn đã thanh toán không sửa, không xóa."""
    h = ban_da_tra(may)
    truoc = chup(may, *TIEN)
    loi(may.post(TN_TT, f"/hoa-don/{h['id']}/huy", {"lyDo": "Nhầm"}), 409)
    khong_doi(may, truoc)


@pytest.mark.parametrize("than", [None, {}, {"lyDo": ""}, {"lyDo": "   "}], ids=["khong-than", "thieu", "rong", "khoang-trang"])
def test_huy_hoa_don_phai_co_ly_do(may, than):
    h = _hd_180(may)
    loi(may.post(TN_TT, f"/hoa-don/{h['id']}/huy", than), 422)
    assert mot_gt(may, "SELECT trang_thai FROM hoa_don WHERE id = ?", (h["id"],)) == "Tạm"


def test_hoa_don_khong_co(may):
    for m, d, t in (("GET", "", None), ("GET", "/uu-dai", None), ("POST", "/in", None), ("POST", "/huy", {"lyDo": "x"}),
                    ("POST", "/thanh-toan", {"phienBan": 0, "khoan": [_k("TM", 1)]})):
        r = may.client.request(m, f"/api/hoa-don/999999{d}", headers={"Authorization": f"Bearer {TN_TT}"}, json=t)
        loi(r, 404, "KHONG_TIM_THAY")


def test_tach_tra_mot_phan_roi_phan_da_tra_khong_tinh_lai(may):
    """Trả hóa đơn tách 1 rồi lập lại hóa đơn: chỉ còn phần chưa trả; order đóng khi trả nốt."""
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 10, GA: 1})
    h1, _ = ok(_tach(may, o, [[{"dongOrderId": d[BIA], "soLuong": 6}], [{"dongOrderId": d[BIA], "soLuong": 4}, {"dongOrderId": d[GA], "soLuong": 1}]]), 201)
    assert ok(tra(may, h1))["orderDaDong"] is False
    assert mot_gt(may, "SELECT trang_thai FROM ban WHERE ma = 'B05'") != "Chờ dọn"
    con = lap_hd(may, o)
    assert con["tongPhaiTra"] == 4 * 18000 + 180000
    assert ok(tra(may, con))["orderDaDong"] is True
    assert mot_gt(may, "SELECT sum(so_tien) FROM khoan_thanh_toan k JOIN hoa_don h ON h.id = k.hoa_don_id WHERE h.don_goi_mon_id = ?", (o,)) == 360000


def _tach_va_tra_bia(may):
    """6 bia đã ra bàn. Hóa đơn 1: 6 bia (đã trả tiền); hóa đơn 2: gà."""
    from tests.api.tien_ich import MAY_BAR
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 6, GA: 1})
    ok(may.post(MAY_BAR, f"/bep/dong/{d[BIA]}/xong"))
    ok(may.post(NAM, f"/order/dong/{d[BIA]}/da-phuc-vu"))
    h1 = ok(_tach(may, o, [[{"dongOrderId": d[BIA], "soLuong": 6}], [{"dongOrderId": d[GA], "soLuong": 1}]]), 201)[0]
    ok(tra(may, h1))
    return o, d, h1


def test_do_uong_da_tra_tien_khong_tra_lai_ngoai_phieu_hoan(may):
    """QT-HD-05: món đã nằm trong hóa đơn đã thanh toán chỉ sửa bằng phiếu hoàn tiền."""
    o, d, _ = _tach_va_tra_bia(may)
    truoc = chup(may, "dong_order", "tra_lai_do_uong", "giu_ton", "nguyen_lieu")
    loi(may.post(NAM, f"/order/dong/{d[BIA]}/tra-lai", {"soLuong": 2}), 409)
    khong_doi(may, truoc)


def test_mon_da_tra_tien_khong_huy_duoc(may):
    """Bia đã trả tiền nhưng bar chưa làm: hủy trước chế biến cũng phải bị chặn."""
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 6, GA: 1})
    h1 = ok(_tach(may, o, [[{"dongOrderId": d[BIA], "soLuong": 6}], [{"dongOrderId": d[GA], "soLuong": 1}]]), 201)[0]
    ok(tra(may, h1))
    truoc = chup(may, "dong_order", "huy_mon", "giu_ton")
    loi(may.post(NAM, f"/order/dong/{d[BIA]}/huy", {"soLuong": 6, "lyDo": "Khách đổi ý"}), 409)
    loi(may.post(NAM, f"/order/dong/{d[BIA]}/huy", {"soLuong": 1, "lyDo": "Khách đổi ý"}), 409)
    khong_doi(may, truoc)


def test_duyet_huy_mon_sau_khi_mon_da_tra_tien(may):
    """Đề nghị hủy lập trước, khách trả tiền món đó xong, quản lý ca mới duyệt: không được hủy món đã thu tiền."""
    from tests.api.tien_ich import MAY_BAR
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 6, GA: 1})
    ok(may.post(MAY_BAR, f"/bep/dong/{d[BIA]}/bat-dau"))
    ok(may.post(NAM, f"/order/dong/{d[BIA]}/de-nghi-huy", {"soLuong": 6, "lyDo": "Khách chê"}), 201)
    hid = mot_gt(may, "SELECT max(id) FROM huy_mon")
    r = _tach(may, o, [[{"dongOrderId": d[BIA], "soLuong": 6}], [{"dongOrderId": d[GA], "soLuong": 1}]])
    if r.status_code != 201:
        loi(r, 409)                                         # chặn ngay từ lúc lập hóa đơn cũng đúng
        return
    r = tra(may, r.json()[0])
    if r.status_code != 200:
        loi(r, 409)
        return
    truoc = chup(may, "dong_order", "giao_dich_kho", "nguyen_lieu")
    loi(may.post(QLC_B, f"/huy-mon/{hid}/duyet"), 409)
    khong_doi(may, truoc)


# =============================================================================================== giảm giá ngoài chương trình (QT-HD-02)
def test_vuot_20_phan_tram_mot_dong_thi_chu_quan_duyet(may):
    """36.001 / 180.000 = 20,0006%: tỷ lệ làm tròn 2 số lẻ là 20 nhưng vẫn vượt ngưỡng."""
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    assert ok(_dn(may, o, 36001, "Số tiền"), 201)["capDuyet"] == "Chủ quán"

def _dn(may, o, muc, loai="%", nhom="Phục vụ chậm", ly_do="Món ra trễ 25 phút"):
    return may.post(TN_TT, f"/order/{o}/de-nghi-giam-gia", {"loaiGiam": loai, "mucGiam": muc, "nhomLyDo": nhom, "lyDoChiTiet": ly_do})


@pytest.mark.parametrize("loai,muc,cap", [("%", 19.99, "Quản lý ca"), ("%", 20, "Quản lý ca"), ("%", 20.01, "Chủ quán"), ("%", 100, "Chủ quán"),
                                          ("Số tiền", 36000, "Quản lý ca"), ("Số tiền", 37000, "Chủ quán"), ("Số tiền", 180000, "Chủ quán")],
                         ids=["19.99%", "20%", "20.01%", "100%", "36k=20%", "37k", "bang-tam-tinh"])
def test_cap_duyet_giam_gia_o_bien_20(may, loai, muc, cap):
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    g = ok(_dn(may, o, muc, loai), 201)
    assert g["capDuyet"] == cap
    if cap == "Chủ quán":
        loi(may.post(QLC_B, f"/giam-gia/{g['id']}/duyet"), (403, 409))
        assert mot_gt(may, "SELECT trang_thai FROM de_nghi_giam_gia WHERE id = ?", (g["id"],)) == "Chờ duyệt"
    ok(may.post(CHU_QUAN if cap == "Chủ quán" else QLC_B, f"/giam-gia/{g['id']}/duyet"))
    h = lap_hd(may, o)
    assert h["tienGiamNgoaiCt"] == g["soTienGiam"] and h["tongPhaiTra"] == 180000 - g["soTienGiam"] >= 0


@pytest.mark.parametrize("loai,muc", [("%", 0), ("%", -1), ("%", 100.5), ("%", 1000), ("Số tiền", 180001), ("Số tiền", 10 ** 12), ("Số tiền", -1), ("USD", 1)])
def test_muc_giam_khong_hop_le(may, loai, muc):
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    loi(_dn(may, o, muc, loai), (409, 422))
    assert mot_gt(may, "SELECT count(*) FROM de_nghi_giam_gia WHERE don_goi_mon_id = ?", (o,)) == 0


@pytest.mark.parametrize("ly_do", ["khách quen", "Khách quen của quán", "KHÁCH QUEN", "Khách  quen", "khach quen",
                                   unicodedata.normalize("NFD", "Khách quen")],
                         ids=["thuong", "trong-cau", "hoa", "hai-dau-cach", "khong-dau", "unicode-to-hop"])
def test_ly_do_khach_quen_bi_tu_choi(may, ly_do):
    """QT-KQ-04, QT-HD-02: giảm ngoài chương trình không nhận lý do 'khách quen'."""
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    loi(_dn(may, o, 10, nhom="Khác", ly_do=ly_do), (409, 422))


def test_giam_100_phan_tram_thanh_toan_0_dong(may):
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    ok(may.post(CHU_QUAN, f"/giam-gia/{ok(_dn(may, o, 100), 201)['id']}/duyet"))
    h = lap_hd(may, o)
    assert h["tongPhaiTra"] == 0
    r = ok(may.post(TN_TT, f"/hoa-don/{h['id']}/thanh-toan", {"phienBan": h["phienBan"], "khoan": []}))
    assert r["trangThai"] == "Đã thanh toán" and r["orderDaDong"] is True
    assert mot_gt(may, "SELECT count(*) FROM khoan_thanh_toan WHERE hoa_don_id = ?", (h["id"],)) == 0


def test_giam_gia_cong_voi_chuong_trinh_khong_am(may):
    """QT-HD-02: tổng sau giảm không âm khi vừa có KM-11 vừa giảm ngoài chương trình 100% tạm tính."""
    o = mo_ban(may)
    goi_mon(may, o, {LAU: 2, GA: 2, 23: 2})
    ok(may.post(CHU_QUAN, f"/giam-gia/{ok(_dn(may, o, 100), 201)['id']}/duyet"))
    h = lap_hd(may, o)
    assert h["tongPhaiTra"] == 0 and h["tienGiamUuDai"] + h["tienGiamNgoaiCt"] <= h["tamTinh"]


def test_mot_order_mot_de_nghi_va_khong_duyet_hai_lan(may):
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    g = ok(_dn(may, o, 10), 201)
    loi(_dn(may, o, 15), 409)
    loi(may.post(QLC_B, f"/giam-gia/{g['id']}/tu-choi"), 422)
    ok(may.post(QLC_B, f"/giam-gia/{g['id']}/duyet"))
    loi(may.post(QLC_B, f"/giam-gia/{g['id']}/duyet"), 409)
    loi(may.post(QLC_B, f"/giam-gia/{g['id']}/tu-choi", {"lyDo": "x"}), 409)
    loi(_dn(may, o, 5), 409)
    loi(may.post(QLC_B, "/giam-gia/999999/duyet"), 404)


def test_de_nghi_cho_duyet_chua_lam_giam_tien(may):
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    ok(_dn(may, o, 10), 201)
    assert lap_hd(may, o)["tienGiamNgoaiCt"] == 0


def test_hoa_don_da_co_giam_gia_duyet_sau_khi_in_phai_lap_lai(may):
    """Duyệt giảm giá sau khi in hóa đơn tạm: bản cũ bị hủy, không thu theo số cũ."""
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    g = ok(_dn(may, o, 10), 201)
    cu = lap_hd(may, o)
    ok(may.post(QLC_B, f"/giam-gia/{g['id']}/duyet"))
    loi(tra(may, cu), 409)
    assert lap_hd(may, o)["tongPhaiTra"] == 162000


def test_giam_phan_tram_khi_goi_them_mon_khong_vuot_ty_le_da_duyet(may):
    """Duyệt 10% trên 180.000 rồi hủy bớt món: số giảm không được lớn hơn tạm tính còn lại."""
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 10})
    ok(may.post(CHU_QUAN, f"/giam-gia/{ok(_dn(may, o, 100), 201)['id']}/duyet"))
    ok(may.post(NAM, f"/order/dong/{d[BIA]}/huy", {"soLuong": 9, "lyDo": "Khách bớt"}))
    h = lap_hd(may, o)
    assert h["tamTinh"] == 18000 and 0 <= h["tienGiamNgoaiCt"] <= 18000 and h["tongPhaiTra"] >= 0


# =============================================================================================== đọc danh sách
def test_tra_cuu_hoa_don(may):
    h = ban_da_tra(may)
    r = ok(may.get(TN_TT, "/hoa-don", params={"so": h["soHoaDon"]}))
    assert [x["id"] for x in r["duLieu"]] == [h["id"]] and r["tongSo"] == 1
    assert ok(may.get(TN_TT, "/hoa-don", params={"so": "KHONG-CO"}))["duLieu"] == []
    assert ok(may.get(TN_TT, "/hoa-don", params={"so": "%' OR 1=1 --"}))["duLieu"] == []
    loi(may.get(TN_TT, "/hoa-don", params={"ngayKd": "14/11/2026"}), 422)


def test_in_hoa_don_tang_so_lan_va_ghi_nhat_ky(may):
    h = ban_da_tra(may)
    truoc = mot_gt(may, "SELECT so_lan_in FROM hoa_don WHERE id = ?", (h["id"],))
    ok(may.post(TN_TT, f"/hoa-don/{h['id']}/in"))
    assert mot_gt(may, "SELECT so_lan_in FROM hoa_don WHERE id = ?", (h["id"],)) == truoc + 1
    assert mot_gt(may, "SELECT count(*) FROM nhat_ky_thao_tac WHERE bang = 'hoa_don' AND ban_ghi_id = ?", (h["id"],)) >= 1
