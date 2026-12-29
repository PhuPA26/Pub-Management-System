"""P1. Các tình huống thật ở quán mà trước đây hệ thống không xử lý được (docs/kiem-tra/bao-cao-loi-vo-ly-thuc-te.md)."""
from __future__ import annotations

import pytest
from playwright.sync_api import expect

from ho_tro.nghiep_vu import BEP, BIA, CHU_QUAN, KHO, NGO, PHUC_VU_T1, QUAN_LY_B, TEN, THU_NGAN_BAN, THU_NGAN_TT
from pages.ban_hang import BanKhuVuc, ManBep, OrderBan
from pages.co_so import Man
from pages.thu_ngan import ChotCa

BIA_NL = "Bia Hà Nội chai 450 ml"


class DuyetHuy(Man):
    ma, tieu_de = "F1.2.3", "Duyệt hủy món sau chế biến"


class DatPhong(Man):
    ma, tieu_de = "F1.1.5", "Đặt phòng VIP và yêu cầu decor"


class HoaDonBan(Man):
    ma, tieu_de = "F1.5.1", "Hóa đơn bàn"


class PhieuNhap(Man):
    ma, tieu_de = "F1.4.4", "Phiếu nhập kho"


def _ngo_da_ra_ban(nv, so_luong: int = 2) -> tuple[int, int]:
    o = nv.mo_ban("B05")
    d = nv.goi_mon(o, {NGO: so_luong})[NGO]
    nv.lam_xong(d)
    nv.goi(PHUC_VU_T1, "POST", f"/order/dong/{d}/da-phuc-vu")
    return o, d


def test_vl02_bep_thay_ngay_mon_khach_xin_huy(phien, nv):
    o = nv.mo_ban("B05")
    d = nv.goi_mon(o, {NGO: 2})[NGO]
    nv.goi(BEP, "POST", f"/bep/dong/{d}/bat-dau")
    bep = ManBep(phien(BEP)).mo()
    pv = OrderBan(phien(PHUC_VU_T1)).mo_ban("B05")
    pv.dong(TEN[NGO]).get_by_role("button", name="Đề nghị hủy").click()
    pv.hop_huy("Khách đổi ý", "Gửi đề nghị").click()
    expect(bep.phieu("B05", TEN[NGO])).to_contain_text("Khách xin hủy 2, tạm dừng.")
    ql = DuyetHuy(phien(QUAN_LY_B)).mo()
    ql.nut("Duyệt hủy món").click()
    ql.bao("Đã duyệt hủy")
    expect(bep.vua_huy("B05")).to_contain_text(TEN[NGO] + " × 2")
    expect(bep.phieu("B05", TEN[NGO])).to_have_count(0)


def test_vl08_khach_di_khi_chua_goi_mon(phien, nv):
    nv.mo_ban("B05")
    m = BanKhuVuc(phien(PHUC_VU_T1)).mo()
    m.ban("B05").click()
    m.nut("Khách đi, không trả tiền").click()
    expect(m.hop()).to_contain_text("Khách bàn B05 đi, chưa gọi món")
    m.xac_nhan("Đóng bàn", "Khách đổi ý")
    expect(m.ban("B05").locator(".tag")).to_have_text("Chờ dọn")


def test_vl08_khach_bo_ve_quan_ly_ca_duyet(phien, nv):
    _ngo_da_ra_ban(nv)
    m = BanKhuVuc(phien(PHUC_VU_T1)).mo()
    m.ban("B05").click()
    m.nut("Khách đi, không trả tiền").click()
    expect(m.hop()).to_contain_text("100.000 đ chưa trả")
    m.xac_nhan("Báo quản lý ca", "Khách ra xe rồi đi luôn")
    ql = DuyetHuy(phien(QUAN_LY_B)).mo()
    the = ql.the("B05: khách bỏ về không trả tiền")
    expect(the).to_contain_text("Chưa thu 100.000 đ")
    ql.nut("Duyệt, đóng bàn").click()
    ql.bao("Đã đóng bàn B05")
    assert nv.trang_thai_ban("B05") == "Chờ dọn"


def test_vl09_khach_tra_mon_lam_lai(phien, nv):
    o, _ = _ngo_da_ra_ban(nv)
    pv = OrderBan(phien(PHUC_VU_T1)).mo_ban("B05")
    pv.dong(TEN[NGO]).get_by_role("button", name="Khách trả món").click()
    pv.nut("Làm lại", pv.hop()).click()
    pv.hop_huy("Quá mặn", "Gửi quản lý ca", 1).click()
    expect(pv.dong(TEN[NGO])).to_contain_text("Chờ duyệt hủy 1")
    ql = DuyetHuy(phien(QUAN_LY_B)).mo()
    expect(ql.page.locator(".kv")).to_contain_text("Làm lại phần mới")
    ql.nut("Duyệt hủy món").click()
    ql.bao("Đã duyệt hủy")
    expect(ManBep(phien(BEP)).mo().phieu("B05", TEN[NGO])).to_contain_text("Làm lại: Quá mặn")
    assert nv.may.gt("SELECT sum(so_luong_tinh * gia_luc_goi) FROM v_dong_order WHERE don_goi_mon_id = ?", (o,)) == 100_000


def test_vl13_gop_ke_chung_hai_ban_lien_ke(phien, nv):
    nv.ban_co_mon("B05", {BIA: 2}, 6)
    nv.ban_co_mon("B06", {BIA: 1}, 6)
    page = phien(THU_NGAN_BAN)
    page.goto("/man-hinh/F1-1-3?ban=B05")
    m = Man(page)
    m.nut("Gộp bàn").click()
    m.the("Bàn đích").locator(".tcard").filter(has_text="B06").click()
    expect(m.nut("Gộp B05 vào B06")).to_be_disabled()
    m.nut("Kê chung hai bàn").click()
    m.nut("Gộp B05 vào B06").click()
    m.bao("Đã gộp B05 vào B06")
    assert (nv.trang_thai_ban("B05"), nv.trang_thai_ban("B06")) == ("Đang phục vụ", "Đang phục vụ")


def test_vl14_bao_het_mon_hien_ban_dang_cho(phien, nv):
    nv.ban_co_mon("B05", {NGO: 2})
    bep = ManBep(phien(BEP)).mo()
    bep.mon(TEN[NGO]).click()
    bep.bao("B05 × 2")


@pytest.mark.parametrize("may", [{"gio": "2026-11-15 17:00:00", "ngay_vao_ca": "2026-11-15"}], indirect=True, ids=["15-11"])
def test_vl07_quan_ly_giao_tien_dau_ca_thu_ngan_xac_nhan(phien, nv):
    tn = ChotCa(phien(THU_NGAN_TT)).mo()
    expect(tn.page.get_by_text("Quản lý ca chưa giao tiền đầu ca")).to_be_visible()
    tn.thuc_te("Tiền mặt").fill("0")
    expect(tn.nut_gui).to_be_disabled()
    ql = ChotCa(phien(QUAN_LY_B)).mo()
    the = ql.the("Tiền đầu ca")
    ql.nut("Giao tiền", the).click()
    ql.dien("Số tiền giao", 2_000_000, ql.hop())
    ql.xac_nhan("Giao tiền")
    ql.bao("Đã giao 2.000.000 đ")
    expect(the).to_contain_text("Chờ xác nhận")
    tn.mo()
    tn.nut("Đã nhận đủ 2.000.000 đ").click()
    tn.bao("Đã xác nhận tiền đầu ca")
    expect(tn.he_thong("Tiền mặt phải có trong két")).to_have_text("2.000.000")
    tn.thuc_te("Tiền mặt").fill("2000000")
    tn.nut_gui.click()
    tn.bao("chờ quản lý ca nhận")
    ql.mo()
    expect(the).to_contain_text("Đã xác nhận")


def test_vl05_quan_huy_phong_thi_hoan_coc(phien, nv):
    d = nv.dat_phong("P03", "2026-11-15 10:30:00")
    nv.thu_coc(d)
    m = DatPhong(phien(QUAN_LY_B)).mo(f"?id={d['id']}")
    m.nut("Ghi nhận hủy").click()
    m.dien("Bên hủy", "Quán hủy", m.hop())
    expect(m.hop()).to_contain_text("Quán hủy thì hoàn đủ cọc")
    m.hop().locator("textarea").fill("Phòng hỏng máy lạnh")
    m.hop().get_by_role("button", name="Hủy đặt phòng").click()
    m.bao("Cọc: Chờ hoàn cọc")


def test_vl20_doi_gio_tiec_giu_nguyen_coc(phien, nv):
    d = nv.dat_phong("P03", "2026-11-18 19:00:00")
    nv.thu_coc(d)
    m = DatPhong(phien(QUAN_LY_B)).mo(f"?id={d['id']}")
    m.nut("Sửa đặt phòng").click()
    m.dien("Giờ hẹn", "20:00", m.hop())
    m.xac_nhan("Lưu")
    m.bao("Đã lưu đặt phòng")
    expect(m.page.get_by_text("chuẩn bị từ 18:30, xong trước 19:30")).to_be_visible()
    expect(m.the("Yêu cầu decor")).to_contain_text("Đang giữ")


# ------------------------------------------------------------------ ca làm và số điện thoại khách
@pytest.mark.parametrize("may", [{"gio": "2026-11-15 23:00:00", "ngay_vao_ca": "2026-11-15"}], indirect=True, ids=["15-11"])
def test_vl15_phuc_vu_ban_cuoi_sau_nua_dem(phien, nv, may):
    o = nv.mo_ban("B05")
    nv.goi_mon(o, {BIA: 2})
    m = Man(phien(QUAN_LY_B))
    m.ma = "F1.6.4"
    m.mo()
    m.chon(m.page.get_by_label("Thêm nhân viên ở lại"), "Trần Văn Nam")
    expect(m.dong("Trần Văn Nam")).to_contain_text("Phục vụ bàn cuối")
    m.nut("Lưu danh sách").click()
    m.bao("Đã lưu danh sách đóng quán")
    may.dat_gio("2026-11-16 00:20:00")
    pv = OrderBan(phien(PHUC_VU_T1)).mo_ban("B05")
    expect(pv.dong(TEN[BIA])).to_be_visible()
    pv.dong(TEN[BIA]).get_by_role("button", name="Hủy").click()
    pv.hop_huy("Khách đổi ý", "Hủy món").click()
    expect(pv.dong(TEN[BIA])).to_contain_text("Đã hủy")


def test_vl17_xep_nguoi_thay_khi_bao_nghi(phien, nv):
    m = Man(phien(QUAN_LY_B))
    m.ma = "F1.6.5"
    m.mo()
    m.nut("Xếp người thay").click()
    m.page.get_by_label("Ngày nghỉ").fill("2026-11-15")
    m.chon(m.page.get_by_label("Người báo nghỉ"), "Trần Văn Nam")
    thay = m.page.get_by_label("Người vào thay")
    expect(thay.locator("option").filter(has_text="Nguyễn Thị Mai")).to_have_count(0)       # đã có ca B hôm đó
    m.chon(thay, "Hoàng Đức Long")
    luu = m.nut("Lưu và đổi lịch")
    expect(luu).to_be_disabled()
    m.dien("Lý do nghỉ", "Sốt, gọi báo lúc 20 giờ")
    luu.click()
    m.bao("Đã đổi lịch: Hoàng Đức Long làm thay Trần Văn Nam")
    expect(m.page.get_by_text("Trần Văn Nam báo nghỉ, Đỗ Minh Tuấn xếp người thay")).to_be_visible()
    assert nv.dem("phan_ca", "nhan_vien_id = 9 AND ngay = '2026-11-15' AND khu_vuc_id = 1 AND trang_thai = 'Hiệu lực'") == 1


def test_vl17_chu_quan_xep_nguoi_thay_quan_ly_ca(phien, nv):
    m = Man(phien(CHU_QUAN))
    m.ma = "F1.6.5"
    m.mo()
    expect(m.nut("Xin đổi ca")).to_have_count(0)
    m.nut("Xếp người thay").click()
    m.page.get_by_label("Ngày nghỉ").fill("2026-11-15")
    m.chon(m.page.get_by_label("Người báo nghỉ"), "Đỗ Minh Tuấn")
    m.chon(m.page.get_by_label("Người vào thay"), "Bùi Thanh Sơn")
    m.dien("Lý do nghỉ", "Ốm")
    m.nut("Lưu và đổi lịch").click()
    m.bao("Đã đổi lịch: Bùi Thanh Sơn làm thay Đỗ Minh Tuấn")


def test_vl18_quan_ly_ca_thay_du_so_dien_thoai_dat_phong(phien, nv):
    d = nv.dat_phong("P03", "2026-11-18 19:00:00")
    m = DatPhong(phien(QUAN_LY_B)).mo(f"?id={d['id']}")
    expect(m.page.get_by_text("0977000111")).to_be_visible()


def test_vl21_thu_ngan_thay_mon_chua_ra_tren_hoa_don(phien, nv):
    o = nv.mo_ban("B05")
    nv.goi_mon(o, {BIA: 2})
    nv.goi(PHUC_VU_T1, "POST", "/ban/B05/yeu-cau-thanh-toan")
    m = HoaDonBan(phien(THU_NGAN_TT)).mo()
    expect(m.page.get_by_text("Còn món chưa ra:", exact=False).last).to_be_visible()
    expect(m.page.get_by_text("Hỏi lại phục vụ hoặc hủy món trước khi thu tiền.")).to_be_visible()


def test_vl22_o_ly_do_tra_hien_tren_phieu_nhap(phien, nv):
    m = PhieuNhap(phien(KHO)).mo()
    m.nut("Lập phiếu nhập").click()
    m.chon(m.o("Nhà cung cấp"), "Đại lý bia")
    m.chon(m.page.get_by_label("Thêm dòng nhập"), BIA_NL)
    m.dien("SL giao", "2")
    m.dien("SL trả lại", "2")
    m.dien("Đơn giá / két", "300000")
    expect(m.o("Lý do trả lại")).to_be_visible()
    expect(m.nut("Nhập kho")).to_be_disabled()
    m.dien("Lý do trả lại", "Hàng bị nóng")
    expect(m.nut("Nhập kho")).to_be_enabled()
    m.nut("Nhập kho").click()
    m.bao("Đã nhập kho")
    pid = nv.may.gt("SELECT max(id) FROM phieu_nhap")
    assert nv.may.gt("SELECT ly_do_tra_lai FROM dong_nhap WHERE phieu_nhap_id = ?", (pid,)) == "Hàng bị nóng"
    assert nv.dem("giao_dich_kho", "dong_nhap_id IN (SELECT id FROM dong_nhap WHERE phieu_nhap_id = %d)" % pid) == 0
    assert nv.dem("lo_hang", "dong_nhap_id IN (SELECT id FROM dong_nhap WHERE phieu_nhap_id = %d)" % pid) == 0
