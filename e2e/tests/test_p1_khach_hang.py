"""P1. Khách hàng: tài khoản, ví voucher, gọi món QR, hồ sơ, chính sách điểm, voucher (F1.8.1 – 8.3, 8.5 – 8.10; QT-KQ-01 – 08)."""
from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from ho_tro.nghiep_vu import BIA, CHU_QUAN, GA, LAU, PHUC_VU_T1, QUAN_LY_B, SDT_MAU, TEN, THU_NGAN_TT
from pages.ban_hang import BanKhuVuc, OrderBan
from pages.co_so import Man

SDT = "0966000111"


def _man(page: Page, ma: str, ts: str = "") -> Man:
    m = Man(page)
    m.ma = ma
    return m.mo(ts)


# ------------------------------------------------------------------ F1.8.1 đăng ký
class DangKy(Man):
    ma = "F1.8.1"

    def gui_ma(self, sdt: str = SDT) -> str:
        self.page.get_by_label("Số điện thoại", exact=True).fill(sdt)
        self.nut("Gửi mã xác nhận").click()
        o = self.page.get_by_text("Mã của bạn:")
        expect(o).to_be_visible()
        return re.search(r"Mã của bạn: (\d{6})", o.inner_text())[1]

    def khai(self, ma: str, ten="Khách E2E", pw="matkhau1", pw2=None, dong_y=True) -> None:
        for nhan, gt in (("Mã xác nhận", ma), ("Họ tên", ten), ("Mật khẩu", pw), ("Nhập lại mật khẩu", pw if pw2 is None else pw2)):
            self.page.get_by_label(nhan, exact=True).fill(gt)
        if dong_y:
            self.page.get_by_label("Tôi đồng ý điều khoản").check()

    def tao(self) -> None:
        self.nut("Tạo tài khoản").click()


@pytest.fixture
def dk(phien) -> DangKy:
    return DangKy(phien(None)).mo()


def test_dang_ky_thanh_cong_vao_trang_tai_khoan(dk, nv):
    dk.khai(dk.gui_ma())
    dk.tao()
    expect(dk.page.get_by_role("heading", name="Tài khoản của tôi")).to_be_visible()
    expect(dk.page.get_by_text("Hạng Thành viên", exact=True)).to_be_visible()
    assert nv.may.gt("SELECT mat_khau_bam FROM tai_khoan_khach WHERE sdt = ?", (SDT,)) != "matkhau1"


@pytest.mark.parametrize("sai,loi", [
    ({"pw": "matkha1"}, "ít nhất 8 ký tự"), ({"pw": "matkhauu"}, "cả chữ và số"), ({"pw": "12345678"}, "cả chữ và số"), ({"pw": "matkhau1", "pw2": "matkhau2"}, "chưa khớp"),
    ({"ten": "  "}, "Nhập họ tên"), ({"dong_y": False}, "đồng ý điều khoản"),
], ids=["mk-7-ky-tu", "mk-khong-so", "mk-khong-chu", "mk-khong-khop", "thieu-ten", "chua-dong-y"])
def test_dang_ky_thieu_dieu_kien(dk, nv, sai, loi):
    dk.khai(dk.gui_ma(), **sai)
    dk.tao()
    expect(dk.page.get_by_role("alert")).to_contain_text(loi)
    assert nv.dem("tai_khoan_khach", "sdt = ?", (SDT,)) == 0


@pytest.mark.parametrize("sdt,duoc", [("096600011", False), ("0966000111", True), ("09660001112", False), ("1966000111", False), ("0966 000 111", True)],
                         ids=["9-so", "10-so", "11-so", "khong-bat-dau-0", "co-dau-cach"])
def test_so_dien_thoai_moi_gui_duoc_ma(dk, sdt, duoc):
    dk.page.get_by_label("Số điện thoại", exact=True).fill(sdt)
    n = dk.nut("Gửi mã xác nhận")
    expect(n).to_be_enabled() if duoc else expect(n).to_be_disabled()


def test_dang_ky_sai_ma_otp(dk, nv):
    ma = dk.gui_ma()
    dk.khai(f"{(int(ma) + 1) % 1_000_000:06d}")
    dk.tao()
    expect(dk.page.get_by_role("alert")).to_be_visible()
    assert nv.dem("tai_khoan_khach", "sdt = ?", (SDT,)) == 0
    dk.page.get_by_label("Mã xác nhận", exact=True).fill(ma)
    dk.tao()
    expect(dk.page.get_by_role("heading", name="Tài khoản của tôi")).to_be_visible()


def test_ma_otp_het_han_sau_5_phut(dk, may, nv):
    ma = dk.gui_ma()
    phut = int(re.search(r"Mã dùng trong (\d+) phút", dk.page.get_by_text("Mã dùng trong").inner_text())[1])
    may.dat_gio(f"2026-11-14 20:{phut + 1:02d}:00")
    dk.khai(ma)
    dk.tao()
    expect(dk.page.get_by_role("alert")).to_be_visible()
    assert nv.dem("tai_khoan_khach", "sdt = ?", (SDT,)) == 0


def test_so_da_co_tai_khoan_khong_dang_ky_lai(dk, nv):
    dk.page.get_by_label("Số điện thoại", exact=True).fill(SDT_MAU)
    dk.nut("Gửi mã xác nhận").click()
    if dk.page.get_by_text("Mã của bạn:").or_(dk.page.get_by_role("alert")).first.inner_text().find("Mã của bạn") >= 0:
        dk.khai(re.search(r"(\d{6})", dk.page.get_by_text("Mã của bạn:").inner_text())[1])
        dk.tao()
    expect(dk.page.get_by_role("alert")).to_be_visible()
    assert nv.dem("tai_khoan_khach", "sdt = ?", (SDT_MAU,)) == 1


def test_khach_thu_ngan_tao_nhanh_dang_ky_giu_diem(dk, nv, phien):
    """QT-KQ-01: tài khoản chưa kích hoạt có sẵn điểm; khách đăng ký cùng số thì giữ điểm cũ."""
    o = nv.cho_thanh_toan("B05", {GA: 2})
    h = nv.lap_hd(o)
    nv.goi(THU_NGAN_TT, "POST", "/khach-hang/tao-nhanh", {"sdt": SDT})
    h = nv.lap_hd(o, sdt=SDT)
    nv.tra(h)
    dk.khai(dk.gui_ma())
    dk.tao()
    expect(dk.page.locator(".kpi").filter(has_text="Điểm hiện có").locator(".v")).to_have_text("36")


# ------------------------------------------------------------------ đăng nhập, quên mật khẩu
class DangNhapKhach(Man):
    ma = "F1.8.1"

    def vao(self, sdt: str, mk: str) -> None:
        self.page.get_by_label("Số điện thoại", exact=True).fill(sdt)
        self.page.get_by_label("Mật khẩu", exact=True).fill(mk)
        self.page.locator("form").get_by_role("button", name="Đăng nhập", exact=True).click()


def test_dang_nhap_dung_va_dang_xuat(phien, nv):
    nv.khach_moi(SDT)
    m = DangNhapKhach(phien(None)).mo("#dang-nhap")
    m.vao(SDT, "khach2026")
    expect(m.page.get_by_role("heading", name="Tài khoản của tôi")).to_be_visible()
    m.page.locator(".site-login").click()
    m.page.get_by_role("link", name="Đăng xuất").click()
    m.page.goto("/man-hinh/F1-8-2")
    expect(m.page.get_by_role("heading", name="Tài khoản của tôi")).to_have_count(0)


@pytest.mark.parametrize("sdt,mk", [(SDT, "sai12345"), ("0966999888", "khach2026")], ids=["sai-mat-khau", "so-chua-dang-ky"])
def test_dang_nhap_sai_bao_cung_mot_loi(phien, nv, sdt, mk):
    nv.khach_moi(SDT)
    m = DangNhapKhach(phien(None)).mo("#dang-nhap")
    m.vao(sdt, mk)
    expect(m.page.get_by_role("alert")).to_contain_text("Sai số điện thoại hoặc mật khẩu")


def test_quen_mat_khau(phien, nv):
    nv.khach_moi(SDT)
    p = phien(None)
    m = DangKy(p).mo("#dang-nhap")
    m.nut("Quên mật khẩu?").click()
    ma = m.gui_ma()
    p.get_by_label("Mã xác nhận", exact=True).fill(ma)
    o, nut = p.get_by_label("Mật khẩu mới"), m.nut("Đặt mật khẩu mới")
    o.fill("ngan1")
    nut.click()
    expect(p.get_by_role("alert")).to_be_visible()
    o.fill("matkhaumoi9")
    nut.click()
    expect(p.get_by_role("heading", name="Tài khoản của tôi")).to_be_visible()
    d = DangNhapKhach(phien(None)).mo("#dang-nhap")
    d.vao(SDT, "khach2026")
    expect(d.page.get_by_role("alert")).to_be_visible()
    d.vao(SDT, "matkhaumoi9")
    expect(d.page.get_by_role("heading", name="Tài khoản của tôi")).to_be_visible()


@pytest.mark.parametrize("ma", ["F1-8-2", "F1-8-3"])
def test_trang_thanh_vien_can_dang_nhap(phien, ma):
    p = phien(None)
    p.goto("/man-hinh/" + ma)
    expect(p.get_by_role("link", name=re.compile("Đăng nhập")).or_(p.get_by_role("button", name=re.compile("Đăng nhập"))).first).to_be_visible()
    expect(p.get_by_text("Điểm hiện có")).to_have_count(0)


# ------------------------------------------------------------------ F1.8.2, F1.8.3
def test_xoa_tai_khoan(phien, nv):
    k = nv.khach_moi(SDT)
    m = _man(phien(khach=k), "F1.8.2")
    m.page.get_by_role("link", name="Xóa tài khoản").click()
    xoa = m.nut("Xóa tài khoản")
    expect(xoa).to_be_disabled()
    m.page.get_by_label("Tôi hiểu điểm và voucher sẽ mất").check()
    m.page.get_by_label("Mật khẩu xác nhận xóa").fill("sai12345")
    xoa.click()
    m.bao_loi(re.compile("."))
    assert nv.dem("tai_khoan_khach", "sdt = ?", (SDT,)) == 1
    m.page.get_by_label("Mật khẩu xác nhận xóa").fill("khach2026")
    xoa.click()
    expect(m.page.locator(".site-login")).to_contain_text("Đăng nhập")
    assert nv.dem("tai_khoan_khach", "sdt = ?", (SDT,)) == 0
    d = DangNhapKhach(m.page).mo("#dang-nhap")
    d.vao(SDT, "khach2026")
    expect(d.page.get_by_role("alert")).to_be_visible()


def test_khach_thay_dung_so_diem_va_hang(phien, nv):
    m = _man(phien(khach=nv.khach_mau()), "F1.8.2")
    expect(m.page.locator(".kpi").filter(has_text="Điểm hiện có").locator(".v")).to_have_text("63")


def test_thieu_diem_khong_doi_duoc(phien, nv):
    m = _man(phien(khach=nv.khach_mau()), "F1.8.3")
    expect(m.page.get_by_text("Còn thiếu 37 điểm")).to_be_visible()
    expect(m.nut("Đổi")).to_be_disabled()


def test_doi_diem_lay_voucher_tru_dung_diem(phien, nv):
    """6 gà 1.080.000, KM-11 giảm 5% còn 1.026.000 → 102 điểm; 63 + 102 = 165, đổi 100 còn 65."""
    nv.ban_da_tra("B05", {GA: 6}, sdt=SDT_MAU)
    m = _man(phien(khach=nv.khach_mau()), "F1.8.3")
    diem = 165
    expect(m.page.locator(".lv")).to_have_text(f"{diem} điểm")
    m.nut("Đổi").click()
    m.xac_nhan("Đổi ngay")
    m.bao(re.compile("Đã đổi, voucher VC-"))
    expect(m.page.locator(".lv")).to_have_text(f"{diem - 100} điểm")
    expect(m.nut("Đổi")).to_be_disabled()
    v = nv.may.sql("SELECT han_dung, trang_thai FROM voucher ORDER BY id DESC LIMIT 1")[0]
    assert v == {"han_dung": "2026-12-14", "trang_thai": "Còn hiệu lực"}


# ------------------------------------------------------------------ F1.8.5 gọi món QR
class Qr(Man):
    ma = "F1.8.5"

    def mo_ban(self, ma_qr: str) -> "Qr":
        self.page.goto(f"{self.duong_dan}?ban={ma_qr}")
        return self

    def chon_mon(self, ten: str, sl: int = 1, nhom: str | None = None) -> None:
        if nhom:
            self.page.locator(".chip").filter(has_text=re.compile(f"^{nhom}$")).click()
        self.nut("Chọn " + ten).click()
        for _ in range(sl - 1):
            self.nut("Thêm " + ten).click()

    def gui(self) -> None:
        self.page.get_by_role("button", name=re.compile(r"^Gửi \d+ phần")).click()

    def tab(self, ten: str) -> None:
        self.page.locator(".qr-tabs a").filter(has_text=ten).click()


@pytest.fixture
def qr(phien, nv) -> Qr:
    nv.mo_ban("B05")
    return Qr(phien(None)).mo_ban(nv.ma_qr("B05"))


def test_qr_goi_mon_phuc_vu_xac_nhan_khach_thay(qr, phien, nv):
    """QT-KQ-08: món QR giữ tồn ngay, chờ phục vụ xác nhận, chưa tính vào tạm tính."""
    qr.chon_mon(TEN[BIA], 3, "Bia")
    qr.gui()
    qr.bao("Đã gửi 1 món, chờ phục vụ xác nhận")
    assert nv.may.gt("SELECT luong_dang_giu FROM v_ton_kha_dung WHERE nguyen_lieu_id = 1") == 3
    expect(qr.page.locator(".qr-cart")).to_contain_text("Tạm tính 0 đ")
    expect(qr.page.locator(".qr-cart")).to_contain_text("54.000 đ chờ xác nhận")
    o = OrderBan(phien(PHUC_VU_T1)).mo_ban("B05")
    o.nut(re.compile("^(Xác nhận|Nhận)")).first.click()
    qr.tab("Món đã gọi")
    expect(qr.page.locator(".ci").filter(has_text=TEN[BIA])).to_contain_text("Chờ làm", timeout=25_000)


def test_qr_khach_tu_huy_mon_cho_xac_nhan(qr, nv):
    qr.chon_mon(TEN[BIA], 2, "Bia")
    qr.gui()
    qr.tab("Món đã gọi")
    qr.nut("Hủy").click()
    qr.bao("Đã hủy món")
    assert nv.may.gt("SELECT luong_dang_giu FROM v_ton_kha_dung WHERE nguyen_lieu_id = 1") == 0


def test_qr_xem_chi_tiet_mon_roi_chon_ngay(qr, nv):
    """Mở chi tiết không làm mất món đang chọn; chọn được ngay trong hộp chi tiết."""
    qr.chon_mon(TEN[BIA], 2, "Bia")
    qr.page.locator(".chip").filter(has_text=re.compile("^Món chính$")).click()
    qr.nut("Xem chi tiết " + TEN[GA]).click()
    hop = qr.page.get_by_role("dialog")
    expect(hop).to_contain_text(nv.may.gt("SELECT mo_ta FROM mon WHERE id = ?", (GA,)))
    expect(hop).to_contain_text(re.compile(r"Chế biến trong khoảng \d+ phút"))
    hop.get_by_role("button", name="Chọn món này").click()
    expect(hop.locator(".stepper b")).to_have_text("1")
    qr.page.keyboard.press("Escape")
    expect(hop).to_have_count(0)
    expect(qr.page.get_by_role("button", name=re.compile("^Gửi 3 phần"))).to_be_visible()
    qr.gui()
    qr.bao("Đã gửi 2 món")


def test_qr_phuc_vu_tu_choi_khach_thay_ly_do(qr, phien, nv):
    qr.chon_mon(TEN[GA], 1, "Món chính")
    qr.gui()
    qr.bao("Đã gửi 1 món")
    d = nv.may.gt("SELECT max(id) FROM dong_order")
    nv.goi(PHUC_VU_T1, "POST", f"/order/dong/{d}/tu-choi-qr", {"lyDo": "Bếp hết gà"})
    qr.tab("Món đã gọi")
    expect(qr.page.get_by_text("không nhận được.")).to_be_visible(timeout=25_000)
    expect(qr.page.get_by_text("Bếp hết gà")).to_be_visible()


@pytest.mark.parametrize("sl", [49, 50, 51])
def test_qr_toi_da_50_phan_mot_mon(qr, sl):
    qr.chon_mon(TEN[GA], sl, "Món chính")
    expect(qr.page.locator(".dish").filter(has_text=TEN[GA]).locator(".stepper b")).to_have_text(str(min(sl, 50)))


@pytest.mark.parametrize("sl,duoc", [(10, True), (11, False)], ids=["dung-10", "qua-1"])
def test_qr_goi_qua_so_phan_con_lai(qr, nv, sl, duoc):
    qr.chon_mon(TEN[LAU], sl, "Lẩu")
    qr.gui()
    if duoc:
        qr.bao("Đã gửi 1 món")
    else:
        expect(qr.page.get_by_text("không đủ, còn 10 phần")).to_be_visible()
    assert nv.dem("dong_order", "mon_id = 7 AND nguon = 'QR'") == duoc


def test_qr_ban_chua_mo(phien, nv):
    q = Qr(phien(None)).mo_ban(nv.ma_qr("B01"))
    expect(q.page.get_by_text("Bàn B01 chưa được mở.")).to_be_visible()
    expect(q.page.locator(".dish .add").first).to_be_disabled()


def test_qr_ma_khong_ton_tai(phien):
    q = Qr(phien(None)).mo_ban("khong-co-ma-nay")
    expect(q.page.locator(".dish")).to_have_count(0)
    expect(q.page.locator(".banner.b-danger, [role=alert]").first).to_be_visible()


def test_qr_khong_co_ma(phien):
    q = Qr(phien(None)).mo()
    expect(q.page.get_by_role("heading", name="Quét mã QR trên bàn")).to_be_visible()


def test_qr_goi_thanh_toan_bao_phuc_vu_va_huy(qr, phien, nv):
    qr.tab("Gọi thanh toán")
    expect(qr.nut("Gọi nhân viên thanh toán")).to_be_disabled()       # chưa gọi món nào
    nv.goi_mon(nv.may.gt("SELECT max(id) FROM don_goi_mon"), {BIA: 1})
    expect(qr.nut("Gọi nhân viên thanh toán")).to_be_enabled(timeout=25_000)
    qr.nut("Gọi nhân viên thanh toán").click()
    expect(qr.page.get_by_text("Đã báo phục vụ khu Tầng 1")).to_be_visible()
    v = BanKhuVuc(phien(PHUC_VU_T1)).mo()
    expect(v.page.get_by_text("B05, Khách gọi thanh toán")).to_be_visible()
    qr.nut("Hủy yêu cầu").click()
    expect(qr.nut("Gọi nhân viên thanh toán")).to_be_visible()


def test_qr_ban_cho_thanh_toan_khong_goi_them(phien, nv):
    nv.cho_thanh_toan("B05", {BIA: 1})
    q = Qr(phien(None)).mo_ban(nv.ma_qr("B05"))
    expect(q.page.get_by_text("đang chờ thanh toán nên chưa gọi thêm được")).to_be_visible()
    expect(q.page.locator(".dish .add").first).to_be_disabled()


def test_qr_trang_cu_khong_goi_vao_order_nhom_khach_sau(qr, nv):
    """Khách nhóm trước còn giữ trang; bàn đã trả tiền, dọn, xếp nhóm mới. Trang cũ phải hết hiệu lực."""
    qr.chon_mon(TEN[BIA], 1, "Bia")
    o = nv.may.gt("SELECT max(id) FROM don_goi_mon")
    nv.goi_mon(o, {BIA: 1})
    nv.goi(PHUC_VU_T1, "POST", "/ban/B05/yeu-cau-thanh-toan")
    nv.tra(nv.lap_hd(o))
    nv.goi(PHUC_VU_T1, "POST", "/ban/B05/don-xong")
    moi = nv.mo_ban("B05")
    expect(qr.page.get_by_role("heading", name="Lượt gọi món đã kết thúc")).to_be_visible(timeout=25_000)
    assert nv.dem("dong_order", "don_goi_mon_id = ?", (moi,)) == 0


# ------------------------------------------------------------------ F1.8.6 hồ sơ khách
def test_chu_quan_khoa_roi_mo_khoa_khach(phien, nv):
    nv.khach_moi(SDT)
    m = _man(phien(CHU_QUAN), "F1.8.6")
    m.page.get_by_label("Tìm số điện thoại, tên, mã thành viên").fill(SDT)
    expect(m.page.get_by_text("1 khách")).to_be_visible()
    m.nut("Khóa tài khoản").click()
    expect(m.hop().get_by_role("button", name="Khóa", exact=True)).to_be_disabled()
    m.xac_nhan("Khóa", "Nghi dùng nhiều số ảo")
    m.bao("Đã khóa tài khoản")
    d = DangNhapKhach(phien(None)).mo("#dang-nhap")
    d.vao(SDT, "khach2026")
    expect(d.page.get_by_role("alert")).to_be_visible()
    m.nut("Mở khóa").click()
    m.bao("Đã mở khóa tài khoản")
    d.vao(SDT, "khach2026")
    expect(d.page.get_by_role("heading", name="Tài khoản của tôi")).to_be_visible()


def test_quan_ly_ca_chi_xem_ho_so_khach(phien):
    m = _man(phien(QUAN_LY_B), "F1.8.6")
    expect(m.page.get_by_role("heading", name="Sổ điểm")).to_be_visible()
    expect(m.nut("Khóa tài khoản")).to_have_count(0)


def test_loc_khach_khong_co_ket_qua(phien):
    m = _man(phien(CHU_QUAN), "F1.8.6")
    m.page.get_by_label("Tìm số điện thoại, tên, mã thành viên").fill("khong-co-ai")
    expect(m.page.get_by_text("0 khách")).to_be_visible()


# ------------------------------------------------------------------ F1.8.7 chính sách điểm
def test_lap_va_ban_hanh_chinh_sach_diem(phien, nv):
    m = _man(phien(CHU_QUAN), "F1.8.7")
    m.nut("Lập chính sách mới").click()
    m.dien("Số tiền được 1 điểm", 20_000)
    m.nut("Lưu bản nháp").click()
    m.bao("Đã lưu bản nháp")
    m.nut("Ban hành").click()
    m.xac_nhan("Ban hành")
    m.bao("Đã ban hành chính sách")
    expect(m.page.locator(".list .li.on")).to_contain_text("Sắp hiệu lực")
    h = nv.ban_da_tra("B05", {GA: 1}, sdt=SDT_MAU)                      # hôm nay vẫn 10.000 đ = 1 điểm
    assert nv.may.gt("SELECT so_diem FROM giao_dich_diem WHERE hoa_don_id = ? AND so_diem > 0", (h["id"],)) == 18


@pytest.mark.parametrize("bac,duoc", [("5000000", True), ("0", False), ("19999999", True), ("20000000", False)], ids=["binh-thuong", "bang-hang-truoc", "duoi-vang-1", "bang-vang"])
def test_nguong_hang_phai_tang_dan(phien, bac, duoc):
    m = _man(phien(CHU_QUAN), "F1.8.7")
    m.nut("Lập chính sách mới").click()
    m.page.get_by_label("Ngưỡng Bạc").fill(bac)
    n = m.nut("Lưu bản nháp")
    expect(n).to_be_enabled() if duoc else expect(n).to_be_disabled()


@pytest.mark.parametrize("ngay,duoc", [(0, False), (1, True), (28, True), (29, False)])
def test_ngay_xet_hang_1_den_28(phien, ngay, duoc):
    m = _man(phien(CHU_QUAN), "F1.8.7")
    m.nut("Lập chính sách mới").click()
    m.dien("Ngày xét hạng", ngay)
    n = m.nut("Lưu bản nháp")
    expect(n).to_be_enabled() if duoc else expect(n).to_be_disabled()


# ------------------------------------------------------------------ F1.8.8 mẫu voucher, F1.8.9 đợt phát, F1.8.10 báo cáo
def test_tao_mau_voucher_phan_tram(phien, nv):
    m = _man(phien(CHU_QUAN), "F1.8.8")
    m.nut("Thêm mẫu").click()
    tao, p = m.nut("Tạo mẫu"), m.page
    p.get_by_label("Tên mẫu").fill("Tri ân 15%")
    m.nut("Theo %").click()
    p.get_by_label("Mức giảm", exact=True).fill("101")
    expect(tao).to_be_disabled()
    p.get_by_label("Mức giảm", exact=True).fill("15")
    p.get_by_label("Giảm tối đa").fill("80000")
    tao.click()
    m.bao("Đã lưu mẫu voucher")
    assert nv.may.sql("SELECT loai_giam, muc_giam, giam_toi_da FROM mau_voucher WHERE ten = 'Tri ân 15%'")[0] == {"loai_giam": "%", "muc_giam": 15, "giam_toi_da": 80_000}


def test_mau_doi_diem_phai_co_so_diem(phien):
    m = _man(phien(CHU_QUAN), "F1.8.8")
    m.nut("Thêm mẫu").click()
    m.page.get_by_label("Tên mẫu").fill("Đổi 200 điểm")
    m.page.get_by_label("Mức giảm", exact=True).fill("120000")
    expect(m.nut("Tạo mẫu")).to_be_enabled()
    m.page.get_by_label("Nguồn phát").select_option("Đổi điểm")
    expect(m.nut("Tạo mẫu")).to_be_disabled()
    m.page.get_by_label("Số điểm cần đổi").fill("200")
    expect(m.nut("Tạo mẫu")).to_be_enabled()


def test_ngung_mau_doi_diem_thi_khach_khong_thay(phien, nv):
    m = _man(phien(CHU_QUAN), "F1.8.8")
    m.dong("MV01").click()
    m.nut("Ngừng dùng").click()
    m.bao("Đã ngừng dùng mẫu")
    k = _man(phien(khach=nv.khach_mau()), "F1.8.3")
    expect(k.page.get_by_text("Quán chưa mở đổi điểm.")).to_be_visible()


def test_phat_voucher_theo_dieu_kien_va_dich_danh(phien, nv):
    k = nv.khach_moi(SDT)
    m = _man(phien(CHU_QUAN), "F1.8.9")
    m.nut("Lập đợt phát").click()
    m.page.get_by_label("Hạn dùng").fill("2026-11-30")
    m.page.get_by_label("Chi tiêu từ").fill("999000000")
    m.nut("Lưu nháp và lọc khách").click()
    m.bao("0 khách thỏa điều kiện")
    expect(m.nut("Phát cho 0 khách")).to_be_disabled()
    m.page.get_by_label("Tìm khách để thêm").fill(SDT)
    m.nut("Tìm khách").click()
    m.nut("Thêm vào đợt").click()
    m.nut("Phát cho 1 khách").click()
    m.xac_nhan("Phát voucher")
    m.bao("Đã phát voucher cho 1 khách")
    v = _man(phien(khach=k), "F1.8.3")
    expect(v.page.locator(".voucher").filter(has_text="30/11/2026")).to_be_visible()


def test_sua_dieu_kien_phai_loc_lai_moi_phat_duoc(phien, nv):
    m = _man(phien(CHU_QUAN), "F1.8.9")
    m.nut("Lập đợt phát").click()
    m.nut("Lưu nháp và lọc khách").click()
    m.bao("khách thỏa điều kiện")
    phat = m.page.get_by_role("button", name=re.compile("^Phát cho"))
    expect(phat).to_be_enabled()
    m.page.get_by_label("Lời nhắn").fill("Đổi lời nhắn")
    expect(phat).to_be_disabled()
    expect(m.page.get_by_text("bấm Lưu và lọc lại trước khi phát")).to_be_visible()


def test_bao_cao_khach_hang(phien, nv):
    nv.ban_da_tra("B05", {GA: 1}, sdt=SDT_MAU)
    m = _man(phien(CHU_QUAN), "F1.8.10")
    m.page.get_by_label("Từ ngày").fill("2026-11-14")
    m.page.get_by_label("Đến ngày").fill("2026-11-14")
    kpi = m.page.locator(".kpi").filter(has_text="Doanh thu từ thành viên").locator(".v")
    dung = nv.may.gt("SELECT sum(tong_phai_tra) FROM v_hoa_don WHERE ngay_kd = '2026-11-14' AND tai_khoan_khach_id IS NOT NULL AND trang_thai = 'Đã thanh toán'")
    expect(kpi).to_have_text(f"{dung:,.0f}".replace(",", "."))


def test_bao_cao_khach_hang_khoang_nguoc(phien):
    m = _man(phien(CHU_QUAN), "F1.8.10")
    expect(m.page.locator(".kpi").first).to_be_visible()
    m.page.get_by_label("Từ ngày").fill("2026-12-31")
    expect(m.page.locator(".banner.b-danger, .errmsg, [role=alert]").first).to_be_visible()
