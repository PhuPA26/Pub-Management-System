"""P2. Nhân viên: hồ sơ, lịch ca, điều chuyển, đóng quán, đổi ca, chấm công, bảng công, đăng ký ca (F1.6.1 – 6.10; QT-NV-01 – 08)."""
from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from ho_tro.may_chu import MAT_KHAU, PIN, LoiHttp
from ho_tro.nghiep_vu import BIA, CHAM_CONG, CHU_QUAN, PHUC_VU_SAN, QUAN_LY_B, THU_NGAN_TT, NguoiDung
from pages.co_so import Man

NAM, LONG = NguoiDung("nhanvien", "nv007"), NguoiDung("nhanvien", "nv009")
CN = "2026-11-15"
TOI_15 = {"gio": "2026-11-15 23:00:00", "ngay_vao_ca": CN}


def _man(page: Page, ma: str, ts: str = "") -> Man:
    m = Man(page)
    m.ma = ma
    return m.mo(ts)


def _cham(nv, ten: str, kieu: str = "vao") -> None:
    nv.goi(CHAM_CONG, "POST", "/nhan-vien/cham-cong", {"tenDangNhap": ten, "maPin": PIN, "kieu": kieu})


def _cong(nv, ten: str = "NV007", ngay: str = CN) -> dict:
    d = nv.may.sql("SELECT c.* FROM cham_cong c JOIN phan_ca p ON p.id = c.phan_ca_id JOIN nhan_vien n ON n.id = p.nhan_vien_id"
                   " WHERE n.ma = ? AND p.ngay = ?", (ten, ngay))
    return d[0] if d else {}


# ------------------------------------------------------------------ F1.6.6 chấm công
class Kiosk(Man):
    ma = "F1.6.6"

    def cham(self, ten: str = "nv007", pin: str = PIN, kieu: str = "Chấm vào") -> None:
        self.page.locator(".seg").get_by_text(kieu, exact=True).click()
        self.page.get_by_label("Tên đăng nhập").fill(ten)
        self.page.get_by_label("Mã PIN").fill(pin)
        self.page.locator("form").get_by_role("button", name=kieu).click()

    def ket_qua(self):
        return self.page.locator(".card").filter(has_text="Màn quay về sau")


@pytest.mark.parametrize("gio,muon", [("15:50", 0), ("16:00", 0), ("16:09", 0), ("16:10", 0), ("16:11", 11), ("17:00", 60)])
def test_cham_vao_moc_di_muon(phien, nv, may, gio, muon):
    """QT-NV-03: vào sau giờ bắt đầu ca quá 10 phút mới ghi Đi muộn."""
    may.dat_gio(f"{CN} {gio}:00")
    k = Kiosk(phien(CHAM_CONG)).mo()
    k.cham()
    expect(k.ket_qua()).to_contain_text(f"Đi muộn {muon} phút" if muon else "Đã chấm")
    expect(k.ket_qua()).to_contain_text("Trần Văn Nam")
    assert _cong(nv)["di_muon_phut"] == muon


@pytest.mark.parametrize("ngay_gio,som,them,cong", [(CN + " 23:59", 1, 0, 479), ("2026-11-16 00:00", 0, 0, 480), ("2026-11-16 00:14", 0, 14, 480)], ids=["som-1", "dung-gio", "them-14"])
def test_cham_ra_ve_som_va_lam_them(phien, nv, may, ngay_gio, som, them, cong):
    """Làm thêm chỉ vào giờ công khi quản lý ca xác nhận."""
    may.dat_gio(CN + " 16:00:00")
    _cham(nv, "nv007")
    may.dat_gio(ngay_gio + ":00")
    k = Kiosk(phien(CHAM_CONG)).mo()
    k.cham(kieu="Chấm ra")
    expect(k.ket_qua()).to_contain_text(f"Về sớm {som} phút" if som else "Đã chấm")
    if them:
        expect(k.ket_qua()).to_contain_text("chờ quản lý ca xác nhận")
    c = _cong(nv)
    assert (c["ve_som_phut"], c["lam_them_phut"], c["gio_cong_phut"]) == (som, them, cong)


@pytest.mark.parametrize("ten,pin", [("nv007", "000000"), ("khongco", PIN)], ids=["sai-pin", "sai-ten"])
def test_cham_sai_pin_bi_tu_choi(phien, nv, may, ten, pin):
    may.dat_gio(CN + " 16:00:00")
    k = Kiosk(phien(CHAM_CONG)).mo()
    k.cham(ten, pin)
    k.bao_loi(re.compile("."))
    expect(k.page.get_by_label("Mã PIN")).to_have_value("")
    assert _cong(nv) == {}


@pytest.mark.parametrize("kieu,loi", [("Chấm ra", "Chưa chấm vào ca nào"), ("Chấm vào", "Không có ca nào")], ids=["ra-khi-chua-vao", "vao-khi-khong-co-ca"])
def test_cham_ngoai_quy_trinh(phien, may, kieu, loi):
    may.dat_gio("2026-11-16 09:00:00" if kieu == "Chấm vào" else CN + " 16:30:00")
    k = Kiosk(phien(CHAM_CONG)).mo()
    k.cham("nv008" if kieu == "Chấm vào" else "nv007", kieu=kieu)
    k.bao_loi(loi)


def test_cham_vao_hai_lan(phien, nv, may):
    may.dat_gio(CN + " 16:00:00")
    _cham(nv, "nv007")
    k = Kiosk(phien(CHAM_CONG)).mo()
    k.cham()
    k.bao_loi("Không có ca nào")
    assert _cong(nv)["gio_vao"].startswith(CN + " 16:00")


# ------------------------------------------------------------------ F1.6.7 bổ sung chấm công, làm thêm
@pytest.mark.parametrize("vao,muon,loi", [("16:10", 0, None), ("16:11", 11, None), ("17:30", 0, "sau giờ hiện tại"), ("11:59", 0, "khung ca")],
                         ids=["dung-10-phut", "qua-10-phut", "tuong-lai", "ngoai-khung"])
def test_bo_sung_gio_vao(phien, nv, may, vao, muon, loi):
    may.dat_gio(CN + " 16:00:00")
    _cham(nv, "nv002")
    may.dat_gio(CN + " 17:00:00")
    m = _man(phien(QUAN_LY_B), "F1.6.7")
    m.dong("Trần Văn Nam").click()
    expect(m.page.get_by_role("heading", name="Bổ sung giờ chấm, Trần Văn Nam")).to_be_visible()
    luu = m.nut("Lưu bổ sung")
    m.dien("Giờ vào", f"{CN}T{vao}")
    expect(luu).to_be_disabled()                           # thiếu lý do
    m.dien("Lý do", "Có mặt từ đầu ca, quên chấm")
    luu.click()
    if loi:
        m.bao_loi(loi)
        assert _cong(nv) == {}
    else:
        m.bao("Đã lưu bổ sung")
        c = _cong(nv)
        assert (c["la_bo_sung"], c["di_muon_phut"], c["nguoi_bo_sung_id"]) == (1, muon, 2)


@pytest.mark.parametrize("phut,duoc", [(13, True), (14, True), (15, False)])
def test_xac_nhan_lam_them_toi_da_so_phut_o_lai(phien, nv, may, phut, duoc):
    """Trần Văn Nam 14/11: vào 16:12, ra 00:14, ở lại 14 phút; giờ công 468 phút chưa kể làm thêm."""
    may.dat_gio(CN + " 16:00:00")
    _cham(nv, "nv002")
    m = _man(phien(QUAN_LY_B), "F1.6.7", "#2026-11-14")
    m.dong("Trần Văn Nam").click()
    expect(m.page.get_by_text("sau giờ kết thúc ca 14 phút")).to_be_visible()
    m.nut("Xác nhận làm thêm").click()
    m.dien("Số phút được tính", phut)
    m.nut("Lưu quyết định").click()
    m.bao("Đã lưu quyết định") if duoc else m.bao_loi("tối đa 14")
    assert _cong(nv, ngay="2026-11-14")["gio_cong_phut"] == (468 + phut if duoc else 468)


# ------------------------------------------------------------------ F1.6.2 lịch ca tuần
def test_lap_trinh_tra_lai_duyet_lich_tuan(phien, nv):
    q = _man(phien(QUAN_LY_B), "F1.6.2")
    q.nut("Lập, chép từ tuần trước").click()
    q.bao("Đã lập lịch, chép từ tuần trước")
    q.nut("Gửi chủ quán duyệt").click()
    q.bao("Đã gửi chủ quán duyệt")
    n = _man(phien(NAM), "F1.6.8")
    n.nut("Tuần sau").click()
    expect(n.page.get_by_text("Lịch tuần này chưa công bố")).to_be_visible()
    c = _man(phien(CHU_QUAN), "F1.6.2")
    c.nut("Trả lại sửa").click()
    c.xac_nhan("Trả lại", "Thiếu phục vụ thứ Bảy")
    c.bao("Đã trả lại quản lý ca")
    q.mo()
    expect(q.page.locator(".banner").filter(has_text="Thiếu phục vụ thứ Bảy")).to_be_visible()
    q.nut("Gửi chủ quán duyệt").click()
    q.bao("Đã gửi chủ quán duyệt")
    c.mo()
    c.nut("Duyệt và công bố").click()
    c.bao("Đã duyệt và công bố lịch")
    expect(c.page.get_by_text("Duyệt sau 20:00 thứ Sáu tuần trước").first).to_be_visible()      # QT-NV-02
    n.mo()
    n.nut("Tuần sau").click()
    expect(n.page.locator(".cal .cell-pill").filter(has_text="Ca B").first).to_be_visible()


def test_lich_trong_khong_gui_duyet_duoc(phien):
    q = _man(phien(QUAN_LY_B), "F1.6.2")
    q.nut("Lập lịch trống").click()
    q.bao("Đã lập lịch trống")
    q.nut("Gửi chủ quán duyệt").click()
    q.bao_loi("Lịch chưa xếp ca nào")


def test_xep_phuc_vu_phai_co_khu_vuc(phien, nv):
    q = _man(phien(QUAN_LY_B), "F1.6.2")
    q.nut("Lập lịch trống").click()
    q.nut("Xếp ca Trần Văn Nam 16/11/2026").click()
    h = q.hop()
    h.get_by_text("B, 16:00–00:00").click()
    luu = h.get_by_role("button", name="Lưu ô lịch")
    expect(luu).to_be_disabled()
    q.o("Khu vực", h).select_option("2")
    luu.click()
    q.bao("Đã lưu ô lịch")
    assert nv.may.sql("SELECT ca_lam_viec_id, khu_vuc_id FROM phan_ca WHERE nhan_vien_id = 7 AND ngay = '2026-11-16'") == [{"ca_lam_viec_id": 2, "khu_vuc_id": 2}]


def test_mot_nguoi_khong_xep_hai_ca_trung_gio(phien, nv):
    """QT-NV-02: ca kho 07:00–15:00 và ca A 10:00–16:00 trùng giờ; ca kho và ca B thì xếp được."""
    q = _man(phien(QUAN_LY_B), "F1.6.2")
    q.nut("Lập lịch trống").click()
    q.nut("Thủ kho kiêm mua hàng").click()

    def xep(nut, ca, giu=False):
        q.nut(nut).first.click()
        q.hop().get_by_text(ca).click()
        if giu:
            q.hop().get_by_label(re.compile("^Giữ ca KHO")).check()
        q.hop().get_by_role("button", name="Lưu ô lịch").click()
    xep("Xếp ca Vũ Văn Hải 16/11/2026", "KHO, 07:00–15:00")
    q.bao("Đã lưu ô lịch")
    xep("KHO", "A, 10:00–16:00", giu=True)
    q.bao_loi("trùng giờ")
    assert nv.dem("phan_ca", "nhan_vien_id = 13 AND ngay = '2026-11-16'") == 1
    q.hop().get_by_text("B, 16:00–00:00").click()
    q.hop().get_by_role("button", name="Lưu ô lịch").click()
    expect(q.hop()).to_have_count(0)
    assert nv.dem("phan_ca", "nhan_vien_id = 13 AND ngay = '2026-11-16'") == 2


def test_lich_da_duyet_khong_sua_o(phien):
    q = _man(phien(QUAN_LY_B), "F1.6.2")
    q.nut("Tuần này").click()
    expect(q.page.locator(".cal .cell-pill").filter(has_text="B").first).to_be_visible()
    expect(q.page.locator(".cal button")).to_have_count(0)


# ------------------------------------------------------------------ F1.6.3 điều chuyển
def test_dieu_chuyen_khu_vuc_doi_quyen_goi_mon_ngay(phien, nv):
    """QT-NV-06: từ lúc điều chuyển, phục vụ sân gọi món được cho bàn tầng 1 và hết quyền ở sân."""
    b, s = nv.mo_ban("B05"), nv.mo_ban("S03")
    mon = {"dong": [{"monId": BIA, "soLuong": 1}]}
    nv.goi(PHUC_VU_SAN, "POST", f"/order/{b}/gui-mon", mon, ma=403)
    m = _man(phien(QUAN_LY_B), "F1.6.3")
    m.dong("Nguyễn Thị Mai").click()
    luu = m.nut("Lưu điều chuyển")
    m.page.locator(".seg").get_by_text("Tầng 1").click()
    expect(luu).to_be_disabled()
    m.dien("Lý do", "Trời mưa, sân ngừng phục vụ")
    luu.click()
    m.bao("Đã điều chuyển Nguyễn Thị Mai")
    nv.goi(PHUC_VU_SAN, "POST", f"/order/{b}/gui-mon", mon)
    nv.goi(PHUC_VU_SAN, "POST", f"/order/{s}/gui-mon", mon, ma=403)


def test_mot_ca_chi_mot_nguoi_phu_trach_ban(phien, nv):
    m = _man(phien(QUAN_LY_B), "F1.6.3")
    m.dong("Lê Thị Hoa").click()
    m.page.locator(".seg").get_by_text("Phụ trách bàn").click()
    m.dien("Lý do", "Đổi vai")
    m.nut("Lưu điều chuyển").click()
    m.bao_loi(re.compile("."))
    assert nv.may.gt("SELECT vai_thu_ngan FROM phan_ca WHERE nhan_vien_id = 6 AND ngay = '2026-11-14'") == "Thanh toán"


def test_bao_loi_dieu_chuyen_noi_ro_ly_do(phien):
    """Người dùng phải biết vì sao không đổi được: ca đã có người phụ trách bàn (QT-BG-01)."""
    m = _man(phien(QUAN_LY_B), "F1.6.3")
    m.dong("Lê Thị Hoa").click()
    m.page.locator(".seg").get_by_text("Phụ trách bàn").click()
    m.dien("Lý do", "Đổi vai")
    m.nut("Lưu điều chuyển").click()
    m.bao_loi(re.compile("phụ trách bàn", re.I))


# ------------------------------------------------------------------ F1.6.4 đóng quán
@pytest.mark.parametrize("may", [TOI_15], indirect=True, ids=["15-11"])
@pytest.mark.parametrize("gio,co_ten,duoc", [("00:20", True, True), ("01:59", True, True), ("02:00", True, False), ("00:20", False, False)],
                         ids=["00h20", "01h59", "02h00", "khong-co-ten"])
def test_thu_tien_ban_cuoi_sau_ca(phien, nv, may, gio, co_ten, duoc):
    """QT-NV-04: người có tên thu tiền được sau 00:00, chậm nhất 02:00; không có tên thì hết ca là khóa."""
    o = nv.cho_thanh_toan("B05", {BIA: 2})
    m = _man(phien(QUAN_LY_B), "F1.6.4")
    m.chon(m.page.get_by_label("Thêm nhân viên ở lại"), "Lê Thị Hoa" if co_ten else "Ngô Thị Lan")
    m.nut("Lưu danh sách").click()
    m.bao("Đã lưu danh sách đóng quán")
    expect(m.dong("Đỗ Minh Tuấn")).to_contain_text("Duyệt và chốt báo cáo")            # quản lý ca B luôn có tên
    may.dat_gio(f"2026-11-16 {gio}:00")
    if duoc:
        nv.tra(nv.lap_hd(o))
    else:
        nv.goi(THU_NGAN_TT, "POST", f"/order/{o}/hoa-don", {}, ma=403)


def test_danh_sach_dong_quan_da_khoa_chi_xem(phien, may):
    may.dat_lai("2026-11-15 20:00:00", CN)
    m = _man(phien(QUAN_LY_B), "F1.6.4")
    m.page.get_by_label("Ngày kinh doanh").fill("2026-11-14")
    expect(m.page.get_by_text("Danh sách đã khóa lúc")).to_be_visible()
    expect(m.nut("Lưu danh sách")).to_have_count(0)


# ------------------------------------------------------------------ F1.6.5 đổi ca
def _xin_doi(phien, nhan: str = "Hoàng Đức Long") -> Man:
    m = _man(phien(NAM), "F1.6.5", "#lap")
    gui = m.nut("Gửi đề nghị")
    m.chon(m.page.get_by_label("Ca xin đổi"), "Ca B")
    nguoi = m.page.get_by_label("Người nhận ca")
    m.chon(nguoi, nhan)
    expect(nguoi.locator("option").filter(has_text="Nguyễn Thị Mai")).to_have_count(0)      # đã có ca B cùng ngày
    expect(nguoi.locator("option").filter(has_text="Vũ Thị Ngân")).to_have_count(0)         # khác vị trí
    expect(gui).to_be_disabled()
    m.dien("Lý do", "Việc gia đình")
    gui.click()
    m.bao(re.compile("Đã gửi .*, chờ Hoàng Đức Long đồng ý"))
    return m


def test_doi_ca_du_ba_buoc(phien, nv):
    _xin_doi(phien)
    q = _man(phien(QUAN_LY_B), "F1.6.5")
    expect(q.muc("Trần Văn Nam")).to_have_count(0)         # người nhận chưa đồng ý thì chưa vào hàng chờ duyệt
    n = _man(phien(LONG), "F1.6.5")
    n.muc("Trần Văn Nam").click()
    n.nut("Đồng ý nhận ca").click()
    n.bao("Đã đồng ý, chờ quản lý ca duyệt")
    q.mo()
    q.muc("Trần Văn Nam").click()
    q.nut("Duyệt đổi ca").click()
    q.bao("Đã duyệt, lịch ca được cập nhật")
    hl = nv.may.sql("SELECT nhan_vien_id, khu_vuc_id FROM phan_ca WHERE ngay = ? AND nhan_vien_id IN (7, 9) AND trang_thai = 'Hiệu lực'", (CN,))
    assert hl == [{"nhan_vien_id": 9, "khu_vuc_id": 1}]    # nhận luôn khu vực của người xin (QT-NV-06)


@pytest.mark.parametrize("ai", ["nguoi-nhan", "quan-ly", "nguoi-xin"])
def test_doi_ca_bi_dung_giua_chung(phien, nv, ai):
    m = _xin_doi(phien)
    if ai == "nguoi-xin":
        m.nut("Rút lại phiếu").click()
        m.bao("Đã rút phiếu")
    else:
        p = _man(phien(LONG), "F1.6.5")
        p.muc("Trần Văn Nam").click()
        if ai == "nguoi-nhan":
            p.nut("Không nhận").click()
        else:
            p.nut("Đồng ý nhận ca").click()
            p.bao("Đã đồng ý")
            p = _man(phien(QUAN_LY_B), "F1.6.5")
            p.muc("Trần Văn Nam").click()
            p.nut("Từ chối").last.click()
        expect(p.hop().get_by_role("button", name="Từ chối", exact=True)).to_be_disabled()
        p.xac_nhan("Từ chối", "Không đủ người")
        p.bao("Đã từ chối")
    assert nv.may.sql("SELECT nhan_vien_id FROM phan_ca WHERE ngay = ? AND nhan_vien_id IN (7, 9) AND trang_thai = 'Hiệu lực'", (CN,)) == [{"nhan_vien_id": 7}]


@pytest.mark.parametrize("gio,duoc", [("15:59", True), ("16:01", False)], ids=["truoc-gio-ca", "ca-da-bat-dau"])
def test_duyet_doi_ca_truoc_va_sau_gio_bat_dau(phien, nv, may, gio, duoc):
    _xin_doi(phien)
    p = nv.may.gt("SELECT max(id) FROM phieu_doi_ca")
    nv.goi(LONG, "POST", f"/nhan-vien/doi-ca/{p}/dong-y")
    may.dat_gio(f"{CN} {gio}:00")
    if duoc:
        nv.goi(CHU_QUAN, "POST", f"/nhan-vien/doi-ca/{p}/duyet")
    else:
        _cham(nv, "nv002")
        q = _man(phien(QUAN_LY_B), "F1.6.5")
        q.muc("Trần Văn Nam").click()
        q.nut("Duyệt đổi ca").click()
        q.bao_loi("đã bắt đầu")
    assert nv.may.gt("SELECT trang_thai FROM phieu_doi_ca WHERE id = ?", (p,)) == ("Đã duyệt" if duoc else "Chờ duyệt")


# ------------------------------------------------------------------ F1.6.10 đăng ký ca, F1.6.8 trang của tôi, F1.6.9 bảng công
def test_dang_ky_ca_gui_roi_khong_sua_quan_ly_thay(phien, nv):
    m = _man(phien(NAM), "F1.6.10")
    gui = m.nut("Gửi đăng ký")
    expect(gui).to_be_disabled()
    m.page.get_by_label("Ca B 16/11/2026").check()
    m.page.get_by_label("Ghi chú 16/11/2026").fill("Muốn làm sân")
    m.nut("Lưu nháp").click()
    m.bao("Đã lưu nháp")
    gui.click()
    m.xac_nhan("Gửi")
    m.bao("Đã gửi đăng ký ca")
    expect(gui).to_have_count(0)
    expect(m.page.get_by_label("Ca B 16/11/2026")).to_be_disabled()
    q = _man(phien(QUAN_LY_B), "F1.6.2")
    q.nut("Lập lịch trống").click()
    expect(q.page.get_by_text("Đăng ký B")).to_be_visible()


@pytest.mark.parametrize("may", [{"gio": "2026-11-15 09:00:00"}], indirect=True, ids=["15-11"])
def test_trang_cua_toi_hien_loi_di_muon(phien):
    m = _man(phien(NAM), "F1.6.8", "#cong")
    d = m.dong("14/11")
    expect(d.filter(has_text="16:12").last).to_contain_text("Đi muộn 12 phút")
    expect(d.filter(has_text="16:12").last).to_contain_text("00:14")


def test_nhan_vien_chi_xem_du_lieu_cua_minh(nv):
    """QT-NV-08: Nam mở bảng công của người khác bị từ chối."""
    nv.goi(NAM, "GET", "/nhan-vien/bang-cong/10?thang=2026-11", ma=403)
    nv.goi(NAM, "GET", "/nhan-vien/ho-so", ma=403)


@pytest.mark.parametrize("may", [{"gio": "2026-11-15 09:00:00"}], indirect=True, ids=["15-11"])
def test_bang_cong_thang_va_excel(phien, nv):
    m = _man(phien(CHU_QUAN), "F1.6.9")
    m.dong("Trần Văn Nam").first.click()
    expect(m.page.get_by_role("heading", name="Chi tiết theo ngày, Trần Văn Nam")).to_be_visible()
    expect(m.dong("14/11", "16:12")).to_contain_text("14 phút (chưa xác nhận)")
    with m.page.expect_download() as d:
        m.nut("Xuất Excel").click()
    assert open(d.value.path(), "rb").read(2) == b"PK"
    m.page.get_by_label("Tháng").fill("2027-03")
    expect(m.page.get_by_text("Không có ca nào trong tháng.")).to_be_visible()


# ------------------------------------------------------------------ F1.6.1 hồ sơ
def test_them_nhan_vien_va_xem_cccd_co_nhat_ky(phien, nv):
    m = _man(phien(CHU_QUAN), "F1.6.1")
    m.nut("Thêm nhân viên").click()
    luu = m.nut("Lưu hồ sơ")
    expect(luu).to_be_disabled()
    m.dien("Họ tên", "Lý Thị E2E")
    m.dien("Vị trí", "Phục vụ")
    m.page.get_by_label("Số CCCD").fill("001099012345")
    luu.click()
    m.bao("Đã thêm NV014 Lý Thị E2E")
    expect(m.page.get_by_text("Nhân viên chưa có tài khoản")).to_be_visible()
    expect(m.page.get_by_label("Số CCCD")).not_to_have_value("001099012345")
    truoc = nv.dem("nhat_ky_thao_tac")
    m.nut("Hiện").click()
    expect(m.page.get_by_label("Số CCCD")).to_have_value("001099012345")
    assert nv.dem("nhat_ky_thao_tac") == truoc + 1


@pytest.mark.parametrize("ngay,duoc", [("2026-11-15", False), ("2026-11-16", True)], ids=["con-ca-15-11", "sau-ca-cuoi"])
def test_nghi_viec_khong_duoc_con_ca_va_khoa_tai_khoan(phien, nv, may, ngay, duoc):
    m = _man(phien(CHU_QUAN), "F1.6.1")
    m.muc("Trần Văn Nam").click()
    m.dien("Ngày nghỉ việc", ngay)
    m.nut("Lưu hồ sơ").click()
    if not duoc:
        m.bao_loi("Còn ca từ ngày nghỉ việc trở đi")
        return
    m.bao("Đã lưu hồ sơ")
    than = {"tenDangNhap": "nv007", "matKhau": MAT_KHAU}
    may.dat_gio("2026-11-15 23:00:00")
    may.goi("POST", "/auth/dang-nhap", than)               # chưa đến ngày nghỉ vẫn đăng nhập được
    may.dat_gio("2026-11-16 08:00:00")
    with pytest.raises(LoiHttp, match="nhận 4"):
        may.goi("POST", "/auth/dang-nhap", than)
