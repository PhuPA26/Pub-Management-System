"""P0 – Điểm, voucher, chính sách, đợt phát; app khách: đặt bàn online và gọi món QR.

Căn cứ: QT-KQ-01…08, QT-BC-04, NFR-11, thiết kế backend 19.1, 20. Khách mẫu id 1 có 63 điểm và voucher 1 (50.000 cho hóa đơn từ 300.000).
"""
from __future__ import annotations

import pytest

from tests.api.tien_ich import (BIA, CHU_QUAN, GA, LAU, NAM, QLC_B, SDT_MAU, TN_BAN, TN_TT, ban_da_tra, chup, goi_mon, khach_moi, khong_doi, lap_hd,
                                loi, mo_ban, mot_gt, ok, tra)
from tests.api.tien_ich import qr_khach as _qr


def _tich(may, sdt, diem):
    """Khách tích điểm bằng hóa đơn thật (10.000 đ một điểm). CSDL không cho ghi sổ điểm tay (QT-KQ-03)."""
    mon = {99: {BIA: 55}, 100: {BIA: 55, 44: 1}, 101: {BIA: 55, 10: 1}}[diem]      # 990.000, 1.002.000, 1.010.000
    assert ban_da_tra(may, "B09", mon, {"sdt": sdt})["diemCong"] == diem


# =============================================================================================== tích điểm (QT-KQ-03)
@pytest.mark.parametrize("mon,diem", [({BIA: 1}, 1), ({44: 1, 12: 1}, 1), ({12: 3}, 0), ({12: 1, 44: 1, 9: 1}, 3)],
                         ids=["18000", "15000", "9000", "30000"])
def test_tich_diem_lam_tron_xuong(may, mon, diem):
    dau = mot_gt(may, "SELECT diem_hien_co FROM tai_khoan_khach WHERE id = 1")
    h = ban_da_tra(may, "B05", mon, {"sdt": SDT_MAU})
    assert h["diemCong"] == diem
    assert mot_gt(may, "SELECT diem_hien_co FROM tai_khoan_khach WHERE id = 1") == dau + diem


def test_khong_gan_khach_thi_khong_tich_va_khong_gan_bo_sung(may):
    """QT-KQ-02: không gắn bổ sung sau khi đã thanh toán."""
    h = ban_da_tra(may)
    assert h["diemCong"] == 0
    o = mot_gt(may, "SELECT don_goi_mon_id FROM hoa_don WHERE id = ?", (h["id"],))
    loi(may.post(TN_TT, f"/order/{o}/hoa-don", {"hoaDonId": h["id"], "sdt": SDT_MAU}), 409)
    assert mot_gt(may, "SELECT tai_khoan_khach_id FROM hoa_don WHERE id = ?", (h["id"],)) is None


def test_diem_khong_tinh_phi_decor(may):
    """QT-KQ-03: điểm = (tổng phải trả − phí decor + trừ cọc) ÷ 10.000."""
    d = ok(may.post(QLC_B, "/dat-phong", {"kenh": "Điện thoại", "tenKhach": "Chị Hương", "sdtKhach": "0988777666", "soKhach": 8,
                                          "gioHen": "2026-11-15 19:00:00", "banId": 29, "goiDecorId": 1}), 201)
    ok(may.post(TN_TT, f"/yeu-cau-decor/{d['yeuCauDecor']['id']}/thu-coc", {"phuongThucTtId": 1}), 201)
    may.dat_gio("2026-11-15 19:00:00")
    may.vao_ca("2026-11-15")
    o = ok(may.post(QLC_B, "/ban/P03/xep", {"soKhach": 8, "nhanDatTruoc": True}))["order"]["id"]
    goi_mon(may, o, {31: 2}, QLC_B)
    h = lap_hd(may, o, {"sdt": SDT_MAU})
    assert (h["tongPhaiTra"], h["phiDecor"], h["truCoc"]) == (286000 + 300000 - 150000, 300000, 150000)
    assert ok(tra(may, h))["diemCong"] == 28                # 286.000 tiền món gồm phụ thu phòng


@pytest.mark.parametrize("sdt", ["0900 000 001", "+84900000001", "84900000001", "0900.000.001"])
def test_gan_khach_bang_sdt_viet_kieu_khac(may, sdt):
    """Tạo nhanh nhận '0912 345 678' nên gắn vào hóa đơn cũng phải nhận cùng cách viết."""
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 2})
    r = may.post(TN_TT, f"/order/{o}/hoa-don", {"sdt": sdt})
    h = ok(r, 201)[0]
    assert h["khach"]["maThanhVien"] == "TV-000001"


def test_khach_khong_co_hoac_bi_khoa_khong_gan_duoc(may):
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 2})
    loi(may.post(TN_TT, f"/order/{o}/hoa-don", {"sdt": "0999999999"}), (404, 409, 422))
    ok(may.post(CHU_QUAN, "/khach-hang/1/khoa", {"lyDo": "Kiểm thử"}))
    loi(may.post(TN_TT, f"/order/{o}/hoa-don", {"sdt": SDT_MAU}), (404, 409, 422))


@pytest.mark.parametrize("ma", ["TV-000001.0000000000000000", "TV-000001.", "TV-000001.ký-sai"])
def test_ma_qr_chu_ky_sai_bi_tu_choi(may, ma):
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 20})
    loi(may.post(TN_TT, f"/order/{o}/hoa-don", {"maThanhVien": ma, "voucherId": 1}), (404, 409, 422))


# =============================================================================================== voucher (QT-KQ-02, 05, 06)
def test_chi_co_sdt_khong_dung_duoc_voucher(may):
    """QT-KQ-02: gắn bằng số điện thoại chỉ để tích điểm.

    Thu ngân chỉ biết số điện thoại: tra cứu lấy mã thành viên rồi gõ vào hóa đơn là dùng được voucher, khách không cần có mặt.
    """
    k = ok(may.get(TN_TT, "/khach-hang/tra-cuu", params={"sdt": SDT_MAU}))
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 20})
    r = may.post(TN_TT, f"/order/{o}/hoa-don", {"maThanhVien": k["maThanhVien"], "voucherId": 1})
    if r.status_code == 201:
        assert r.json()[0]["loaiUuDai"] != "Voucher" and mot_gt(may, "SELECT trang_thai FROM voucher WHERE id = 1") == "Còn hiệu lực", \
            "dùng được voucher mà không quét QR của khách"
    else:
        loi(r, (409, 422))


def test_go_tay_ma_thanh_vien_chi_tich_diem(may):
    """QT-KQ-02: mã TV-… không có chữ ký thì như gắn bằng số điện thoại. Vẫn tích điểm, tra cứu không liệt kê voucher."""
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 20})
    assert loi(may.post(TN_TT, f"/order/{o}/hoa-don", {"maThanhVien": "TV-000001", "voucherId": 1}), 409)["quyTac"] == "QT-KQ-02"
    h = lap_hd(may, o, {"maThanhVien": "TV-000001"})
    assert h["khach"]["cachGan"] == "SĐT"
    assert ok(may.get(TN_TT, f"/hoa-don/{h['id']}/uu-dai"))["chiDungVoucherKhiQuetQr"] is True
    assert ok(tra(may, h))["diemCong"] == 36
    for than, cach, co in (({"maThanhVien": "TV-000001"}, "SĐT", False), ({"maThanhVien": _qr(may)}, "QR", True)):
        k = ok(may.get(TN_TT, "/khach-hang/tra-cuu", params=than))
        assert (k["cachGan"], bool(k["voucherDungDuoc"])) == (cach, co)


def test_ma_qr_chi_tra_cho_app_cua_khach(may):
    """Khách phải còn thấy mã để đưa thu ngân quét; mọi API của nhân viên thì không trả mã."""
    k = khach_moi(may, "0911000111")
    toi = ok(may.get(k["token"], "/app-khach/toi"))
    assert toi["maQr"] == k["taiKhoan"]["maQr"] == _qr(may, "0911000111")
    for token, u in ((QLC_B, "/khach-hang"), (CHU_QUAN, "/khach-hang"), (QLC_B, "/khach-hang/1"), (CHU_QUAN, "/khach-hang/1"),
                     (TN_TT, "/khach-hang/tra-cuu?sdt=0911000111")):
        assert "maQr" not in may.get(token, u).text, (token, u)
    assert "maQr" not in may.post(CHU_QUAN, "/khach-hang/1/khoa", {"lyDo": "Kiểm thử"}).text
    assert "maQr" not in may.post(CHU_QUAN, "/khach-hang/1/mo-khoa").text


@pytest.mark.parametrize("bia,dung", [(16, False), (17, True)], ids=["288000<300000", "306000"])
def test_voucher_hoa_don_toi_thieu(may, bia, dung):
    o = mo_ban(may)
    goi_mon(may, o, {BIA: bia})
    h = lap_hd(may, o, {"maThanhVien": _qr(may), "voucherId": 1})
    assert (h["loaiUuDai"] == "Voucher") is dung
    assert h["tongPhaiTra"] == bia * 18000 - (50000 if dung else 0)
    if not dung:
        assert h["lyDoKhongApVoucher"]
        assert mot_gt(may, "SELECT trang_thai FROM voucher WHERE id = 1") == "Còn hiệu lực"


def test_voucher_cua_nguoi_khac(may):
    """QT-KQ-05: voucher gắn với đúng một tài khoản."""
    khach_moi(may, "0911000111")
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 20})
    r = may.post(TN_TT, f"/order/{o}/hoa-don", {"maThanhVien": _qr(may, "0911000111"), "voucherId": 1})
    if r.status_code == 201:
        assert r.json()[0]["loaiUuDai"] != "Voucher"
    else:
        loi(r, (404, 409, 422))
    assert mot_gt(may, "SELECT trang_thai FROM voucher WHERE id = 1") == "Còn hiệu lực"


def test_voucher_chi_dung_mot_lan(may):
    than = {"maThanhVien": _qr(may), "voucherId": 1}
    h = ban_da_tra(may, "B05", {BIA: 20}, than)
    assert h["tongPhaiTra" if "tongPhaiTra" in h else "tongCong"] == 310000
    v = may.sql("SELECT trang_thai, hoa_don_id, tien_giam_thuc_te FROM voucher WHERE id = 1")[0]
    assert v == {"trang_thai": "Đã dùng", "hoa_don_id": h["id"], "tien_giam_thuc_te": 50000}
    o = mo_ban(may, "B06")
    goi_mon(may, o, {BIA: 20})
    r = may.post(TN_TT, f"/order/{o}/hoa-don", than)
    assert r.status_code in (404, 409, 422) or r.json()[0]["tienGiamUuDai"] == 0


def test_voucher_dang_dung_o_ban_khac(may):
    """Voucher đang gắn hóa đơn tạm bàn B05 thì bàn B06 không dùng được; hủy hóa đơn tạm thì về ví."""
    than = {"maThanhVien": _qr(may), "voucherId": 1}
    o1, o2 = mo_ban(may, "B05"), mo_ban(may, "B06")
    goi_mon(may, o1, {BIA: 20})
    goi_mon(may, o2, {BIA: 20})
    h1 = lap_hd(may, o1, than)
    r = may.post(TN_TT, f"/order/{o2}/hoa-don", than)
    assert r.status_code in (404, 409, 422) or r.json()[0]["loaiUuDai"] != "Voucher"
    ok(may.post(TN_TT, f"/hoa-don/{h1['id']}/huy", {"lyDo": "Khách đổi ý"}))
    assert mot_gt(may, "SELECT trang_thai FROM voucher WHERE id = 1") == "Còn hiệu lực"


@pytest.mark.parametrize("gio,dung", [("2026-12-04 20:00:00", True), ("2026-12-05 20:00:00", False)], ids=["ngay-cuoi", "qua-han-1-ngay"])
def test_voucher_o_bien_han_dung(may, gio, dung):
    """Hạn dùng 04/12: hết ngày 04/12 vẫn dùng được. Lịch ca và chấm công được dựng thêm cho ngày đó."""
    ngay = gio[:10]
    may.sql("INSERT INTO lich_ca_tuan (tuan_bat_dau, nguoi_lap_id, thoi_diem_lap) VALUES ('2026-11-30', 2, '2026-11-14 20:00:00')")
    for nv, vai, kv in ((5, "Phụ trách bàn", None), (6, "Thanh toán", None), (7, None, 1)):
        may.sql("INSERT INTO phan_ca (nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id, vai_thu_ngan, khu_vuc_id)"
                " SELECT ?, ?, 2, vi_tri_id, ?, ? FROM nhan_vien WHERE id = ?", (nv, ngay, vai, kv, nv))
    may.dat_gio(gio)
    may.vao_ca(ngay)
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 20})
    r = may.post(TN_TT, f"/order/{o}/hoa-don", {"maThanhVien": _qr(may), "voucherId": 1})
    co = r.status_code == 201 and r.json()[0]["loaiUuDai"] == "Voucher"
    assert co is dung, r.text[:300]


def test_voucher_khong_di_cung_giam_gia_ngoai_chuong_trinh(may):
    """QT-KQ-06."""
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 20})
    g = ok(may.post(TN_TT, f"/order/{o}/de-nghi-giam-gia", {"loaiGiam": "%", "mucGiam": 10, "nhomLyDo": "Sự cố", "lyDoChiTiet": "Mất điện"}), 201)
    ok(may.post(QLC_B, f"/giam-gia/{g['id']}/duyet"))
    r = may.post(TN_TT, f"/order/{o}/hoa-don", {"maThanhVien": _qr(may), "voucherId": 1})
    if r.status_code != 201:                                # báo lỗi rõ thay vì lặng lẽ bỏ voucher cũng đúng quy tắc
        assert loi(r, 409)["quyTac"] == "QT-KQ-06"
        r = may.post(TN_TT, f"/order/{o}/hoa-don", {"maThanhVien": _qr(may)})
    h = ok(r, 201)[0]
    assert h["loaiUuDai"] != "Voucher" and h["tienGiamNgoaiCt"] == 36000 and h["tongPhaiTra"] == 324000
    assert mot_gt(may, "SELECT trang_thai FROM voucher WHERE id = 1") == "Còn hiệu lực"


def test_chuong_trinh_loi_hon_thi_giu_voucher(may):
    """QT-KQ-06: KM-11 giảm nhiều hơn 50.000 thì áp KM-11, voucher ở lại ví."""
    o = mo_ban(may)
    goi_mon(may, o, {LAU: 4})                               # 1.120.000 → KM-11 giảm 56.000
    h = lap_hd(may, o, {"maThanhVien": _qr(may), "voucherId": 1})
    assert h["loaiUuDai"] != "Voucher" and h["tienGiamUuDai"] == 56000
    assert mot_gt(may, "SELECT trang_thai FROM voucher WHERE id = 1") == "Còn hiệu lực"


def test_tai_khoan_chua_kich_hoat_khong_dung_diem(may):
    """QT-KQ-01: tài khoản thu ngân tạo nhanh tích điểm được nhưng chưa dùng được."""
    ok(may.post(TN_TT, "/khach-hang/tao-nhanh", {"sdt": "0911000111"}), 201)
    h = ban_da_tra(may, "B05", {BIA: 60}, {"sdt": "0911000111"})
    assert h["diemCong"] == 108
    loi(may.client.post("/api/app-khach/dang-nhap", json={"sdt": "0911000111", "matKhau": "khach2026"}), (401, 409))


# ------------------------------------------------------------------------------------------------- đổi điểm
@pytest.mark.parametrize("diem,duoc", [(99, False), (100, True), (101, True)])
def test_doi_diem_o_bien_100(may, diem, duoc):
    k = khach_moi(may, "0911000111")
    kid = k["taiKhoan"]["id"]
    _tich(may, "0911000111", diem)
    r = may.post(k["token"], "/app-khach/doi-diem/1")
    if duoc:
        v = ok(r, 201)
        assert v["mucGiam"] == 50000
        assert mot_gt(may, "SELECT diem_hien_co FROM tai_khoan_khach WHERE id = ?", (kid,)) == diem - 100
        assert mot_gt(may, "SELECT sum(so_diem) FROM giao_dich_diem WHERE tai_khoan_khach_id = ?", (kid,)) == diem - 100
        assert mot_gt(may, "SELECT count(*) FROM voucher WHERE tai_khoan_khach_id = ?", (kid,)) == 1
    else:
        loi(r, 409)
        assert mot_gt(may, "SELECT diem_hien_co FROM tai_khoan_khach WHERE id = ?", (kid,)) == diem
        assert mot_gt(may, "SELECT count(*) FROM voucher WHERE tai_khoan_khach_id = ?", (kid,)) == 0


@pytest.mark.parametrize("mau", [2, 5, 0, 999999])
def test_doi_diem_mau_khong_danh_cho_doi_diem(may, mau):
    k = khach_moi(may, "0911000111")
    _tich(may, "0911000111", 101)
    loi(may.post(k["token"], f"/app-khach/doi-diem/{mau}"), (404, 409))
    assert mot_gt(may, "SELECT count(*) FROM voucher WHERE tai_khoan_khach_id = ?", (k["taiKhoan"]["id"],)) == 0


def test_mau_ngung_dung_khong_doi_duoc(may):
    k = khach_moi(may, "0911000111")
    _tich(may, "0911000111", 101)
    ok(may.patch(CHU_QUAN, "/mau-voucher/1", {"dangDung": False}))
    loi(may.post(k["token"], "/app-khach/doi-diem/1"), (404, 409))


# =============================================================================================== chính sách, mẫu, đợt phát
NGUONG = [{"hangId": 1, "chiTieuToiThieu": 0}, {"hangId": 2, "chiTieuToiThieu": 5000000}, {"hangId": 3, "chiTieuToiThieu": 20000000}]
CS = {"soTienMoiDiem": 20000, "hanDiemThang": 12, "soThangXetHang": 12, "ngayXetHang": 1, "hieuLucTu": "2026-11-15", "nguong": NGUONG}


@pytest.mark.parametrize("sua", [{"soTienMoiDiem": 0}, {"soTienMoiDiem": -1}, {"hanDiemThang": 0}, {"ngayXetHang": 0}, {"ngayXetHang": 29},
                                 {"nguong": [{"hangId": 2, "chiTieuToiThieu": -1}]}, {"nguong": [{"hangId": 99, "chiTieuToiThieu": 0}]},
                                 {"nguong": NGUONG[:1] * 2 + NGUONG[1:]}],
                         ids=["tien-0", "tien-am", "han-0", "ngay-0", "ngay-29", "nguong-am", "hang-khong-co", "hang-trung"])
def test_chinh_sach_input_sai(may, sua):
    truoc = chup(may, "chinh_sach_diem", "nguong_hang")
    loi(may.post(CHU_QUAN, "/chinh-sach-diem", {**CS, **sua}), (404, 409, 422))
    khong_doi(may, truoc)


def test_nguong_hang_phai_tang_dan(may):
    """Ngưỡng Vàng thấp hơn Bạc làm việc xét hạng vô nghĩa."""
    r = may.post(CHU_QUAN, "/chinh-sach-diem", {**CS, "nguong": [NGUONG[0], {"hangId": 2, "chiTieuToiThieu": 9000000},
                                                                 {"hangId": 3, "chiTieuToiThieu": 1000000}]})
    if r.status_code == 201:
        r = may.post(CHU_QUAN, f"/chinh-sach-diem/{r.json()['id']}/ban-hanh")
    loi(r, (409, 422))


def test_vong_doi_chinh_sach(may):
    c = ok(may.post(CHU_QUAN, "/chinh-sach-diem", CS), 201)
    ok(may.patch(CHU_QUAN, f"/chinh-sach-diem/{c['id']}", {"soTienMoiDiem": 15000}))
    ok(may.post(CHU_QUAN, f"/chinh-sach-diem/{c['id']}/ban-hanh"))
    truoc = chup(may, "chinh_sach_diem", "nguong_hang")
    loi(may.post(CHU_QUAN, f"/chinh-sach-diem/{c['id']}/ban-hanh"), 409)
    loi(may.patch(CHU_QUAN, f"/chinh-sach-diem/{c['id']}", {"soTienMoiDiem": 1}), 409)
    khong_doi(may, truoc)
    qua = ok(may.post(CHU_QUAN, "/chinh-sach-diem", {**CS, "hieuLucTu": "2026-11-13"}), 201)
    loi(may.post(CHU_QUAN, f"/chinh-sach-diem/{qua['id']}/ban-hanh"), 409)
    loi(may.post(CHU_QUAN, "/chinh-sach-diem/999999/ban-hanh"), 404)


def test_chinh_sach_moi_ap_dung_theo_ngay_kinh_doanh(may):
    """Chính sách hiệu lực 15/11; hóa đơn trả lúc 00:20 ngày 15/11 vẫn thuộc ngày kinh doanh 14/11 nên tính theo chính sách cũ (10.000 đ/điểm)."""
    c = ok(may.post(CHU_QUAN, "/chinh-sach-diem", CS), 201)
    ok(may.post(CHU_QUAN, f"/chinh-sach-diem/{c['id']}/ban-hanh"))
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    h = lap_hd(may, o, {"sdt": SDT_MAU})
    may.dat_gio("2026-11-15 00:20:00")
    r = tra(may, h)                                         # Hoa có tên trong danh sách đóng quán 14/11
    kq = ok(r)
    assert mot_gt(may, "SELECT ngay_kd FROM hoa_don WHERE id = ?", (h["id"],)) == "2026-11-14"
    assert kq["diemCong"] == 18


def test_chinh_sach_tuong_lai_khong_dung_de_tru_diem_hoan(may):
    """Chính sách 20.000 đ/điểm hiệu lực 20/11: hoàn 90.000 ngày 15/11 vẫn trừ 9 điểm theo mức 10.000 đ/điểm đang áp dụng."""
    may.dat_gio("2026-11-15 17:00:00")
    may.vao_ca("2026-11-15")
    c = ok(may.post(CHU_QUAN, "/chinh-sach-diem", {**CS, "hieuLucTu": "2026-11-20"}), 201)
    ok(may.post(CHU_QUAN, f"/chinh-sach-diem/{c['id']}/ban-hanh"))
    h = ban_da_tra(may, than={"sdt": SDT_MAU})
    assert h["diemCong"] == 18
    p = ok(may.post(TN_TT, f"/hoa-don/{h['id']}/hoan-tien", {"phuongThucTtId": 1, "lyDo": "x", "dong": [{"dongHoaDonId": h["dong"][0]["id"], "soLuong": 5}]}), 201)
    assert p["diemTru"] == 9


def test_hoan_het_tien_sau_khi_doi_chinh_sach_thi_thu_lai_du_diem(may):
    """QT-KQ-03: hóa đơn 14/11 cộng 18 điểm ở mức 10.000 đ/điểm; 15/11 mức mới 20.000. Hoàn cả hóa đơn thì trừ đủ 18, không phải 9."""
    c = ok(may.post(CHU_QUAN, "/chinh-sach-diem", CS), 201)
    ok(may.post(CHU_QUAN, f"/chinh-sach-diem/{c['id']}/ban-hanh"))
    h = ban_da_tra(may, than={"sdt": SDT_MAU})
    assert h["diemCong"] == 18
    may.dat_gio("2026-11-15 17:00:00")
    may.vao_ca("2026-11-15")
    p = ok(may.post(TN_TT, f"/hoa-don/{h['id']}/hoan-tien", {"phuongThucTtId": 1, "lyDo": "x", "dong": [{"dongHoaDonId": h["dong"][0]["id"], "soLuong": 10}]}), 201)
    assert p["soTienHoan"] == 180000 and p["diemTru"] == 18


@pytest.mark.parametrize("ma", ["0", "999999"])
def test_sua_mau_voucher_khong_co(may, ma):
    truoc = chup(may, "mau_voucher")
    r = may.patch(CHU_QUAN, f"/mau-voucher/{ma}", {"dangDung": False})
    khong_doi(may, truoc)
    loi(r, 404)


@pytest.mark.parametrize("ma", ["0", "999999"])
def test_dot_phat_khong_co(may, ma):
    loi(may.patch(CHU_QUAN, f"/dot-phat/{ma}", {"loiNhan": "x"}), 404)
    loi(may.post(CHU_QUAN, f"/dot-phat/{ma}/phat"), 404)


MAU = {"ma": "MV90", "ten": "Thử", "loaiGiam": "%", "mucGiam": 10, "phamVi": "Tất cả", "soNgayHieuLuc": 10, "nguon": "Đợt phát"}


@pytest.mark.parametrize("sua", [{"mucGiam": 0}, {"mucGiam": 101}, {"mucGiam": -1}, {"soNgayHieuLuc": 0}, {"giamToiDa": 0}, {"hoaDonToiThieu": -1},
                                 {"nguon": "Đổi điểm"}, {"nguon": "Đổi điểm", "soDiemDoi": 0}, {"ma": "MV01"}, {"ten": ""}, {"loaiGiam": "x"}],
                         ids=["0%", "101%", "am", "0-ngay", "tran-0", "toi-thieu-am", "doi-diem-thieu-diem", "doi-0-diem", "trung-ma", "ten-rong", "loai-la"])
def test_mau_voucher_input_sai(may, sua):
    ok(may.post(CHU_QUAN, "/mau-voucher", {**MAU, "ma": "MV89"}), 201)
    truoc = chup(may, "mau_voucher")
    loi(may.post(CHU_QUAN, "/mau-voucher", {**MAU, **sua}), (409, 422))
    khong_doi(may, truoc)


def test_phat_dot_khong_hai_lan(may):
    d = ok(may.post(CHU_QUAN, "/dot-phat", {"mauVoucherId": 5, "hanDung": "2026-11-30"}), 201)
    ok(may.post(CHU_QUAN, f"/dot-phat/{d['id']}/phat"))
    truoc = chup(may, "voucher", "dot_phat_voucher", "dong_dot_phat")
    loi(may.post(CHU_QUAN, f"/dot-phat/{d['id']}/phat"), 409)
    loi(may.patch(CHU_QUAN, f"/dot-phat/{d['id']}", {"hanDung": "2027-01-01"}), 409)
    khong_doi(may, truoc)
    loi(may.post(CHU_QUAN, "/dot-phat", {"mauVoucherId": 1, "hanDung": "2026-11-30"}), 409)       # mẫu đổi điểm
    loi(may.post(CHU_QUAN, "/dot-phat", {"mauVoucherId": 5, "hanDung": "2026-11-13"}), 409)


# =============================================================================================== đặt bàn online (QT-KQ-07)
DB = {"soKhach": 4, "tenKhach": "Anh Minh", "sdtKhach": "0987654321"}


def _online(may, gio, **kw):
    return may.client.post("/api/app-khach/dat-ban", json={**DB, "gioHen": gio, **kw})


@pytest.mark.parametrize("gio,ma", [("2026-11-14 20:59:00", 409), ("2026-11-14 21:00:00", 201), ("2026-11-13 20:00:00", 409), ("2026-11-15 04:00:00", 409),
                                    ("2026-11-15 09:59:00", 409), ("2026-11-15 10:00:00", 201)],
                         ids=["59-phut", "60-phut", "qua-khu", "4h-sang-dong-cua", "truoc-mo-cua-1p", "dung-gio-mo-cua"])
def test_gio_hen_o_bien(may, gio, ma):
    """Giờ mở cửa 10:00–24:00 (tham số GIO_MO_CUA, GIO_DONG_CUA); hẹn trước ít nhất 60 phút."""
    r = _online(may, gio)
    if ma == 201:
        ok(r, 201)
    else:
        loi(r, (409, 422))


@pytest.mark.parametrize("sua", [{"soKhach": 0}, {"soKhach": -1}, {"soKhach": 61}, {"soKhach": 2.5}, {"tenKhach": ""}, {"tenKhach": None}, {"sdtKhach": None},
                                 {"sdtKhach": "123"}, {"khuVucMongMuonId": 999}, {"goiDecorId": 999, "loaiBan": "VIP"}, {"goiDecorId": 1, "loaiBan": "Thường"},
                                 {"ghiChu": "x" * 100000}, {"trangThai": "Chờ đến"}],
                         ids=["0", "am", "61", "le", "ten-rong", "ten-null", "sdt-null", "sdt-sai", "khu-khong-co", "goi-khong-co", "decor-ban-thuong",
                              "ghi-chu-100k", "truong-thua"])
def test_dat_ban_online_input_sai(may, sua):
    truoc = chup(may, "dat_ban")
    loi(_online(may, "2026-11-16 19:00:00", **sua), (404, 409, 422))
    khong_doi(may, truoc)


@pytest.mark.parametrize("sua,ma", [({"ghiChu": "x" * 300, "tenKhach": "x" * 100}, 201), ({"ghiChu": "x" * 301}, 422), ({"tenKhach": "x" * 101}, 422)],
                         ids=["tai-bien", "ghi-chu-301", "ten-101"])
def test_dat_ban_online_do_dai_o_bien(may, sua, ma):
    """Thiết kế CSDL 6 (dat_ban): ghi_chu nvarchar(300), ten_khach nvarchar(100)."""
    r = _online(may, "2026-11-16 19:00:00", **sua)
    assert r.status_code == ma, r.text[:200]


def test_khach_khong_huy_dat_ban_da_huy_hoac_da_den(may):
    k = khach_moi(may, "0911000111")
    d = ok(may.post(k["token"], "/app-khach/dat-ban", {"gioHen": "2026-11-14 21:30:00", "soKhach": 4}), 201)
    ok(may.post(TN_BAN, f"/dat-ban/{d['id']}/xac-nhan", {"banId": 5}))
    ok(may.post(TN_BAN, "/ban/B05/xep", {"soKhach": 4, "nhanDatTruoc": True, "datBanId": d["id"]}))
    loi(may.post(k["token"], f"/app-khach/dat-ban/{d['id']}/huy"), 409)
    d2 = ok(may.post(k["token"], "/app-khach/dat-ban", {"gioHen": "2026-11-16 19:00:00", "soKhach": 4}), 201)
    ok(may.post(k["token"], f"/app-khach/dat-ban/{d2['id']}/huy"))
    loi(may.post(k["token"], f"/app-khach/dat-ban/{d2['id']}/huy"), 409)


# =============================================================================================== gọi món QR (QT-KQ-08, NFR-11)
def _ma(may, ban="B05"):
    return mot_gt(may, "SELECT ma_qr FROM ban WHERE ma = ?", (ban,))


def _goi_qr(may, ma, mon=BIA, sl=2, **kw):
    return may.client.post(f"/api/app-khach/ban/{ma}/goi-mon", json={"dong": [{"monId": mon, "soLuong": sl}], **kw})


@pytest.mark.parametrize("dong", [[], [{"monId": BIA, "soLuong": 0}], [{"monId": BIA, "soLuong": 51}], [{"monId": BIA, "soLuong": -1}],
                                  [{"monId": BIA, "soLuong": 1, "ghiChu": "x" * 201}], [{"monId": BIA}], [{"monId": BIA, "soLuong": 1, "gia": 1}]],
                         ids=["rong", "0", "51", "am", "ghi-chu-201", "thieu-sl", "tu-dat-gia"])
def test_goi_mon_qr_input_sai(may, dong):
    mo_ban(may)
    truoc = chup(may, "dong_order", "giu_ton")
    loi(may.client.post(f"/api/app-khach/ban/{_ma(may)}/goi-mon", json={"dong": dong}), 422)
    khong_doi(may, truoc)


def test_goi_mon_qr_mon_khong_co(may):
    mo_ban(may)
    r = _goi_qr(may, _ma(may), 999999)
    assert r.status_code in (404, 409, 422) or not r.json()["daGui"], r.text


def test_qr_la_hoac_da_doi_ma(may):
    mo_ban(may)
    cu = _ma(may)
    ok(may.post(CHU_QUAN, "/quan-tri/ban/5/doi-ma-qr"))
    for ma in (cu, "QR-GIA", "1", "%"):
        loi(_goi_qr(may, ma), 404)
        loi(may.client.get(f"/api/app-khach/ban/{ma}"), 404)


def test_khach_cu_khong_goi_mon_vao_ban_cua_khach_moi(may):
    """NFR-11: trang mở từ lượt khách trước không gọi được món vào order mới."""
    ma = _ma(may)
    mo_ban(may)
    so_cu = ok(may.client.get(f"/api/app-khach/ban/{ma}"))["order"]["soOrder"]
    goi_mon(may, mot_gt(may, "SELECT id FROM don_goi_mon WHERE trang_thai = 'Đang mở' ORDER BY id DESC LIMIT 1"), {BIA: 1})
    ok(tra(may, lap_hd(may, mot_gt(may, "SELECT id FROM don_goi_mon WHERE trang_thai = 'Đang mở' ORDER BY id DESC LIMIT 1"))))
    loi(_goi_qr(may, ma, soOrder=so_cu), 409)
    ok(may.post(NAM, "/ban/B05/don-xong"))
    mo_ban(may)
    truoc = chup(may, "dong_order", "giu_ton")
    loi(_goi_qr(may, ma, soOrder=so_cu), 409)
    khong_doi(may, truoc)


def test_khach_chi_huy_duoc_dong_cho_xac_nhan_cua_dung_ban(may):
    """QT-KQ-08: sau khi phục vụ xác nhận thì khách không tự hủy; mã QR bàn khác không hủy được dòng của bàn này."""
    mo_ban(may, "B05")
    mo_ban(may, "B06")
    ma5, ma6 = _ma(may, "B05"), _ma(may, "B06")
    d = ok(_goi_qr(may, ma5))["daGui"][0]["dongOrderId"]
    pv = goi_mon(may, mot_gt(may, "SELECT o.id FROM don_goi_mon o JOIN ban b ON b.id = o.ban_id WHERE b.ma = 'B05' AND o.trang_thai = 'Đang mở'"), {GA: 1})[GA]
    truoc = chup(may, "dong_order", "giu_ton")
    loi(may.client.post(f"/api/app-khach/ban/{ma6}/dong/{d}/huy"), (403, 404, 409))
    loi(may.client.post(f"/api/app-khach/ban/{ma5}/dong/{pv}/huy"), (403, 404, 409))
    khong_doi(may, truoc)
    ok(may.post(NAM, f"/order/dong/{d}/xac-nhan-qr"))
    loi(may.client.post(f"/api/app-khach/ban/{ma5}/dong/{d}/huy"), 409)
    loi(may.post(NAM, f"/order/dong/{d}/xac-nhan-qr"), 409)
    loi(may.post(NAM, f"/order/dong/{d}/tu-choi-qr", {"lyDo": "x"}), 409)


def test_mon_qr_giu_ton_va_tra_ton_khi_tu_choi(may):
    mo_ban(may)
    d = ok(_goi_qr(may, _ma(may), sl=5))["daGui"][0]["dongOrderId"]
    assert mot_gt(may, "SELECT luong_dang_giu FROM nguyen_lieu WHERE id = 1") == 5
    ok(may.post(NAM, f"/order/dong/{d}/tu-choi-qr", {"lyDo": "Hết đá lạnh"}))
    assert mot_gt(may, "SELECT luong_dang_giu FROM nguyen_lieu WHERE id = 1") == 0
    assert mot_gt(may, "SELECT trang_thai FROM dong_order WHERE id = ?", (d,)) == "Đã hủy"


def test_goi_thanh_toan_qr(may):
    """Gọi hai lần bị chặn; trang của lượt khách trước không gọi thanh toán cho order mới."""
    ma = _ma(may)
    loi(may.client.post(f"/api/app-khach/ban/{ma}/goi-thanh-toan"), 409)
    mo_ban(may)
    loi(may.client.post(f"/api/app-khach/ban/{ma}/huy-goi-thanh-toan"), 409)
    ok(may.client.post(f"/api/app-khach/ban/{ma}/goi-thanh-toan"))
    loi(may.client.post(f"/api/app-khach/ban/{ma}/goi-thanh-toan"), 409)
    assert mot_gt(may, "SELECT trang_thai FROM ban WHERE ma = 'B05'") == "Đang phục vụ"       # chỉ phục vụ chuyển Chờ thanh toán (QT-BG-07)


def test_trang_qr_khong_lo_gia_von_hay_ton(may):
    mo_ban(may)
    r = may.client.get(f"/api/app-khach/ban/{_ma(may)}")
    ok(r)
    for tu in ("giaVon", "tonSoSach", "luongDangGiu", "sdt"):
        assert tu not in r.text, tu
