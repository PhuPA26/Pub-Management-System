"""P0. F1.0.1 đăng nhập, mở máy, PIN, đổi người trực, đổi mật khẩu, khóa màn hình, hết phiên (QT-NV-01, 04, 07, NFR-02)."""
from __future__ import annotations

import re

import pytest
from playwright.sync_api import expect

from ho_tro.may_chu import MAT_KHAU, PIN
from ho_tro.nghiep_vu import (BAR, BEP, BEP_TRUONG, CHAM_CONG, CHU_QUAN, KHO, NHAN_VIEN, PHUC_VU_T1, QUAN_LY_A, QUAN_LY_B, THU_NGAN_BAN,
                              THU_NGAN_TT)
from pages.ban_hang import SoDoBan
from pages.khung import DangNhap, Khung


def _o_man(page, ma: str) -> None:
    expect(page).to_have_url(re.compile(re.escape("/man-hinh/" + ma.replace(".", "-")) + "$"))


# ------------------------------------------------------------------ tài khoản cá nhân
@pytest.mark.parametrize("nd,home,ten", [(CHU_QUAN, "F1.7.1", "Trịnh Văn Quế"), (QUAN_LY_B, "F1.1.1", "Đỗ Minh Tuấn"),
                                         (BEP_TRUONG, "F1.3.5", "Lương Văn Bình"), (NHAN_VIEN, "F1.6.8", "Trần Văn Nam")], ids=lambda x: getattr(x, "vai", None))
def test_dang_nhap_ca_nhan_ve_dung_man_chinh(phien, nd, home, ten):
    page = phien()
    DangNhap(page).mo().ca_nhan(nd.ten, MAT_KHAU)
    _o_man(page, home)
    expect(Khung(page).nguoi).to_contain_text(ten)


def test_ten_dang_nhap_khong_phan_biet_hoa_thuong_va_dau_cach_hai_dau(phien):
    page = phien()
    DangNhap(page).mo().ca_nhan("  NV002 ", MAT_KHAU)
    _o_man(page, "F1.1.1")


@pytest.mark.parametrize("ten,mk,bao", [
    ("", MAT_KHAU, "Nhập tên đăng nhập."), ("nv002", "", "Nhập mật khẩu."),
    ("nv002", MAT_KHAU + "x", "Sai tên đăng nhập hoặc mật khẩu"), ("nv002", MAT_KHAU.upper(), "Sai tên đăng nhập hoặc mật khẩu"),
    ("khong-co", MAT_KHAU, "Sai tên đăng nhập hoặc mật khẩu"), ("may-thu-ngan", MAT_KHAU, "Sai tên đăng nhập hoặc mật khẩu"),
], ids=["thieu-ten", "thieu-mk", "sai-mk", "mk-sai-hoa-thuong", "khong-ton-tai", "tai-khoan-may"])
def test_dang_nhap_ca_nhan_sai(phien, ten, mk, bao):
    page = phien()
    d = DangNhap(page).mo()
    d.ca_nhan(ten, mk)
    expect(d.loi).to_have_text(bao)
    _o_man(page, "F1.0.1")
    assert page.evaluate("localStorage.getItem('sq-token')") is None


def test_dang_nhap_sai_roi_dung_vao_duoc(phien):
    page = phien()
    d = DangNhap(page).mo()
    d.ca_nhan("nv002", "sai-mat-khau")
    expect(d.loi).to_be_visible()
    d.ca_nhan("nv002", MAT_KHAU)
    _o_man(page, "F1.1.1")


def test_tai_khoan_bi_khoa_khong_dang_nhap_duoc(phien, nv):
    id_ = nv.may.gt("SELECT id FROM tai_khoan WHERE ten_dang_nhap = 'nv007'")
    nv.goi(CHU_QUAN, "POST", f"/quan-tri/tai-khoan/{id_}/khoa", {"lyDo": "Thử khóa"})
    page = phien()
    d = DangNhap(page).mo()
    d.ca_nhan("nv007", MAT_KHAU)
    expect(d.loi).to_contain_text("đã khóa")


def test_mo_thang_man_roi_dang_nhap_thi_ve_dung_man_do(phien):
    page = phien()
    page.goto("/man-hinh/F1-6-7")
    page.get_by_role("link", name="Đăng nhập", exact=True).click()
    DangNhap(page).ca_nhan("nv002", MAT_KHAU)
    _o_man(page, "F1.6.7")


# ------------------------------------------------------------------ tài khoản máy
@pytest.mark.parametrize("nd,home,ten", [(THU_NGAN_BAN, "F1.1.1", "Đặng Thu Hằng"), (PHUC_VU_T1, "F1.2.1", "Trần Văn Nam"), (BEP, "F1.2.4", "Lương Văn Bình"),
                                         (BAR, "F1.2.4", "Ngô Thị Lan"), (KHO, "F1.4.11", "Vũ Văn Hải")], ids=lambda x: getattr(x, "vai", None))
def test_mo_may_va_nhan_may_bang_pin(phien, nd, home, ten):
    page = phien()
    d = DangNhap(page).mo()
    d.mo_may(nd.vai, nd.thiet_bi, MAT_KHAU)
    d.nhan_may(nd.truc, PIN)
    _o_man(page, home)
    expect(Khung(page).nguoi).to_contain_text(ten)


def test_may_cham_cong_mo_thang_khong_can_nguoi_truc(phien):
    page = phien()
    DangNhap(page).mo().mo_may("chamcong", CHAM_CONG.thiet_bi, MAT_KHAU)
    _o_man(page, "F1.6.6")


@pytest.mark.parametrize("thiet_bi,mk,bao", [("DEV-POS-01", "", "Nhập mật khẩu của máy."), ("  ", MAT_KHAU, "Nhập mã thiết bị."),
                                             ("DEV-POS-01", "sai", "Sai tên đăng nhập hoặc mật khẩu"), ("DEV-LA-99", MAT_KHAU, "Thiết bị chưa được đăng ký"),
                                             ("DEV-TAB-T1", MAT_KHAU, "Thiết bị chưa được đăng ký")],
                         ids=["thieu-mk", "thieu-thiet-bi", "sai-mk", "thiet-bi-la", "thiet-bi-cua-may-khac"])
def test_mo_may_sai(phien, thiet_bi, mk, bao):
    page = phien()
    d = DangNhap(page).mo()
    d.mo_may("thungan", thiet_bi, mk)
    expect(d.loi).to_contain_text(bao)
    expect(page.locator("#sd")).to_have_count(0)


def test_chi_chon_duoc_nguoi_co_ca_cung_vi_tri(phien):
    """QT-NV-07: máy thu ngân lúc 20:00 chỉ có hai thu ngân ca B; thu ngân ca A đã hết ca, vị trí khác không có tên."""
    page = phien()
    DangNhap(page).mo().mo_may("thungan", "DEV-POS-01", MAT_KHAU)
    ten = page.locator("#sd option")
    expect(ten.filter(has_text="Đặng Thu Hằng")).to_have_count(1)
    expect(ten.filter(has_text="Lê Thị Hoa")).to_have_count(1)
    expect(ten.filter(has_text="Thu ngân")).to_have_count(2)      # thu ngân ca A đã hết ca
    expect(ten.filter(has_text="Phục vụ")).to_have_count(0)


@pytest.mark.parametrize("may", [{"gio": "2026-11-15 00:10:00"}], indirect=True)
def test_danh_sach_dong_quan_chi_nhan_may_dung_viec_duoc_giao(phien):
    """QT-NV-07: sau giờ ca, chỉ người có tên trong danh sách đóng quán với việc tương ứng mới nhận được máy thu ngân.
    Danh sách 14/11: Hoa thanh toán và chốt ca; pha chế kiểm kê; bếp trưởng hủy hàng tươi."""
    page = phien()
    DangNhap(page).mo().mo_may("thungan", "DEV-POS-01", MAT_KHAU)
    ten = page.locator("#sd option")
    expect(ten.filter(has_text="Lê Thị Hoa")).to_have_count(1)
    expect(ten.filter(has_text="Pha chế")).to_have_count(0)
    expect(ten.filter(has_text="Bếp trưởng")).to_have_count(0)


@pytest.mark.parametrize("pin,bao", [("", "PIN gồm 4–6 chữ số."), ("123", "PIN gồm 4–6 chữ số."), ("1234", "Sai tên đăng nhập hoặc mã PIN"),
                                     ("654321", "Sai tên đăng nhập hoặc mã PIN")], ids=["trong", "3-so", "4-so-sai", "6-so-sai"])
def test_pin_nhan_may_sai(phien, nv, pin, bao):
    page = phien()
    d = DangNhap(page).mo()
    truoc = nv.dem("luot_truc_may")
    d.mo_may("thungan", "DEV-POS-01", MAT_KHAU)
    d.nhan_may("nv006", pin)
    expect(d.loi).to_have_text(bao)
    assert nv.dem("luot_truc_may") == truoc


@pytest.mark.parametrize("pin", ["2468", "24680"])
def test_pin_4_va_5_so_dung_thi_nhan_duoc_may(phien, nv, pin):
    t = nv.may.goi("POST", "/auth/dang-nhap", {"tenDangNhap": "nv006", "matKhau": MAT_KHAU})["token"]
    nv.may.goi("POST", "/auth/doi-pin", {"matKhau": MAT_KHAU, "maPinMoi": pin}, t)
    page = phien()
    d = DangNhap(page).mo()
    d.mo_may("thungan", "DEV-POS-01", MAT_KHAU)
    d.nhan_may("nv006", pin)
    _o_man(page, "F1.1.1")
    expect(Khung(page).nguoi).to_have_text("Lê Thị Hoa")


def test_o_pin_chi_nhan_so_va_toi_da_6_ky_tu(phien):
    page = phien()
    DangNhap(page).mo().mo_may("thungan", "DEV-POS-01", MAT_KHAU)
    page.locator("#spin").press_sequentially("1a2b3c45678")
    expect(page.locator("#spin")).to_have_value("123456")


def test_doi_nguoi_truc_doi_luon_quyen_xep_ban(phien, nv):
    """Ví dụ của QT-NV-07: Hoa (thanh toán) không xếp được bàn; đổi người trực sang Hằng thì xếp được."""
    page = phien(THU_NGAN_TT)
    m, k = SoDoBan(page).mo(), Khung(page)
    m.chon("B03", 2)
    expect(m.nut_xep).to_be_disabled()
    k.chon_nguoi_truc("Đặng Thu Hằng")
    k.nhap_pin_nhan("000000")
    expect(page.locator(".tb-pop.show .errmsg")).to_contain_text("Sai")
    expect(k.nguoi).to_have_text("Lê Thị Hoa")
    k.nhap_pin_nhan(PIN)
    expect(k.nguoi).to_have_text("Đặng Thu Hằng")
    m.xep()
    expect(m.the_ban).to_contain_text("Đã xếp 2 khách vào B03")
    nguoi_mo = nv.may.gt("SELECT nguoi_mo_id FROM don_goi_mon ORDER BY id DESC LIMIT 1")
    assert nguoi_mo == 5, "Chứng từ phải ghi người trực là người thực hiện"


# ------------------------------------------------------------------ điều kiện về ca (QT-NV-04)
def test_quan_ly_ngoai_gio_ca_khong_xep_duoc_phong(phien, nv):
    page = phien(QUAN_LY_A)                 # ca A kết thúc 16:00, giờ hệ thống 20:00
    m = SoDoBan(page).mo().chon("P01", 6)
    m.xep()
    expect(m.the_ban).to_contain_text("Ngoài giờ ca của bạn")
    assert nv.trang_thai_ban("P01") == "Trống"


@pytest.mark.parametrize("may", [{"gio": "2026-11-15 20:00:00"}], indirect=True)
def test_quan_ly_chua_cham_cong_vao_khong_thao_tac_duoc(phien, nv, may):
    page = phien(QUAN_LY_B)
    m = SoDoBan(page).mo().chon("P01", 6)
    m.xep()
    expect(m.the_ban).to_contain_text("chưa chấm công vào ca này")
    assert nv.trang_thai_ban("P01") == "Trống"


# ------------------------------------------------------------------ đăng xuất, hết phiên
def test_dang_xuat_roi_bam_quay_lai_khong_xem_duoc(phien):
    page = phien()
    DangNhap(page).mo().ca_nhan("nv002", MAT_KHAU)
    _o_man(page, "F1.1.1")
    Khung(page).dang_xuat()
    page.go_back()
    expect(page.get_by_role("heading", name="Cần đăng nhập")).to_be_visible()


def test_dang_xuat_may_dong_luot_truc(phien, nv):
    page = phien(THU_NGAN_BAN)
    SoDoBan(page).mo()
    with page.expect_response("**/auth/may/giao-may"):
        Khung(page).dang_xuat()
    assert nv.dem("luot_truc_may", "thiet_bi_id = 1 AND gio_giao IS NULL") == 0


def test_token_hong_dua_ve_dang_nhap(phien):
    page = phien(QUAN_LY_B)
    SoDoBan(page).mo()
    page.evaluate("localStorage.setItem('sq-token', 'abc.def')")
    page.reload()
    expect(page.get_by_role("heading", name="Cần đăng nhập")).to_be_visible()


def test_bo_tich_ghi_nho_thi_dong_trinh_duyet_phai_dang_nhap_lai(phien, new_context, may):
    page = phien()
    d = DangNhap(page).mo()
    page.get_by_label("Ghi nhớ đăng nhập").uncheck()
    d.ca_nhan("nv002", MAT_KHAU)
    _o_man(page, "F1.1.1")
    # Đóng rồi mở lại trình duyệt: localStorage còn, sessionStorage mất
    lai = new_context(base_url=may.web, storage_state=page.context.storage_state()).new_page()
    lai.goto("/man-hinh/F1-1-1")
    expect(lai.get_by_role("heading", name="Cần đăng nhập")).to_be_visible()


def test_bo_tich_ghi_nho_tai_lai_trang_van_con_phien_con_tab_moi_phai_dang_nhap(phien):
    page = phien()
    d = DangNhap(page).mo()
    page.get_by_label("Ghi nhớ đăng nhập").uncheck()
    d.ca_nhan("nv002", MAT_KHAU)
    _o_man(page, "F1.1.1")
    page.reload()
    expect(Khung(page).nguoi).to_contain_text("Đỗ Minh Tuấn")
    tab = page.context.new_page()
    tab.goto("/man-hinh/F1-1-1")
    expect(tab.get_by_role("heading", name="Cần đăng nhập")).to_be_visible()
    page.reload()                                                             # tab chưa đăng nhập không được xóa phiên của tab kia
    expect(Khung(page).nguoi).to_contain_text("Đỗ Minh Tuấn")


def test_bo_tich_ghi_nho_van_khoa_man_va_tab_khac_khong_go_duoc_khoa(phien):
    page = phien()
    page.clock.install()
    d = DangNhap(page).mo()
    page.get_by_label("Ghi nhớ đăng nhập").uncheck()
    d.ca_nhan("nv002", MAT_KHAU)
    k = Khung(page)
    expect(k.nguoi).to_be_visible()
    page.clock.run_for(16 * 60_000)
    expect(k.man_khoa).to_be_visible()
    tab = page.context.new_page()
    tab.goto("/man-hinh/F1-1-1")
    expect(tab.get_by_role("heading", name="Cần đăng nhập")).to_be_visible()
    page.reload()
    expect(k.man_khoa).to_be_visible()

# ------------------------------------------------------------------ đổi mật khẩu
@pytest.mark.parametrize("moi,lai,bao", [
    ("abcdef1", None, "ít nhất 8 ký tự"), ("12345678", None, "cả chữ và số"), ("abcdefgh", None, "cả chữ và số"),
    (MAT_KHAU, None, "khác mật khẩu cũ"), ("matkhau2026", "matkhau2027", "chưa khớp"),
], ids=["7-ky-tu", "chi-so", "chi-chu", "trung-cu", "nhap-lai-sai"])
def test_doi_mat_khau_khong_hop_le_thi_khoa_nut(phien, moi, lai, bao):
    page = phien(QUAN_LY_B)
    page.goto("/man-hinh/F1-0-1#doi-mat-khau")
    d = DangNhap(page)
    expect(d.doi_mat_khau(MAT_KHAU, moi, lai)).to_be_disabled()
    expect(d.loi_mk).to_contain_text(bao)


def test_doi_mat_khau_sai_mat_khau_hien_tai(phien):
    page = phien(QUAN_LY_B)
    page.goto("/man-hinh/F1-0-1#doi-mat-khau")
    d = DangNhap(page)
    d.doi_mat_khau("khong-dung-1", "matkhau2026").click()
    expect(d.loi_mk).to_contain_text("Mật khẩu hiện tại không đúng")


def test_doi_mat_khau_8_ky_tu_thanh_cong_va_phien_cu_mat_hieu_luc(phien, new_context, may):
    page, may_khac = phien(QUAN_LY_B), phien(QUAN_LY_B)
    SoDoBan(may_khac).mo()
    page.goto("/man-hinh/F1-0-1#doi-mat-khau")
    DangNhap(page).doi_mat_khau(MAT_KHAU, "abcdefg1").click()
    expect(page.locator(".pw-panel .b-success")).to_contain_text("Đã đổi mật khẩu")
    may_khac.reload()
    expect(may_khac.get_by_role("heading", name="Cần đăng nhập")).to_be_visible()
    d = DangNhap(phien())
    d.mo().ca_nhan("nv002", MAT_KHAU)
    expect(d.loi).to_contain_text("Sai tên đăng nhập hoặc mật khẩu")
    d.ca_nhan("nv002", "abcdefg1")
    _o_man(d.page, "F1.1.1")


# ------------------------------------------------------------------ tự khóa sau 15 phút (NFR-02)
def _mo_co_dong_ho(phien, nd, ma: str):
    page = phien(nd)
    page.clock.install()
    page.goto("/man-hinh/" + ma)
    expect(Khung(page).nguoi).to_be_visible()
    page.mouse.move(300, 300)
    return page, Khung(page)


@pytest.mark.parametrize("nd,ma", [(THU_NGAN_BAN, "F1-1-1"), (PHUC_VU_T1, "F1-2-1"), (KHO, "F1-4-11"), (QUAN_LY_B, "F1-1-1")], ids=["thungan", "phucvu", "kho", "quanly"])
def test_tu_khoa_dung_15_phut_va_mo_lai_bang_pin(phien, nd, ma):
    page, k = _mo_co_dong_ho(phien, nd, ma)
    page.clock.run_for(14 * 60_000)
    expect(k.man_khoa).to_have_count(0)
    page.clock.run_for(61_000)
    expect(k.man_khoa).to_be_visible()
    expect(page.locator(".app-main")).to_be_hidden()
    k.mo_khoa("999999")
    expect(k.man_khoa).to_contain_text("Sai mã PIN")
    k.mo_khoa(PIN)
    expect(k.man_khoa).to_have_count(0)
    expect(page.locator(".app-main")).to_be_visible()


@pytest.mark.parametrize("nd", [BEP, BAR], ids=["bep", "bar"])
def test_man_bep_va_bar_khong_tu_khoa(phien, nd):
    page, k = _mo_co_dong_ho(phien, nd, "F1-2-4")
    page.clock.run_for(20 * 60_000)
    expect(k.man_khoa).to_have_count(0)
    expect(page.locator(".app-main")).to_be_visible()


def test_thao_tac_thi_dem_lai_15_phut(phien):
    page, k = _mo_co_dong_ho(phien, THU_NGAN_BAN, "F1-1-1")
    page.clock.run_for(14 * 60_000)
    page.mouse.move(500, 400)
    page.clock.run_for(14 * 60_000)
    expect(k.man_khoa).to_have_count(0)
    page.clock.run_for(2 * 60_000)
    expect(k.man_khoa).to_be_visible()


def test_tai_lai_trang_khong_lot_qua_man_khoa(phien):
    """Máy đã khóa thì tải lại trang không được bỏ qua bước nhập PIN (QT-NV-07: mở lại bằng PIN của người trực)."""
    page, k = _mo_co_dong_ho(phien, THU_NGAN_BAN, "F1-1-1")
    page.clock.run_for(16 * 60_000)
    expect(k.man_khoa).to_be_visible()
    page.reload()
    expect(k.nguoi).to_be_visible()
    expect(k.man_khoa).to_be_visible()

def test_mo_tab_moi_khi_dang_khoa_van_phai_nhap_pin_va_mo_khoa_o_mot_tab_thi_tab_kia_mo_theo(phien):
    page, k = _mo_co_dong_ho(phien, THU_NGAN_BAN, "F1-1-1")
    page.clock.run_for(16 * 60_000)
    expect(k.man_khoa).to_be_visible()
    tab = page.context.new_page()
    tab.goto("/man-hinh/F1-1-2")
    k2 = Khung(tab)
    expect(k2.man_khoa).to_be_visible()
    k2.mo_khoa(PIN)
    expect(k2.man_khoa).to_have_count(0)
    expect(k.man_khoa).to_have_count(0)


@pytest.mark.parametrize("phut,khoa", [(14, False), (16, True)])
def test_dong_tab_roi_mo_lai_van_tinh_thoi_gian_khong_thao_tac(phien, phut, khoa):
    page, _ = _mo_co_dong_ho(phien, QUAN_LY_B, "F1-1-1")
    page.goto("about:blank")
    page.clock.run_for(phut * 60_000)
    page.goto("/man-hinh/F1-1-1")
    k = Khung(page)
    expect(k.nguoi).to_be_visible()
    expect(k.man_khoa).to_have_count(1 if khoa else 0)


def test_mo_may_ma_chua_nhap_pin_thi_khong_go_khoa(phien):
    """Biết mật khẩu của máy nhưng không có PIN của người trực thì chưa vượt được màn khóa."""
    page, k = _mo_co_dong_ho(phien, THU_NGAN_BAN, "F1-1-1")
    page.clock.run_for(16 * 60_000)
    expect(k.man_khoa).to_be_visible()
    d = DangNhap(page).mo()
    d.mo_may("thungan", "DEV-POS-01", MAT_KHAU)
    expect(page.locator("#spin")).to_be_visible()
    page.goto("/man-hinh/F1-1-1")
    expect(k.man_khoa).to_be_visible()


def test_bo_tich_giu_dang_nhap_khi_mo_may_khong_lam_mat_khoa(phien):
    """Như ca trên nhưng bỏ tích "Giữ đăng nhập": phiên chuyển sang chỉ dùng trong tab, cờ khóa phải đi theo."""
    page, k = _mo_co_dong_ho(phien, THU_NGAN_BAN, "F1-1-1")
    page.clock.run_for(16 * 60_000)
    expect(k.man_khoa).to_be_visible()
    d = DangNhap(page).mo()
    page.get_by_role("button", name="Máy của quán").click()
    page.get_by_label("Giữ đăng nhập trên máy này").uncheck()
    d.mo_may("thungan", "DEV-POS-01", MAT_KHAU)
    expect(page.locator("#spin")).to_be_visible()
    page.evaluate("history.pushState({}, '', '/man-hinh/F1-1-1')")
    page.evaluate("dispatchEvent(new PopStateEvent('popstate'))")
    expect(k.man_khoa).to_be_visible()

def test_dang_nhap_lai_sau_khi_khoa_thi_khong_con_khoa(phien):
    page, k = _mo_co_dong_ho(phien, QUAN_LY_B, "F1-1-1")
    page.clock.run_for(16 * 60_000)
    k.man_khoa.get_by_role("link", name="Đăng xuất").click()
    DangNhap(page).ca_nhan("nv002", MAT_KHAU)
    _o_man(page, "F1.1.1")
    expect(k.nguoi).to_be_visible()
    expect(k.man_khoa).to_have_count(0)
