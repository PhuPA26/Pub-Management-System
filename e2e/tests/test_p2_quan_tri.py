"""P2. Quản trị (F1.0.2 – 0.6), chương trình giảm giá, phụ thu, ngày lễ (F1.5.10, F1.5.11)."""
from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from ho_tro.may_chu import MAT_KHAU, PIN, LoiHttp
from ho_tro.nghiep_vu import BIA, CHU_QUAN, CHAM_CONG, GA, LAU, NHAN_VIEN
from pages.co_so import Man


def _man(page: Page, ma: str, ts: str = "") -> Man:
    m = Man(page)
    m.ma = ma
    return m.mo(ts)


@pytest.fixture
def chu(phien):
    """Mở một màn bằng tài khoản chủ quán."""
    return lambda ma, ts="": _man(phien(CHU_QUAN), ma, ts)


# ------------------------------------------------------------------ F1.0.2 tài khoản
def _nhan_vien_moi(nv) -> dict:
    return nv.goi(CHU_QUAN, "POST", "/nhan-vien/ho-so", {"hoTen": "Lý Thị E2E", "viTriId": 4, "hinhThuc": "Chính thức", "ngayVaoLam": "2026-11-14"})


@pytest.mark.parametrize("mk,mo_nut,duoc", [("abcde12", False, False), ("abcdef12", True, True), ("abcdefgh", True, False)], ids=["7-ky-tu", "8-ky-tu", "khong-co-so"])
def test_tao_tai_khoan_theo_do_dai_mat_khau(chu, nv, mk, mo_nut, duoc):
    _nhan_vien_moi(nv)
    m = chu("F1.0.2")
    m.nut("Tạo tài khoản cá nhân").click()
    h = m.hop()
    m.chon(m.o("Nhân viên", h), "NV014")
    m.dien("Mật khẩu tạm", mk, h)
    m.dien("Mã PIN tạm", "4321", h)
    h.get_by_label("Phục vụ", exact=True).check()
    tao = m.nut("Tạo tài khoản", h)
    if not mo_nut:
        expect(tao).to_be_disabled()
        return
    tao.click()
    if duoc:
        m.bao("Đã tạo tài khoản nv014")
        nv.may.goi("POST", "/auth/dang-nhap", {"tenDangNhap": "nv014", "matKhau": mk})
    else:
        m.bao_loi(re.compile("số"))
        assert nv.dem("tai_khoan", "ten_dang_nhap = 'nv014'") == 0


def test_khoa_tai_khoan_ngat_phien_dang_mo_roi_mo_khoa(chu, phien, nv, may):
    n = _man(phien(NHAN_VIEN), "F1.6.8")
    expect(n.page.get_by_role("heading", name="Trần Văn Nam")).to_be_visible()
    m = chu("F1.0.2")
    m.muc("nv007").click()
    m.nut("Khóa tài khoản").click()
    expect(m.hop().get_by_role("button", name="Khóa", exact=True)).to_be_disabled()
    m.xac_nhan("Khóa", "Nghi lộ mật khẩu")
    m.bao("Đã khóa nv007")
    n.page.reload()
    expect(n.page.get_by_role("heading", name="Cần đăng nhập")).to_be_visible()
    than = {"tenDangNhap": "nv007", "matKhau": MAT_KHAU}
    with pytest.raises(LoiHttp, match="nhận 4"):
        may.goi("POST", "/auth/dang-nhap", than)
    m.nut("Mở khóa").click()
    m.bao("Đã mở khóa nv007")
    may.goi("POST", "/auth/dang-nhap", than)


def test_chu_quan_khong_tu_khoa_tu_bo_vai(chu, nv):
    m = chu("F1.0.2")
    m.muc("nv001").click()
    m.nut("Khóa tài khoản").click()
    m.xac_nhan("Khóa", "Thử")
    m.bao_loi("Không tự khóa tài khoản của chính mình")
    m.hop().get_by_role("button", name="Đóng").first.click()
    m.page.locator(".checklist").get_by_label(re.compile("^Chủ quán")).uncheck()
    expect(m.nut("Lưu vai trò")).to_be_disabled()          # không còn vai trò nào
    m.page.locator(".checklist").get_by_label(re.compile("^Quản lý ca")).check()
    m.nut("Lưu vai trò").click()
    m.bao_loi("Không tự bỏ vai trò chủ quán")


@pytest.mark.parametrize("pin,duoc", [("123", False), ("9876", True), ("987654", True)], ids=["3-so", "4-so", "6-so"])
def test_dat_lai_pin(chu, nv, pin, duoc):
    m = chu("F1.0.2")
    m.muc("nv006").click()
    m.nut("Đặt lại mật khẩu, PIN").click()
    m.dien("Mã PIN mới", pin, m.hop())
    m.nut("Đặt lại", m.hop()).click()
    m.bao("Đã đặt lại cho nv006") if duoc else m.bao_loi(re.compile("4"))

    def pin_dung(p):
        """Chấm ra bằng PIN: sai PIN thì máy trả SAI_DANG_NHAP, đúng PIN thì qua được bước kiểm PIN."""
        try:
            nv.goi(CHAM_CONG, "POST", "/nhan-vien/cham-cong", {"tenDangNhap": "nv006", "maPin": p, "kieu": "ra"})
        except LoiHttp as e:
            return "SAI_DANG_NHAP" not in str(e)
        return True
    assert pin_dung(pin if duoc else PIN)
    assert pin_dung(PIN) is not duoc


def test_go_thiet_bi_thi_may_khong_dang_nhap_duoc(chu, nv, may):
    tb = may.sql("SELECT ma, ten FROM thiet_bi WHERE ma_dinh_danh = 'DEV-POS-02'")[0]
    m = chu("F1.0.2")
    m.page.locator("[role=tab], .tabs a, .tabs button").filter(has_text="Máy của quán").click()
    m.muc("may-thu-ngan").click()
    m.page.get_by_role("switch", name="Dùng " + tb["ma"]).click()
    m.bao("Đã gỡ " + tb["ten"])
    with pytest.raises(LoiHttp, match="nhận 4"):
        may.goi("POST", "/auth/may", {"may": "may-thu-ngan", "maDinhDanh": "DEV-POS-02", "matKhau": MAT_KHAU})
    may.goi("POST", "/auth/may", {"may": "may-thu-ngan", "maDinhDanh": "DEV-POS-01", "matKhau": MAT_KHAU})


# ------------------------------------------------------------------ F1.0.3 khu vực, bàn
def test_them_ban_tu_danh_so_va_co_ma_qr(chu, nv):
    m = chu("F1.0.3")
    m.muc("Tầng 1").click()
    m.nut("Thêm bàn").click()
    m.dien("Số chỗ tiêu chuẩn", 0, m.hop())
    expect(m.nut("Lưu", m.hop())).to_be_disabled()
    m.dien("Số chỗ tiêu chuẩn", 8, m.hop())
    m.nut("Lưu", m.hop()).click()
    m.bao("Đã thêm bàn B17")
    b = nv.may.sql("SELECT so_cho, trang_thai, ma_qr FROM ban WHERE ma = 'B17'")[0]
    assert (b["so_cho"], b["trang_thai"]) == (8, "Trống") and b["ma_qr"]


def test_ban_dang_co_khach_khong_ngung_duoc(chu, nv):
    nv.mo_ban("B05")
    m = chu("F1.0.3")
    m.muc("Tầng 1").click()
    m.dong("B05", "Đang phục vụ").get_by_role("button", name="Sửa").click()
    m.hop().get_by_label("Đang dùng").uncheck()
    m.nut("Lưu", m.hop()).click()
    m.bao_loi("chưa ngừng dùng được")


def test_khu_con_ban_khong_ngung_duoc(chu, nv):
    m = chu("F1.0.3")
    m.muc("Tầng 1").click()
    m.page.get_by_role("switch", name="Đang dùng").click()
    m.bao_loi("Khu còn bàn đang dùng")
    assert nv.dem("khu_vuc", "dang_dung = 0") == 0


def test_tao_lai_ma_qr_thi_ma_cu_het_hieu_luc(chu, phien, nv):
    nv.mo_ban("B05")
    cu = nv.ma_qr("B05")
    m = chu("F1.0.3")
    m.muc("Tầng 1").click()
    m.nut(cu).click()
    m.nut("Tạo lại mã").click()
    m.page.get_by_role("dialog").last.get_by_role("button", name="Tạo lại", exact=True).click()
    m.bao("Đã tạo mã mới cho B05")
    moi = nv.ma_qr("B05")
    assert moi != cu
    k = _man(phien(None), "F1.8.5", "?ban=" + cu)
    expect(k.page.locator(".banner.b-danger, [role=alert]").first).to_be_visible()
    k.mo("?ban=" + moi)
    expect(k.page.locator(".dish").first).to_be_visible()


# ------------------------------------------------------------------ F1.0.4 ca, F1.0.5 phương thức
def test_doi_dinh_bien_lich_tuan_canh_bao_theo(chu, nv):
    m = chu("F1.0.4")
    o = m.page.get_by_label("Pha chế, Thường")
    expect(o).to_have_value("1")
    o.fill("2")
    m.nut("Lưu ca").click()
    m.bao("Đã lưu Ca B")
    l = _man(m.page, "F1.6.2")
    l.nut("Tuần này").click()
    l.nut("Pha chế").click()
    expect(l.page.locator(".cal").get_by_text("0 / 2").first).to_be_visible()


def test_doi_gio_ca_da_cong_bo_bi_chan(chu, nv):
    m = chu("F1.0.4")
    m.dien("Giờ bắt đầu", "17:00")
    m.nut("Lưu ca").click()
    m.bao_loi(re.compile("."))
    assert nv.may.gt("SELECT gio_bat_dau FROM ca_lam_viec WHERE ma = 'B'") == "16:00"


def test_them_ca_trung_ma(chu, nv):
    m = chu("F1.0.4")
    m.nut("Thêm ca").click()
    m.dien("Mã ca", "B", m.hop())
    m.dien("Tên ca", "Ca trùng", m.hop())
    m.nut("Lưu", m.hop()).click()
    m.bao_loi(re.compile("."))
    assert nv.dem("ca_lam_viec") == 4


def test_ngung_phuong_thuc_thi_khong_thu_duoc_bang_no(chu, nv):
    m = chu("F1.0.5")
    m.page.get_by_role("switch", name="Dùng Thẻ").click()
    m.bao("Ngừng dùng Thẻ")
    h = nv.lap_hd(nv.cho_thanh_toan("B05", {BIA: 1}))
    with pytest.raises(LoiHttp, match="nhận 4"):
        nv.tra(h, [{"phuongThucTtId": 3, "soTien": h["tongPhaiTra"], "maGiaoDich": "THE-E2E"}])
    m.page.get_by_role("switch", name="Dùng Thẻ").click()
    m.bao("Dùng lại Thẻ")
    nv.tra(h, [{"phuongThucTtId": 3, "soTien": h["tongPhaiTra"], "maGiaoDich": "THE-E2E"}])


def test_them_phuong_thuc(chu, nv):
    m = chu("F1.0.5")
    m.nut("Thêm phương thức").click()
    luu = m.nut("Lưu phương thức", m.hop())
    m.dien("Tên hiển thị", "Ví MoMo", m.hop())
    expect(luu).to_be_disabled()
    m.dien("Mã", "momo", m.hop())
    luu.click()
    m.bao("Đã lưu Ví MoMo")
    assert nv.dem("phuong_thuc_tt", "ma = 'MOMO' AND bat_buoc_ma_gd = 1") == 1


# ------------------------------------------------------------------ F1.0.6 tham số
@pytest.mark.parametrize("nhan,gt,duoc", [
    ("Dòng món chuyển vàng khi đã dùng", "0", False), ("Dòng món chuyển vàng khi đã dùng", "1", True), ("Dòng món chuyển vàng khi đã dùng", "99", True),
    ("Dòng món chuyển vàng khi đã dùng", "100", False), ("Tiền cọc decor", "100", True), ("Tiền cọc decor", "101", False),
    ("Làm tròn tiền giảm, phụ thu đến", "7", False), ("Giờ đóng bếp", "25:00", False), ("Giờ đóng bếp", "23:00", True), ("Giờ đóng cửa", "09:59", False),
], ids=["vang-0", "vang-1", "vang-99", "vang-100", "coc-100", "coc-101", "lam-tron-7", "gio-25", "gio-23", "dong-truoc-mo"])
def test_mien_gia_tri_tham_so(chu, nv, nhan, gt, duoc):
    m = chu("F1.0.6")
    m.dien(nhan, gt)
    m.nut("Lưu tham số (1)").click()
    if duoc:
        m.bao("Đã lưu 1 tham số")
        expect(m.the("Nhật ký sửa tham số").locator("tbody tr").first).to_contain_text(nhan)
    else:
        m.bao_loi(re.compile("."))
        expect(m.nut("Hủy thay đổi")).to_be_visible()


def test_mot_o_sai_thi_khong_luu_o_nao(chu, nv):
    m = chu("F1.0.6")
    m.dien("Thời gian giữ bàn sau giờ hẹn", "20")
    m.dien("Tiền cọc decor", "150")
    m.nut("Lưu tham số (2)").click()
    m.bao_loi("Tỷ lệ phần trăm phải từ 0 đến 100")
    assert nv.may.gt("SELECT gia_tri FROM tham_so WHERE ma = 'PHUT_GIU_DAT_BAN'") == "15"


def test_chay_tay_viec_tu_dong(chu):
    m = chu("F1.0.6")
    d = m.the("Việc hệ thống tự chạy").locator("tbody tr").first
    d.get_by_role("button", name="Chạy ngay").click()
    m.bao("Đã chạy:")
    expect(d).to_contain_text("Xong")


# ------------------------------------------------------------------ F1.5.10 chương trình giảm giá
def _ct(m: Man, muc, **o) -> None:
    m.nut("Thêm chương trình").click()
    expect(m.page.get_by_role("heading", name="Chương trình mới")).to_be_visible()
    m.dien("Mã", "KM-E2E")
    m.dien("Tên chương trình", "Giảm giá E2E")
    m.dien("Mức giảm", muc)
    for nhan, gt in o.items():
        m.dien({"toi_da": "Giảm tối đa", "toi_thieu": "Tạm tính tối thiểu", "tu": "Giờ từ", "den": "Giờ đến"}[nhan], gt)


@pytest.mark.parametrize("toi_thieu,giam", [(199_999, 20_000), (200_000, 20_000), (200_001, 0)], ids=["duoi", "bang", "tren"])
def test_nguong_tam_tinh_toi_thieu(chu, nv, toi_thieu, giam):
    """Hóa đơn 200.000 (Gà 180.000 + Coca 20.000), giảm 10%."""
    m = chu("F1.5.10")
    _ct(m, 10, toi_thieu=toi_thieu)
    m.nut("Lưu chương trình").click()
    m.bao("Đã lưu chương trình KM-E2E")
    h = nv.lap_hd(nv.cho_thanh_toan("B05", {GA: 1, 10: 1}))
    assert h["tongPhaiTra"] == 200_000 - giam


def test_giam_toi_da_va_chon_uu_dai_co_loi_nhat(chu, nv):
    """Hóa đơn 1.080.000: KM-11 giảm 5% = 54.000; chương trình mới 10% tối đa 50.000. Khách được 54.000 và chỉ một ưu đãi."""
    m = chu("F1.5.10")
    _ct(m, 10, toi_da=50_000)
    m.nut("Lưu chương trình").click()
    m.bao("Đã lưu chương trình")
    assert nv.lap_hd(nv.cho_thanh_toan("B05", {GA: 6}))["tongPhaiTra"] == 1_080_000 - 54_000
    assert nv.lap_hd(nv.cho_thanh_toan("B01", {GA: 5}))["tongPhaiTra"] == 900_000 - 50_000


@pytest.mark.parametrize("tu,den,ap", [("20:00", "21:00", True), ("20:30", "21:00", False), ("18:00", "19:59", False), ("22:00", "20:30", True)],
                         ids=["tu-20h00", "tu-20h30", "den-19h59", "qua-dem"])
def test_khung_gio_chuong_trinh(chu, nv, tu, den, ap):
    m = chu("F1.5.10")
    _ct(m, 10, tu=tu, den=den)
    m.nut("Lưu chương trình").click()
    m.bao("Đã lưu chương trình")
    assert nv.lap_hd(nv.cho_thanh_toan("B05", {GA: 1}))["tongPhaiTra"] == (162_000 if ap else 180_000)


def test_chuong_trinh_sai_bi_chan(chu, nv):
    m = chu("F1.5.10")
    _ct(m, 0)
    luu = m.nut("Lưu chương trình")
    expect(luu).to_be_disabled()
    m.dien("Mức giảm", 10)
    m.dien("Giờ từ", "14:00")
    expect(luu).to_be_disabled()                           # có giờ từ mà thiếu giờ đến
    m.dien("Giờ đến", "14:00")
    luu.click()
    m.bao_loi("Giờ từ và giờ đến phải khác nhau")
    m.dien("Giờ đến", "17:00")
    m.dien("Mức giảm", 101)
    if luu.is_enabled():
        luu.click()
        m.bao_loi(re.compile("."))
    assert nv.dem("chuong_trinh_giam_gia", "ma = 'KM-E2E'") == 0


def test_ket_thuc_som_chuong_trinh(chu, nv):
    m = chu("F1.5.10")
    m.muc("KM-11").click()
    m.nut("Kết thúc sớm").click()
    m.bao("Đã kết thúc sớm KM-11")
    assert nv.lap_hd(nv.cho_thanh_toan("B05", {GA: 6}))["tongPhaiTra"] == 1_080_000


# ------------------------------------------------------------------ F1.5.11 phụ thu, ngày lễ
def test_them_ngay_le_hom_nay_thi_hoa_don_co_phu_thu(chu, nv):
    m = chu("F1.5.11")
    m.nut("Thêm ngày lễ").click()
    m.dien("Ngày", "2026-11-14", m.hop())
    expect(m.nut("Lưu", m.hop())).to_be_disabled()
    m.dien("Tên ngày lễ", "Lễ E2E", m.hop())
    m.nut("Lưu", m.hop()).click()
    m.bao("Đã lưu ngày lễ Lễ E2E")
    assert nv.lap_hd(nv.cho_thanh_toan("B05", {GA: 1}))["tongPhaiTra"] == 198_000


def test_trung_ngay_le(chu, nv):
    m = chu("F1.5.11")
    m.nut("Thêm ngày lễ").click()
    m.dien("Ngày", "2027-01-01", m.hop())
    m.dien("Tên ngày lễ", "Trùng", m.hop())
    m.nut("Lưu", m.hop()).click()
    m.bao_loi("đã có")
    assert nv.may.gt("SELECT ten FROM ngay_le WHERE ngay = '2027-01-01'") == "Tết Dương lịch"


def test_xoa_ngay_le(chu, nv):
    m = chu("F1.5.11")
    expect(m.dong("Quốc khánh")).to_contain_text("Đã qua")
    expect(m.dong("Quốc khánh").get_by_role("button")).to_have_count(0)
    m.dong("Tết Dương lịch").get_by_role("button", name="Xóa").click()
    m.xac_nhan("Xóa")
    m.bao("Đã xóa ngày lễ")
    assert nv.dem("ngay_le") == 1


@pytest.mark.parametrize("muc,duoc", [(0, True), (100, True), (101, False)])
def test_muc_phu_thu_0_den_100(chu, nv, muc, duoc):
    m = chu("F1.5.11")
    m.dong("Phụ thu phòng riêng").get_by_role("button", name="Sửa").click()
    m.dien("Mức", muc, m.hop())
    m.nut("Lưu", m.hop()).click()
    m.bao("Đã lưu Phụ thu phòng riêng") if duoc else m.bao_loi(re.compile("100"))
    assert nv.may.gt("SELECT gia_tri FROM phu_thu WHERE ma = 'PT01'") == (muc if duoc else 10)


def test_tat_phu_thu_phong_rieng(chu, nv):
    m = chu("F1.5.11")
    m.page.get_by_role("switch", name="Áp dụng Phụ thu phòng riêng").click()
    m.bao("Đã tắt Phụ thu phòng riêng")
    assert nv.lap_hd(nv.cho_thanh_toan("P01", {LAU: 1}))["tongPhaiTra"] == 280_000
