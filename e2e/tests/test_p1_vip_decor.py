"""P1. Phòng VIP, decor, duyệt hủy món, theo dõi ra món (F1.1.5 – F1.1.10, F1.2.3, F1.2.5, F1.4.9; QT-BG-02, 04, 09 – 12)."""
from __future__ import annotations

import base64
import re

import pytest
from playwright.sync_api import expect

from ho_tro.nghiep_vu import BAR, BEP, BIA, CHU_QUAN, GA, NGO, PHUC_VU_T1, PHUC_VU_T2, QUAN_LY_B, TEN, THU_NGAN_TT
from pages.ban_hang import OrderBan
from pages.co_so import Man, tien

ANH = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")


class DatPhong(Man):
    ma, tieu_de = "F1.1.5", "Đặt phòng VIP và yêu cầu decor"

    def lap(self, phong="P01", ngay="2026-11-16", gio="19:00", so=8, ten="Chị Lan E2E", sdt="0977000111", goi: str | None = None):
        self.nut("Lập đặt phòng mới").click()
        h = self.hop()
        self.chon(self.o("Phòng", h), phong)
        for nhan, gt in (("Khách", ten), ("Số điện thoại", sdt), ("Ngày hẹn", ngay), ("Giờ hẹn", gio), ("Số khách", so)):
            self.dien(nhan, gt, h)
        if goi:
            h.get_by_label("Có decor phòng").check()
            h.locator(".chip").filter(has_text=goi).click()
        return h.get_by_role("button", name="Lập đặt phòng")


def _man(page, ma: str, ts: str = "") -> Man:
    m = Man(page)
    m.ma = ma
    return m.mo(ts)


@pytest.fixture
def m(phien) -> DatPhong:
    return DatPhong(phien(QUAN_LY_B)).mo()


# ------------------------------------------------------------------ F1.1.5 lập, sửa, hủy
def test_dat_phong_khong_decor(m, nv):
    m.lap().click()
    m.bao(re.compile(r"Đã lập DP-\d{8}-\d+"))
    assert nv.dem("yeu_cau_decor", "dat_ban_id = (SELECT max(id) FROM dat_ban)") == 0


@pytest.mark.parametrize("goi,phi", [("Cơ bản", 300_000), ("Sinh nhật", 800_000), ("Sự kiện", 1_500_000)])
def test_dat_phong_kem_decor_coc_50_phan_tram(m, nv, goi, phi):
    m.lap(ngay="2026-11-18", goi=goi).click()
    m.bao(f"chờ cọc {tien(phi // 2)}")
    y = nv.may.sql("SELECT phi_decor, tien_coc, trang_thai FROM yeu_cau_decor ORDER BY id DESC LIMIT 1")[0]
    assert y == {"phi_decor": phi, "tien_coc": phi // 2, "trang_thai": "Chờ cọc"}


@pytest.mark.parametrize("sai", [{"so": 11}, {"so": 0}, {"sdt": "0977"}, {"ten": " "}, {"ngay": ""}], ids=["11-khach-phong-10", "0-khach", "sdt-4-so", "thieu-ten", "thieu-ngay"])
def test_dat_phong_thieu_hoac_sai(m, sai):
    expect(m.lap(**sai)).to_be_disabled()


def test_dat_phong_dung_10_khach(m):
    m.lap(so=10).click()
    m.bao("Đã lập DP-")


@pytest.mark.parametrize("may", [{"gio": "2026-11-14 17:00:00"}], indirect=True, ids=["17-gio"])
@pytest.mark.parametrize("goi,ngay,gio,duoc", [
    ("Cơ bản", "2026-11-14", "21:01", True), ("Cơ bản", "2026-11-14", "20:59", False),
    ("Sinh nhật", "2026-11-15", "17:01", True), ("Sinh nhật", "2026-11-15", "16:59", False),
    ("Sự kiện", "2026-11-16", "17:01", True), ("Sự kiện", "2026-11-16", "16:59", False),
], ids=["4h-du", "4h-thieu-1p", "24h-du", "24h-thieu-1p", "48h-du", "48h-thieu-1p"])
def test_thoi_gian_dat_truoc_cua_goi(m, nv, goi, ngay, gio, duoc):
    """QT-BG-10: Cơ bản 4 giờ, Sinh nhật 24 giờ, Sự kiện 48 giờ."""
    truoc = nv.dem("dat_ban")
    m.lap("P04", ngay=ngay, gio=gio, goi=goi).click()
    m.bao("Đã lập DP-") if duoc else m.bao_loi("đặt trước ít nhất")
    assert nv.dem("dat_ban") == truoc + duoc


@pytest.mark.parametrize("gio,duoc", [("15:30", True), ("15:31", False), ("18:00", False), ("20:59", False), ("21:00", True)])
def test_khung_chan_trung_tinh_tu_gio_chuan_bi_decor(m, nv, gio, duoc):
    """QT-BG-02: tiệc 19:00 gói Cơ bản chuẩn bị từ 17:30. Khách khác vào P01 phải xong (2 giờ) trước 17:30 hoặc từ 21:00."""
    nv.dat_phong("P01", "2026-11-16 19:00:00")
    m.lap(gio=gio, ten="Khách thứ hai").click()
    m.bao("Đã lập DP-") if duoc else m.bao_loi("đã có đặt bàn khác trong khung giờ này")


def test_xac_nhan_yeu_cau_vip_online(m, nv):
    """Yêu cầu mẫu của chị Thảo gửi từ web, chờ quản lý ca xác nhận."""
    m.muc("Chị Thảo").click()
    nut = m.nut("Xác nhận và giữ phòng")
    expect(nut).to_be_disabled()
    m.chon(m.o("Chọn phòng"), "P02")
    nut.click()
    m.bao("Đã xác nhận P02")
    assert nv.may.gt("SELECT trang_thai FROM dat_ban WHERE so_phieu = 'DP-20261120-01'") == "Chờ đến"


def test_tu_choi_yeu_cau_vip_online(m, nv):
    m.muc("Chị Thảo").click()
    m.nut("Từ chối").click()
    m.xac_nhan("Từ chối", "Phòng đang sửa")
    m.bao("Đã từ chối, khách được báo")
    assert nv.may.gt("SELECT ly_do_tu_choi FROM dat_ban WHERE so_phieu = 'DP-20261120-01'") == "Phòng đang sửa"


def test_doi_goi_sau_khi_coc_phai_thu_bu(m, nv, phien):
    """QT-BG-11: đã cọc 150.000 gói Cơ bản, đổi sang Sinh nhật cọc 400.000 thì thu bù 250.000 và về Chờ cọc."""
    d = nv.dat_phong("P01", "2026-11-18 19:00:00")
    nv.thu_coc(d)
    m.mo(f"?id={d['id']}")
    m.chon(m.page.get_by_label("Gói decor", exact=True), "Sinh nhật")
    m.nut("Lưu yêu cầu decor").click()
    m.bao("Thu thêm cọc 250.000 đ")
    assert nv.may.gt("SELECT trang_thai FROM yeu_cau_decor WHERE dat_ban_id = ?", (d["id"],)) == "Chờ cọc"
    t = _man(phien(THU_NGAN_TT), "F1.5.7")
    t.nut("Thu bù cọc 250.000 đ").click()
    expect(t.page.get_by_text("Không có yêu cầu decor nào chờ cọc.")).to_be_visible()


def test_doi_xuong_goi_re_hon_giu_nguyen_coc(m, nv):
    """Gói Sinh nhật đã cọc 400.000, đổi xuống Cơ bản phí 300.000: giữ xác nhận, phần cọc dư trừ vào hóa đơn (QT-BG-11)."""
    d = nv.dat_phong("P01", "2026-11-18 19:00:00", 2)
    nv.thu_coc(d)
    m.mo(f"?id={d['id']}")
    m.chon(m.page.get_by_label("Gói decor", exact=True), "Cơ bản")
    m.nut("Lưu yêu cầu decor").click()
    m.bao("Đã lưu yêu cầu decor")
    y = nv.may.sql("SELECT phi_decor, trang_thai FROM yeu_cau_decor WHERE dat_ban_id = ?", (d["id"],))[0]
    assert y == {"phi_decor": 300_000, "trang_thai": "Đã xác nhận"}


@pytest.mark.parametrize("may", [{"gio": "2026-11-14 16:30:00"}], indirect=True, ids=["16h30"])
@pytest.mark.parametrize("gio,duoc", [("21:59:00", False), ("22:00:30", True)], ids=["qua-59-phut", "qua-60-phut"])
def test_phong_da_coc_giu_60_phut(phien, nv, may, gio, duoc):
    """QT-BG-02: phòng đã cọc decor giữ tới giờ hẹn + 60 phút, quản lý ca mới ghi Không đến; quán giữ cọc."""
    d = nv.dat_phong("P01", "2026-11-14 21:00:00")
    nv.thu_coc(d)
    may.dat_gio("2026-11-14 " + gio)
    m = DatPhong(phien(QUAN_LY_B)).mo(f"?id={d['id']}")
    m.nut("Khách không đến").click()
    m.xac_nhan("Xác nhận")
    m.bao("Đã ghi khách không đến") if duoc else m.bao_loi("Chưa quá giờ hẹn 60 phút")
    assert (nv.may.gt("SELECT trang_thai FROM phieu_thu_coc ORDER BY id DESC LIMIT 1") == "Đang giữ") != duoc


def test_huy_phong_phai_co_ly_do_va_bao_cach_xu_ly_coc(m, nv):
    d = nv.dat_phong("P01", "2026-11-18 19:00:00")
    nv.thu_coc(d)
    m.mo(f"?id={d['id']}")
    m.nut("Ghi nhận hủy").click()
    nut = m.hop().get_by_role("button", name="Hủy đặt phòng")
    expect(nut).to_be_disabled()
    m.hop().locator("textarea").fill("Khách đổi lịch")
    nut.click()
    m.bao(re.compile("Đã hủy đặt phòng. Cọc: "))


# ------------------------------------------------------------------ F1.1.6 phụ kiện ngoài bảng giá
@pytest.fixture
def phu_kien(nv):
    return nv.dat_phong("P01", "2026-11-18 19:00:00", 1, phuKien=[{"tenNgoaiBangGia": "Cổng hoa tươi", "soLuong": 2}])


def test_chu_quan_duyet_gia_phu_kien_thi_tinh_lai_phi_va_coc(phien, nv, phu_kien):
    """300.000 + 2 × 250.000 = 800.000, cọc 400.000. Chưa duyệt giá thì chưa thu cọc được (QT-BG-10)."""
    t = _man(phien(THU_NGAN_TT), "F1.5.7")
    expect(t.page.get_by_role("button", name=re.compile("^Thu cọc"))).to_be_disabled()
    c = _man(phien(CHU_QUAN), "F1.1.6")
    c.muc("Cổng hoa tươi").click()
    nut = c.page.get_by_role("button", name=re.compile("^Duyệt giá"))
    expect(nut).to_be_disabled()
    c.dien("Đơn giá duyệt", 250_000)
    nut.click()
    c.bao("Đã duyệt Cổng hoa tươi giá 250.000 đ")
    t.mo()
    expect(t.page.get_by_role("button", name="Thu cọc 400.000 đ")).to_be_enabled()


def test_chu_quan_tu_choi_phu_kien(phien, nv, phu_kien):
    c = _man(phien(CHU_QUAN), "F1.1.6")
    c.nut("Từ chối").click()
    c.xac_nhan("Từ chối", "Không đặt được hoa ngày đó")
    c.bao("Đã từ chối Cổng hoa tươi")
    t = _man(phien(THU_NGAN_TT), "F1.5.7")
    expect(t.page.get_by_role("button", name="Thu cọc 150.000 đ")).to_be_enabled()


# ------------------------------------------------------------------ F1.1.7, F1.1.8 việc decor; F1.4.9 xuất vật tư
@pytest.fixture
def viec(nv, may):
    """Tiệc P01 lúc 21:00 ngày 14/11, gói Cơ bản đã cọc; chuẩn bị từ 19:30, phải xong 20:30."""
    may.dat_gio("2026-11-14 16:30:00")
    d = nv.dat_phong("P01", "2026-11-14 21:00:00")
    nv.thu_coc(d)
    may.dat_gio("2026-11-14 19:35:00")
    return nv.may.gt("SELECT v.id FROM viec_decor v JOIN yeu_cau_decor y ON y.id = v.yeu_cau_decor_id WHERE y.dat_ban_id = ?", (d["id"],))


def test_viec_decor_tron_vong(phien, nv, viec):
    ql, pv = phien(QUAN_LY_B), phien(PHUC_VU_T2)
    q = _man(ql, "F1.1.7")
    q.page.locator(".chip").filter(has_text=nv.may.gt("SELECT ho_ten FROM nhan_vien WHERE id = 8")).click()
    q.nut("Giao việc").click()
    q.bao("Đã giao việc")
    p = _man(pv, "F1.1.8")
    p.nut("Bắt đầu làm").click()
    p.bao("Đã bắt đầu")
    bao_xong = p.nut("Báo quản lý ca kiểm tra")
    expect(bao_xong).to_be_disabled()
    while p.nut("Đánh dấu xong").count():
        n = p.nut("Đánh dấu xong").count()
        p.nut("Đánh dấu xong").first.click()
        expect(p.nut("Đánh dấu xong")).to_have_count(n - 1)
    expect(bao_xong).to_be_disabled()                      # đủ hạng mục nhưng chưa có ảnh
    pv.locator("input[type=file]").set_input_files({"name": "phong.png", "mimeType": "image/png", "buffer": ANH})
    p.bao("Đã tải ảnh")
    bao_xong.click()
    p.bao("Đã báo quản lý ca kiểm tra")
    # Quản lý ca trả lại một lần rồi mới nhận
    q.mo()
    q.nut("Trả lại").click()
    q.xac_nhan("Trả lại", "Thiếu nến bàn 2")
    q.bao("Đã trả lại để làm tiếp")
    p.mo()
    expect(pv.get_by_text("Quản lý ca trả lại 19:35: Thiếu nến bàn 2")).to_be_visible()
    bao_xong.click()
    p.bao("Đã báo quản lý ca kiểm tra")
    q.mo()
    q.nut("Xác nhận Hoàn tất").click()
    q.bao("Đã xác nhận P01 hoàn tất")
    assert nv.may.gt("SELECT thoi_diem_hoan_tat FROM viec_decor WHERE id = ?", (viec,))


def test_bat_dau_decor_sinh_phieu_xuat_vat_tu(phien, nv, viec):
    """QT-KH-12: bắt đầu việc thì hệ thống lập phiếu xuất vật tư, quản lý ca xác nhận mới trừ kho."""
    nv.goi(QUAN_LY_B, "PUT", f"/decor/viec/{viec}/phan-cong", {"nhanVienIds": [8]})
    nv.goi(PHUC_VU_T2, "POST", f"/decor/viec/{viec}/bat-dau")
    m = _man(phien(QUAN_LY_B), "F1.4.9")
    m.muc("P01").first.click()
    truoc = nv.dem("giao_dich_kho", "loai LIKE '%decor%'")
    o = m.page.locator("input[aria-label^='Thực xuất']").first
    ten = o.get_attribute("aria-label").removeprefix("Thực xuất ")
    de_xuat = float(o.input_value().replace(",", "."))
    o.fill(str(de_xuat + 1).replace(".", ","))
    expect(m.nut("Xác nhận xuất vật tư")).to_be_disabled()         # xuất vượt danh mục phải có lý do
    m.page.get_by_label("Lý do chênh " + ten).fill("Rách một cái")
    m.nut("Xác nhận xuất vật tư").click()
    m.xac_nhan("Xác nhận")
    m.bao("Đã xuất vật tư")
    assert nv.dem("giao_dich_kho", "loai LIKE '%decor%'") > truoc


@pytest.mark.parametrize("gio,do", [("20:29:00", False), ("20:30:30", True)], ids=["truoc-moc", "qua-moc"])
def test_bao_do_30_phut_truoc_gio_khach_den(phien, viec, may, gio, do):
    may.dat_gio("2026-11-14 " + gio)
    m = _man(phien(QUAN_LY_B), "F1.1.7")
    expect(m.page.get_by_role("heading", name=re.compile("^P01, Cơ bản"))).to_be_visible()
    expect(m.page.get_by_text("P01 chưa hoàn tất dù đã qua mốc 20:30")).to_have_count(1 if do else 0)


def test_tai_tep_khong_phai_anh_bi_chan(phien, nv, viec):
    nv.goi(QUAN_LY_B, "PUT", f"/decor/viec/{viec}/phan-cong", {"nhanVienIds": [8]})
    nv.goi(PHUC_VU_T2, "POST", f"/decor/viec/{viec}/bat-dau")
    p = _man(phien(PHUC_VU_T2), "F1.1.8")
    expect(p.nut("Báo quản lý ca kiểm tra")).to_be_visible()
    p.page.locator("input[type=file]").set_input_files({"name": "ghi-chu.txt", "mimeType": "text/plain", "buffer": b"khong phai anh"})
    p.bao_loi(re.compile("."))
    expect(p.page.get_by_text("Chưa có ảnh.")).to_be_visible()


def test_phuc_vu_khong_duoc_giao_thi_khong_thay_viec(phien, nv, viec):
    nv.goi(QUAN_LY_B, "PUT", f"/decor/viec/{viec}/phan-cong", {"nhanVienIds": [8]})
    p = _man(phien(PHUC_VU_T1), "F1.1.8")
    expect(p.page.get_by_text("Không có việc decor nào được giao")).to_be_visible()


# ------------------------------------------------------------------ F1.1.9 gói decor, F1.1.10 phụ kiện
def test_sua_gia_goi_khong_doi_yeu_cau_da_bao_gia(phien, nv):
    d = nv.dat_phong("P01", "2026-11-18 19:00:00")
    m = _man(phien(CHU_QUAN), "F1.1.9")
    m.muc("Cơ bản").click()
    m.dien("Giá gói (đ)", 350_000)
    m.nut("Lưu gói decor").click()
    m.bao("Đã lưu gói Cơ bản")
    assert nv.may.gt("SELECT gia FROM goi_decor WHERE id = 1") == 350_000
    assert nv.may.gt("SELECT phi_decor FROM yeu_cau_decor WHERE dat_ban_id = ?", (d["id"],)) == 300_000


def test_them_goi_decor_va_trung_ma(phien, nv):
    m = _man(phien(CHU_QUAN), "F1.1.9")
    m.nut("Thêm gói").click()
    luu = m.nut("Lưu gói decor")
    expect(luu).to_be_disabled()
    m.dien("Mã gói", "GD01")
    m.dien("Tên gói", "Tân niên")
    m.dien("Giá gói (đ)", 500_000)
    m.page.get_by_label("Hạng mục 1", exact=True).fill("Treo đèn lồng")
    luu.click()
    m.bao_loi(re.compile("."))                             # trùng mã gói Cơ bản
    m.dien("Mã gói", "GD09")
    luu.click()
    m.bao("Đã lưu gói Tân niên")
    assert nv.dem("goi_decor", "ma = 'GD09'") == 1


def test_ngung_dung_goi_thi_khong_con_o_dat_phong(phien, nv):
    m = _man(phien(CHU_QUAN), "F1.1.9")
    m.muc("Sự kiện").click()
    m.nut("Ngừng dùng gói").click()
    m.bao("Đã ngừng dùng gói")
    d = DatPhong(phien(QUAN_LY_B)).mo()
    d.nut("Lập đặt phòng mới").click()
    d.hop().get_by_label("Có decor phòng").check()
    expect(d.hop().locator(".chip").filter(has_text="Sinh nhật")).to_be_visible()
    expect(d.hop().locator(".chip").filter(has_text="Sự kiện")).to_have_count(0)


def test_bam_them_phu_kien_khi_du_lieu_chua_tai_xong(phien):
    """Mạng chậm: bấm Thêm phụ kiện lúc bảng giá chưa về thì màn không được hỏng."""
    page = phien(CHU_QUAN)
    giu = []
    page.route("**/api/decor/phu-kien*", lambda r: giu.append(r))
    m = _man(page, "F1.1.10")
    m.nut("Thêm phụ kiện").click()
    expect(page.get_by_text("Màn này gặp lỗi")).to_have_count(0)
    expect(page.get_by_role("heading", name="Bảng giá phụ kiện decor")).to_be_visible()


def test_them_sua_ngung_phu_kien(phien, nv):
    m = _man(phien(CHU_QUAN), "F1.1.10")
    expect(m.dong().first).to_be_visible()
    m.nut("Thêm phụ kiện").click()
    h = m.hop()
    expect(h.get_by_role("button", name="Lưu")).to_be_disabled()
    m.dien("Mã", "PK77", h)
    m.dien("Tên phụ kiện", "Dây đèn nháy", h)
    m.dien("Đơn giá (đ)", 45_000, h)
    h.get_by_role("button", name="Lưu").click()
    m.bao("Đã lưu Dây đèn nháy")
    m.dong("Dây đèn nháy").get_by_role("button", name="Sửa").click()
    m.dien("Đơn giá (đ)", 60_000, m.hop())
    m.hop().get_by_role("button", name="Lưu").click()
    expect(m.dong("Dây đèn nháy")).to_contain_text("60.000 đ")
    m.dong("Dây đèn nháy").get_by_role("button", name="Ngừng dùng").click()
    m.bao("Đã ngừng dùng Dây đèn nháy")
    expect(m.dong("Dây đèn nháy")).to_have_count(0)


# ------------------------------------------------------------------ F1.2.2, F1.2.3 hủy món, trả đồ uống; F1.2.5 theo dõi
def test_huy_mon_cho_lam_phuc_vu_tu_huy(phien, nv):
    o = nv.ban_co_mon("B05", {NGO: 2})
    hao = nv.dem("giao_dich_kho", "loai = 'Xuất hao hụt'")
    m = OrderBan(phien(PHUC_VU_T1)).mo_ban("B05")
    m.dong(TEN[NGO]).get_by_role("button", name=re.compile("^Hủy")).click()
    nut = m.hop().get_by_role("button", name=re.compile("^Hủy món"))
    expect(nut).to_be_disabled()
    m.hop().locator("#ht-lydo").fill("Khách đổi ý")
    nut.click()
    expect(m.hop()).to_have_count(0)
    assert nv.may.gt("SELECT sum(so_luong_tinh) FROM v_dong_order WHERE don_goi_mon_id = ?", (o,)) == 0
    assert nv.may.gt("SELECT luong_dang_giu FROM v_ton_kha_dung WHERE nguyen_lieu_id = 4") == 0
    assert nv.dem("giao_dich_kho", "loai = 'Xuất hao hụt'") == hao


@pytest.mark.parametrize("duyet", [True, False], ids=["duyet", "tu-choi"])
def test_huy_mon_dang_lam_phai_quan_ly_duyet(phien, nv, duyet):
    """QT-BG-04: dòng Đang làm thì phục vụ đề nghị, quản lý ca duyệt; duyệt thì không tính tiền và ghi hao hụt."""
    o = nv.mo_ban("B05")
    d = nv.goi_mon(o, {NGO: 1})[NGO]
    nv.goi(BEP, "POST", f"/bep/dong/{d}/bat-dau")
    ton = nv.may.gt("SELECT ton_so_sach FROM v_ton_kha_dung WHERE nguyen_lieu_id = 4")
    m = OrderBan(phien(PHUC_VU_T1)).mo_ban("B05")
    m.dong(TEN[NGO]).get_by_role("button", name=re.compile("ủy")).click()
    m.hop().locator("#ht-lydo").fill("Khách chờ lâu")
    m.hop().locator("button.btn-primary, button.btn-danger").last.click()
    expect(m.hop()).to_have_count(0)
    q = _man(phien(QUAN_LY_B), "F1.2.3")
    expect(q.page.locator(".kv").get_by_text("Khách chờ lâu")).to_be_visible()
    if duyet:
        q.nut("Duyệt hủy món").click()
        q.bao("Đã duyệt hủy " + TEN[NGO])
    else:
        expect(q.nut("Từ chối")).to_be_disabled()
        q.page.locator("#tc").fill("Món sắp xong")
        q.nut("Từ chối").click()
        q.bao("Đã từ chối hủy " + TEN[NGO])
    expect(q.page.get_by_text("Không có đề nghị hủy món nào chờ duyệt.")).to_be_visible()
    assert nv.may.gt("SELECT so_luong_tinh FROM v_dong_order WHERE id = ?", (d,)) == (0 if duyet else 1)
    sau = nv.may.gt("SELECT ton_so_sach FROM v_ton_kha_dung WHERE nguyen_lieu_id = 4")
    assert ton - sau == pytest.approx(0.1 if duyet else 0)


@pytest.mark.parametrize("tra,con", [(3, 21), (24, 0)])
def test_tra_do_uong_chua_mo(phien, nv, tra, con):
    """QT-BG-06: gọi 24 chai, trả 3 chai: còn tính 21, không cần duyệt, tồn được trả."""
    o = nv.mo_ban("B05")
    nv.lam_xong(nv.goi_mon(o, {BIA: 24})[BIA], BAR)
    m = OrderBan(phien(PHUC_VU_T1)).mo_ban("B05")
    m.dong(TEN[BIA]).get_by_role("button", name="Trả lại").click()
    h = m.hop()
    so = h.locator(".stepper b")
    while int(so.inner_text()) != tra:
        n = int(so.inner_text())
        h.get_by_role("button", name="Thêm 1" if n < tra else "Bớt 1", exact=True).click()
    h.get_by_role("button", name="Trả lại", exact=True).click()
    expect(h).to_have_count(0)
    assert nv.may.gt("SELECT sum(so_luong_tinh) FROM v_dong_order WHERE don_goi_mon_id = ?", (o,)) == con
    assert nv.may.gt("SELECT luong_dang_giu FROM v_ton_kha_dung WHERE nguyen_lieu_id = 1") == con


@pytest.mark.parametrize("gio,vang,do", [("20:15:30", "0", "0"), ("20:16:30", "1", "0"), ("20:21:30", "0", "1")], ids=["binh-thuong", "sap-tre", "qua-han"])
def test_theo_doi_ra_mon_dem_vang_do(phien, nv, may, gio, vang, do):
    nv.ban_co_mon("B05", {GA: 1})
    may.dat_gio("2026-11-14 " + gio)
    m = _man(phien(QUAN_LY_B), "F1.2.5")
    kpi = lambda t: m.page.locator(".kpi").filter(has=m.page.get_by_text(t, exact=True)).locator(".v")
    expect(kpi("Dòng sắp trễ")).to_have_text(vang)
    expect(kpi("Dòng quá hạn")).to_have_text(do)


@pytest.mark.parametrize("phut,lau", [(4, 0), (6, 1)])
def test_mon_qr_cho_qua_5_phut_hien_cho_quan_ly(phien, nv, may, phut, lau):
    nv.mo_ban("B05")
    may.goi("POST", f"/app-khach/ban/{nv.ma_qr('B05')}/goi-mon", {"dong": [{"monId": BIA, "soLuong": 2}]})
    may.dat_gio(f"2026-11-14 20:0{phut}:00")
    m = _man(phien(QUAN_LY_B), "F1.2.5")
    expect(m.the("Dòng QR chờ xác nhận lâu").locator(".ci")).to_have_count(lau)
