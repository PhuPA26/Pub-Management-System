"""P0. Hóa đơn: ưu đãi, voucher, giảm ngoài chương trình, tách, phụ thu (F1.5.1, F1.5.2, F1.5.4; QT-HD-01, 02, 03, 08, 10, QT-KQ-02, 03, 06)."""
from __future__ import annotations

import pytest
from playwright.sync_api import expect

from ho_tro.nghiep_vu import (BIA, CHU_QUAN, COCA, GA, LAU, NEM, NGO, PHUC_VU_T1, QUAN_LY_B, SDT_MAU, TEN, THU_NGAN_BAN, THU_NGAN_TT)
from pages.co_so import tien
from pages.thu_ngan import DuyetGiam, HoaDonBan, TachHoaDon, ThanhToan

# Đơn mẫu B05 trong docs/survey/forms/mau-04: tạm tính 1.050.000, món ăn 640.000, KM-11 giảm 32.000
MON_B05 = {LAU: 1, GA: 1, NEM: 2, NGO: 1, BIA: 21, 12: 4, COCA: 1}


@pytest.fixture
def tn(phien):
    return phien(THU_NGAN_TT)


def _hd(nv, mon, ban="B05") -> int:
    return nv.cho_thanh_toan(ban, mon)


# ------------------------------------------------------------------ chương trình KM-11: 5% món ăn, hóa đơn từ 1.000.000
def test_hoa_don_mau_b05(tn, nv, ban_in):
    m = HoaDonBan(tn).mo_order(_hd(nv, MON_B05)).lap()
    expect(m.dong_tien("Tiền món")).to_have_text(tien(1_050_000))
    expect(m.dong_tien("Ưu đãi")).to_have_text("−" + tien(32_000))
    m.mong_tong(1_018_000)
    m.nut("In hóa đơn tạm 80 mm").click()
    tn.wait_for_function("window.__banIn.length === 1")
    assert "1.018.000" in ban_in(tn)[0]


@pytest.mark.parametrize("mon,tam_tinh,giam", [
    # 50 × 18.000 + 98 = không tròn: dùng nem 65.000, bia 18.000, đá 10.000, khăn 3.000 để tạo đúng mốc
    ({NEM: 4, 11: 73, 12: 3}, 999_000, 0), ({NEM: 4, 11: 74}, 1_000_000, 13_000), ({NEM: 4, 11: 74, 12: 1}, 1_003_000, 13_000),
], ids=["999.000-chua-du", "1.000.000-vua-du", "1.003.000"])
def test_moc_1_trieu_cua_chuong_trinh(tn, nv, mon, tam_tinh, giam):
    m = HoaDonBan(tn).mo_order(_hd(nv, mon)).lap()
    expect(m.dong_tien("Tiền món")).to_have_text(tien(tam_tinh))
    m.mong_tong(tam_tinh - giam)


def test_lam_tron_den_1000_dong(tn, nv):
    """Ví dụ QT-HD-08: 5% của 645.000 = 32.250 → 32.000. Nem 1 (65.000) + sườn 120.000... ghép đủ 645.000 món ăn."""
    mon = {LAU: 1, GA: 1, NEM: 1, 15: 1, 11: 36}                # món ăn 280 + 180 + 65 + 120 = 645.000; đồ uống 360.000
    m = HoaDonBan(tn).mo_order(_hd(nv, mon)).lap()
    expect(m.dong_tien("Tiền món")).to_have_text(tien(1_005_000))
    m.mong_tong(973_000)


def test_bam_dup_lap_hoa_don_chi_tao_mot(tn, nv):
    o = _hd(nv, {BIA: 2})
    m = HoaDonBan(tn).mo_order(o)
    m.nut_lap.dblclick()
    m.mong_tong(36_000)
    assert nv.dem("hoa_don", "don_goi_mon_id = ?", (o,)) == 1


# ------------------------------------------------------------------ phụ thu (QT-HD-03)
def test_phu_thu_phong_rieng_10_phan_tram_tren_so_sau_giam(tn, nv):
    m = HoaDonBan(tn).mo_order(_hd(nv, MON_B05, "P01")).lap()        # (1.050.000 − 32.000) × 10% = 101.800 → 102.000
    expect(m.dong_tien("Phụ thu")).to_have_text(tien(102_000))
    m.mong_tong(1_120_000)


@pytest.mark.parametrize("ban,tong", [("B05", 1_120_000), ("P01", 1_222_000)], ids=["ban-thuong", "phong-vip-ca-hai-phu-thu"])
def test_phu_thu_ngay_le(tn, nv, ban, tong):
    """Chủ quán khai 14/11 là ngày lễ, phụ thu 10%. Phòng VIP ngày lễ chịu cả hai phụ thu, mỗi khoản tính trên số sau giảm (QT-HD-03)."""
    nv.goi(CHU_QUAN, "PUT", "/ngay-le", {"ngay": "2026-11-14", "ten": "Ngày lễ E2E", "phuThuId": 2})
    HoaDonBan(tn).mo_order(_hd(nv, MON_B05, ban)).lap().mong_tong(tong)


# ------------------------------------------------------------------ giảm giá ngoài chương trình (QT-HD-02, QT-KQ-04)
@pytest.mark.parametrize("so,cap", [(40_000, "quản lý ca"), (40_001, "chủ quán")], ids=["dung-20-phan-tram", "tren-20-phan-tram"])
def test_nguong_20_phan_tram_quyet_dinh_nguoi_duyet(tn, nv, so, cap):
    o = _hd(nv, {COCA: 10})                                       # tạm tính 200.000, 20% = 40.000
    m = HoaDonBan(tn).mo_order(o).lap()
    m.de_nghi_giam(so, "Món ra trễ 30 phút", "Phục vụ chậm").click()
    expect(tn.locator(".b-info")).to_contain_text(f"chờ {cap} duyệt")
    expect(m.nut_thanh_toan).to_be_disabled()


@pytest.mark.parametrize("so,ly_do,duoc", [("0", "Món lỗi", False), ("", "Món lỗi", False), ("200001", "Món lỗi", False), ("200000", "Món lỗi", True),
                                           ("50000", "   ", False)], ids=["so-0", "bo-trong", "vuot-tam-tinh", "bang-tam-tinh", "thieu-ly-do"])
def test_de_nghi_giam_o_nhap(tn, nv, so, ly_do, duoc):
    m = HoaDonBan(tn).mo_order(_hd(nv, {COCA: 10})).lap()
    nut = m.de_nghi_giam(so, ly_do)
    expect(nut).to_be_enabled() if duoc else expect(nut).to_be_disabled()


@pytest.mark.parametrize("ly_do", ["Khách quen của quán", "khach quen", "KHÁCH QUEN lâu năm"])
def test_khong_nhan_ly_do_khach_quen(tn, nv, ly_do):
    o = _hd(nv, {COCA: 10})
    m = HoaDonBan(tn).mo_order(o).lap()
    m.de_nghi_giam(10_000, ly_do, "Khác").click()
    m.bao_loi("khách quen")
    assert nv.dem("de_nghi_giam_gia", "don_goi_mon_id = ?", (o,)) == 0


def test_quan_ly_duyet_giam_thi_thu_ngan_thu_tien_moi(tn, phien, nv):
    o = _hd(nv, {COCA: 10})
    m = HoaDonBan(tn).mo_order(o).lap()
    m.de_nghi_giam(40_000, "Món ra trễ").click()
    expect(m.nut_thanh_toan).to_be_disabled()
    d = DuyetGiam(phien(QUAN_LY_B)).mo()
    d.nut_duyet().click()
    d.bao("Đã duyệt giảm 40.000 đ cho bàn B05")
    m.mo_order(o).lap().mong_tong(160_000)              # duyệt xong hóa đơn tạm bị hủy, thu ngân lập lại
    m.nut_thanh_toan.click()
    tt = ThanhToan(tn)
    tt.tra()
    tt.mong_da_tra("B05", 160_000)


def test_duyet_giam_xong_man_thu_ngan_khong_giu_hoa_don_cu(tn, phien, nv):
    """Màn hóa đơn tự tải lại mỗi 10 giây. Duyệt xong mà không bấm gì thì không được còn nút thu 200.000 của hóa đơn đã hủy."""
    o = _hd(nv, {COCA: 10})
    m = HoaDonBan(tn).mo_order(o).lap()
    m.de_nghi_giam(40_000, "Món ra trễ").click()
    expect(tn.locator(".b-info")).to_contain_text("chờ quản lý ca duyệt")
    nv.goi(QUAN_LY_B, "POST", f"/giam-gia/{nv.may.gt('SELECT max(id) FROM de_nghi_giam_gia')}/duyet")
    expect(tn.locator(".b-info")).to_have_count(0, timeout=15_000)          # màn đã nhận kết quả duyệt
    expect(m.nut_lap).to_be_visible()


def test_tu_choi_giam_gia_thanh_toan_gia_goc(tn, phien, nv):
    o = _hd(nv, {COCA: 10})
    m = HoaDonBan(tn).mo_order(o).lap()
    m.de_nghi_giam(40_000, "Món ra trễ").click()
    expect(m.nut_thanh_toan).to_be_disabled()
    d = DuyetGiam(phien(QUAN_LY_B)).mo()
    tu_choi = d.nut("Từ chối")
    expect(tu_choi).to_be_disabled()
    d.page.locator("#tc").fill("Món ra đúng hạn")
    tu_choi.click()
    d.bao("Đã từ chối giảm giá bàn B05")
    expect(tn.locator(".b-danger")).to_contain_text("Món ra đúng hạn", timeout=15_000)
    m.mong_tong(200_000)
    expect(m.nut_thanh_toan).to_be_enabled()


def test_quan_ly_khong_duyet_duoc_giam_tren_20_phan_tram(phien, nv):
    o = _hd(nv, {COCA: 10})
    nv.lap_hd(o)
    nv.goi(THU_NGAN_TT, "POST", f"/order/{o}/de-nghi-giam-gia", {"loaiGiam": "Số tiền", "mucGiam": 50_000, "nhomLyDo": "Món lỗi", "lyDoChiTiet": "Lẩu mặn"})
    d = DuyetGiam(phien(QUAN_LY_B)).mo()
    if d.nut_duyet().count() and d.nut_duyet().is_enabled():
        d.nut_duyet().click()
        d.bao_loi("chủ quán duyệt")
    assert nv.may.gt("SELECT trang_thai FROM de_nghi_giam_gia WHERE don_goi_mon_id = ?", (o,)) == "Chờ duyệt"
    c = DuyetGiam(phien(CHU_QUAN)).mo()
    c.nut_duyet().click()
    c.bao("Đã duyệt giảm 50.000 đ")


# ------------------------------------------------------------------ tài khoản khách và voucher
def test_gan_khach_bang_sdt_tich_diem(tn, nv):
    """QT-KQ-03: 1.018.000 → 101 điểm."""
    m = HoaDonBan(tn).mo_order(_hd(nv, MON_B05)).lap()
    m.gan(SDT_MAU)
    m.bao("Đã gắn tài khoản khách.")
    truoc = nv.may.gt("SELECT diem_hien_co FROM tai_khoan_khach WHERE sdt = ?", (SDT_MAU,))
    m.nut_thanh_toan.click()
    tt = ThanhToan(tn)
    tt.tra()
    tt.mong_da_tra("B05", 1_018_000)
    expect(tt.da_tra).to_contain_text("Khách được cộng 101 điểm.")
    assert nv.may.gt("SELECT diem_hien_co FROM tai_khoan_khach WHERE sdt = ?", (SDT_MAU,)) == truoc + 101


def test_gan_khach_xong_khong_mo_thanh_toan_hoa_don_da_huy(tn, nv):
    """Gắn khách là lập lại hóa đơn tạm. Mạng chậm, danh sách bàn chưa tải lại thì màn vẫn phải theo hóa đơn mới:
    không quay về "chưa lập" (bấm lập lần nữa là mất khách), nút thanh toán không mở hóa đơn cũ đã hủy."""
    o = _hd(nv, MON_B05)
    m = HoaDonBan(tn).mo_order(o).lap()
    tn.route("**/api/thu-ngan/ban-cho-thanh-toan", lambda r: None)           # giữ yêu cầu, không trả lời
    m.gan(SDT_MAU)
    m.bao("Đã gắn tài khoản khách.")
    expect(tn.get_by_role("button", name="Bỏ gắn")).to_be_visible()
    m.mong_tong(1_018_000)
    m.nut_thanh_toan.click()
    tt = ThanhToan(tn)
    tt.tra()
    tt.mong_da_tra("B05", 1_018_000)
    expect(tt.da_tra).to_contain_text("Khách được cộng 101 điểm.")
    assert nv.dem("hoa_don", "don_goi_mon_id = ? AND trang_thai = 'Đã thanh toán'", (o,)) == 1


@pytest.mark.parametrize("sdt", ["0900 000 001", "+84900000001", "0900.000.001"])
def test_gan_khach_khi_sdt_co_dau_cach_hoac_ma_nuoc(tn, nv, sdt):
    m = HoaDonBan(tn).mo_order(_hd(nv, {BIA: 2})).lap()
    m.gan(sdt)
    m.bao("Đã gắn tài khoản khách.")


def test_sdt_chua_co_tai_khoan_thi_tao_nhanh(tn, nv):
    m = HoaDonBan(tn).mo_order(_hd(nv, {BIA: 20})).lap()
    m.gan("0988000111")
    m.bao_loi("Không tìm thấy tài khoản khách")
    m.nut("Tạo nhanh tài khoản bằng số điện thoại").click()
    m.bao("Đã tạo tài khoản và gắn vào hóa đơn.")
    assert nv.may.gt("SELECT trang_thai FROM tai_khoan_khach WHERE sdt = '0988000111'") == "Chưa kích hoạt"


@pytest.mark.parametrize("sdt", ["098800011", "09880001112", "1988000111", "abc"], ids=["9-so", "11-so", "khong-bat-dau-0", "chu"])
def test_khong_tao_nhanh_khi_sdt_sai(tn, nv, sdt):
    m = HoaDonBan(tn).mo_order(_hd(nv, {BIA: 2})).lap()
    m.o_khach.fill(sdt)
    expect(m.nut("Tạo nhanh tài khoản bằng số điện thoại")).to_be_disabled()


def _ma_qr(nv) -> str:
    """Mã đang hiện ở màn thành viên trên điện thoại của khách (F1.8.2)."""
    toi = nv.may.goi("GET", "/app-khach/toi", token=nv.khach_mau()["token"])
    return toi.get("maQr") or toi.get("maQrThanhVien") or toi["maThanhVien"]


def test_voucher_loi_hon_chuong_trinh_thi_ap_voucher(tn, nv):
    """Ví dụ QT-KQ-06: B05 có voucher 50.000, lợi hơn KM-11 giảm 32.000 → 1.000.000. Thanh toán xong voucher Đã dùng."""
    v = nv.voucher_khach_mau()
    m = HoaDonBan(tn).mo_order(_hd(nv, MON_B05)).lap()
    m.gan(_ma_qr(nv))
    m.bao("Đã gắn tài khoản khách.")
    m.nut_dung().click()
    m.bao("Đã áp voucher.")
    m.mong_tong(1_000_000)
    assert nv.may.gt("SELECT trang_thai FROM voucher WHERE id = ?", (v,)) == "Đang dùng"
    m.nut_thanh_toan.click()
    tt = ThanhToan(tn)
    tt.tra()
    tt.mong_da_tra("B05", 1_000_000)
    assert nv.may.gt("SELECT trang_thai FROM voucher WHERE id = ?", (v,)) == "Đã dùng"


def test_bo_voucher_thi_ve_con_hieu_luc_va_ap_lai_chuong_trinh(tn, nv):
    v = nv.voucher_khach_mau()
    m = HoaDonBan(tn).mo_order(_hd(nv, MON_B05)).lap()
    m.gan(_ma_qr(nv))
    m.nut_dung().click()
    m.mong_tong(1_000_000)
    m.nut("Bỏ voucher").click()
    m.mong_tong(1_018_000)
    assert nv.may.gt("SELECT trang_thai FROM voucher WHERE id = ?", (v,)) == "Còn hiệu lực"


def test_gan_bang_sdt_thi_khong_dung_duoc_voucher(tn, nv):
    """QT-KQ-02: gắn bằng số điện thoại chỉ để tích điểm."""
    nv.voucher_khach_mau()
    m = HoaDonBan(tn).mo_order(_hd(nv, MON_B05)).lap()
    m.gan(SDT_MAU)
    m.bao("Đã gắn tài khoản khách.")
    expect(m.nut_dung()).to_be_disabled()


def test_go_tay_ma_thanh_vien_khong_duoc_coi_la_quet_qr(tn, nv):
    """QT-KQ-02: muốn dùng voucher phải quét mã QR trên app của khách. Mã TV-… in trên hóa đơn, ai cũng đọc được."""
    nv.voucher_khach_mau()
    m = HoaDonBan(tn).mo_order(_hd(nv, MON_B05)).lap()
    m.gan("TV-000001")
    expect(m.page.locator(".banner").filter(has_text="Đã gắn").or_(m.page.locator(".b-danger")).first).to_be_visible()
    dung = m.nut_dung()
    expect(dung).to_be_visible()                           # danh sách voucher tải sau khi gắn khách
    expect(dung, "Gõ tay mã thành viên mà dùng được voucher").to_be_disabled()


@pytest.mark.parametrize("mon,duoc", [({COCA: 14, 12: 6}, False), ({COCA: 15}, True)], ids=["298.000", "dung-300.000"])
def test_voucher_theo_muc_hoa_don_toi_thieu(tn, nv, mon, duoc):
    nv.voucher_khach_mau()
    m = HoaDonBan(tn).mo_order(_hd(nv, mon)).lap()
    m.gan(_ma_qr(nv))
    m.nut_dung().click()
    if duoc:
        m.mong_tong(250_000)
    else:
        expect(tn.locator(".content > .b-danger")).to_be_visible()
        m.mong_tong(298_000)


def test_huy_hoa_don_tam_thi_voucher_ve_vi(tn, nv):
    """QT-KQ-06: khách gọi thêm làm hóa đơn tạm bị hủy, voucher về Còn hiệu lực."""
    v = nv.voucher_khach_mau()
    o = _hd(nv, MON_B05)
    m = HoaDonBan(tn).mo_order(o).lap()
    m.gan(_ma_qr(nv))
    m.nut_dung().click()
    m.mong_tong(1_000_000)
    nv.goi_mon(o, {COCA: 1})
    assert nv.may.gt("SELECT trang_thai FROM voucher WHERE id = ?", (v,)) == "Còn hiệu lực"

# ------------------------------------------------------------------ tách hóa đơn (QT-HD-10)
def test_tach_hai_hoa_don_theo_vi_du_qt_hd_10(tn, nv):
    """Hóa đơn 1: lẩu, gà (460.000). Hóa đơn 2: nem, ngô, đồ uống. Còn 437.000 và 581.000."""
    o = _hd(nv, MON_B05)
    nv.lap_hd(o)
    t = TachHoaDon(tn).mo_order(o)
    nut = tn.get_by_role("button", name="Tách thành 2 hóa đơn")
    expect(nut).to_be_disabled()
    for mon, n in ((NEM, 2), (NGO, 1), (BIA, 21), (COCA, 1)):
        t.chuyen(TEN[mon], n)
    t.chuyen("Khăn lạnh", 4)
    nut.click()
    m = HoaDonBan(tn)
    expect(tn.locator(".chips .chip .n")).to_have_text([tien(437_000), tien(581_000)])
    m.mong_tong(437_000)
    # Trả hóa đơn 1: bàn chưa đóng
    m.nut_thanh_toan.click()
    tt = ThanhToan(tn)
    tt.tra()
    tt.mong_da_tra("B05", 437_000)
    expect(tt.da_tra).to_contain_text("Bàn còn hóa đơn tách chưa thanh toán.")
    assert nv.trang_thai_ban("B05") == "Chờ thanh toán"
    tn.get_by_role("link", name="Hóa đơn còn lại").click()
    m.mong_tong(581_000)
    m.nut_thanh_toan.click()
    tt.tra()
    tt.mong_da_tra("B05", 581_000)
    assert nv.trang_thai_ban("B05") == "Chờ dọn"
    assert nv.may.gt("SELECT sum(tong_phai_tra) FROM v_hoa_don WHERE don_goi_mon_id = ? AND trang_thai = 'Đã thanh toán'", (o,)) == 1_018_000


def test_tach_ba_hoa_don_tong_khong_doi(tn, nv):
    o = _hd(nv, MON_B05)
    nv.lap_hd(o)
    t = TachHoaDon(tn).mo_order(o)
    t.nut("Thêm hóa đơn").click()
    t.chuyen(TEN[BIA], 7)
    t.chuyen(TEN[BIA], 7, 3)
    tn.get_by_role("button", name="Tách thành 3 hóa đơn").click()
    expect(tn.locator(".chips .chip")).to_have_count(3)
    ds = nv.may.sql("SELECT tong_phai_tra FROM v_hoa_don WHERE don_goi_mon_id = ? AND trang_thai = 'Tạm'", (o,))
    assert len(ds) == 3 and sum(x["tong_phai_tra"] for x in ds) == 1_018_000


def test_tach_toi_da_6_hoa_don_va_khong_chia_qua_so_luong(tn, nv):
    o = _hd(nv, {BIA: 2})
    nv.lap_hd(o)
    t = TachHoaDon(tn).mo_order(o)
    for _ in range(5):
        t.nut("Thêm hóa đơn").click()
    expect(tn.get_by_role("button", name="Tách thành 6 hóa đơn")).to_be_disabled()
    t.chuyen(TEN[BIA], 3)                                      # chỉ có 2 chai
    expect(tn.locator("tbody tr td").nth(3)).to_have_text("0")
    expect(tn.locator("tbody .stepper b").first).to_have_text("2")


def test_goi_them_mon_sau_khi_tach_huy_het_hoa_don_tam(tn, phien, nv):
    o = _hd(nv, {BIA: 4})
    d = nv.may.gt("SELECT id FROM dong_order WHERE don_goi_mon_id = ?", (o,))
    nv.goi(THU_NGAN_TT, "POST", f"/order/{o}/hoa-don", {"tach": [[{"dongOrderId": d, "soLuong": 1}], [{"dongOrderId": d, "soLuong": 3}]]})
    m = HoaDonBan(tn).mo_order(o)
    expect(tn.locator(".chips .chip")).to_have_count(2)
    nv.goi_mon(o, {BIA: 1})
    expect(m.nut_lap).to_be_visible(timeout=15_000)
    m.lap().mong_tong(90_000)


def test_hoa_don_doi_o_may_khac_thi_khong_thu_theo_so_cu(tn, nv):
    """QT-BG-07, NFR-05: đang ở màn thanh toán thì khách gọi thêm; không được thu 36.000 cho hóa đơn đã hủy."""
    o = _hd(nv, {BIA: 2})
    h = nv.lap_hd(o)
    tt = ThanhToan(tn).mo_hd(h["id"])
    nv.goi_mon(o, {BIA: 1})
    tt.tra()
    tt.bao_loi("hủy")
    expect(tt.nut_tra).to_have_count(0)
    assert nv.dem("khoan_thanh_toan", "hoa_don_id = ?", (h["id"],)) == 0


def test_phim_tat_f2_f9(tn, nv):
    m = HoaDonBan(tn).mo_order(_hd(nv, {BIA: 2})).lap()
    tn.keyboard.press("F2")
    expect(tn.get_by_label("Bàn chờ thanh toán")).to_be_focused()
    tn.keyboard.press("F9")
    expect(tn.get_by_role("heading", name="Thanh toán B05")).to_be_visible()


def test_man_hoa_don_chi_hien_ban_cho_thanh_toan_mac_dinh(tn, nv):
    nv.ban_co_mon("B03", {BIA: 1})
    _hd(nv, {BIA: 2})
    m = HoaDonBan(tn).mo()
    expect(tn.locator(".list .li")).to_have_count(1)
    tn.get_by_label("Hiện cả bàn đang phục vụ (1)").check()
    expect(m.muc("B03")).to_be_visible()


def test_khong_co_ban_nao_cho(tn):
    HoaDonBan(tn).mo()
    expect(tn.get_by_text("Không có bàn nào chờ thanh toán.")).to_be_visible()


def test_thu_ngan_ban_khong_lap_hoa_don(phien, nv):
    """QT-BG-01, QT-NV-06: ca B hai thu ngân, mỗi người đúng một vai."""
    o = _hd(nv, {BIA: 2})
    m = HoaDonBan(phien(THU_NGAN_BAN)).mo_order(o)
    if m.nut_lap.is_enabled():
        m.nut_lap.click()
        expect(m.page.locator(".b-danger").first).to_be_visible()
    assert nv.dem("hoa_don", "don_goi_mon_id = ?", (o,)) == 0


def test_tra_do_uong_chua_mo_giam_tien_hoa_don(tn, phien, nv):
    """QT-BG-06 và mẫu 04: gọi 24 chai, trả 3 chai còn 21."""
    o = nv.mo_ban("B05")
    d = nv.goi_mon(o, {BIA: 24})[BIA]
    from ho_tro.nghiep_vu import BAR
    from pages.ban_hang import OrderBan
    nv.lam_xong(d, BAR)
    pv = OrderBan(phien(PHUC_VU_T1)).mo_ban("B05")
    pv.dong(TEN[BIA]).get_by_role("button", name="Trả lại").click()
    pv.hop_huy(None, "Trả lại", 3).click()
    expect(pv.dong(TEN[BIA])).to_contain_text("gọi 24, trả lại 3")
    pv.nut("Yêu cầu thanh toán").click()
    expect(pv.thong_bao).to_contain_text("Đã báo thu ngân")
    m = HoaDonBan(tn).mo_order(o).lap()
    m.mong_tong(378_000)
    expect(m.dong(TEN[BIA])).to_contain_text("gọi 24, trả lại 3")
