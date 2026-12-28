"""P1. Đặt bàn, danh sách chờ, chuyển, gộp, tách bàn (F1.1.2 – F1.1.4, F1.8.4; QT-BG-01, 02, 05, 13, QT-KQ-07)."""
from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from ho_tro.nghiep_vu import BIA, COCA, GA, NEM, QUAN_LY_B, TEN, THU_NGAN_BAN, THU_NGAN_TT, BEP
from pages.ban_hang import ManBep, SoDoBan
from pages.co_so import Man

MAI = "2026-11-15"
SDT = "0977000222"


class DatBan(Man):
    ma, tieu_de = "F1.1.2", "Phiếu đặt bàn và danh sách chờ"

    def o_ban(self, ma: str):
        return self.page.locator(".tcard").filter(has=self.page.locator(".code", has_text=re.compile(f"^{ma}$")))

    def lap(self, ban: str | None = "B01", gio: str = "19:00", ngay: str = MAI, so: int = 4, ten: str = "Anh Bình E2E", sdt: str = SDT):
        self.nut("Lập phiếu đặt bàn").click()
        h = self.hop()
        for nhan, gt in (("Tên khách", ten), ("Số điện thoại", sdt), ("Ngày hẹn", ngay), ("Giờ hẹn", gio), ("Số khách", so)):
            self.dien(nhan, gt, h)
        if ban:
            self.o_ban(ban).click()
        return h.get_by_role("button", name="Lập phiếu và giữ bàn")

    def xem_ngay(self, ngay: str = MAI):
        self.page.get_by_label("Ngày", exact=True).fill(ngay)
        return self


def _dat(nv, ban="B01", gio=f"{MAI} 19:00:00", so=4, **them) -> dict:
    return nv.goi(THU_NGAN_BAN, "POST", "/dat-ban", {"loai": "Đặt trước", "kenh": "Điện thoại", "tenKhach": "Anh Bình E2E", "sdtKhach": SDT,
                                                     "soKhach": so, "gioHen": gio, "banId": nv.ban_id(ban), **them})


@pytest.fixture
def m(phien) -> DatBan:
    return DatBan(phien(THU_NGAN_BAN)).mo()


# ------------------------------------------------------------------ lập phiếu
def test_lap_phieu_dat_ban(m, nv):
    m.lap().click()
    m.bao(re.compile(r"Đã lập DB-\d{8}-\d+, giữ B01"))
    p = nv.may.sql("SELECT ten_khach, sdt_khach, so_khach, gio_hen, trang_thai FROM dat_ban ORDER BY id DESC LIMIT 1")[0]
    assert p == {"ten_khach": "Anh Bình E2E", "sdt_khach": SDT, "so_khach": 4, "gio_hen": f"{MAI} 19:00:00", "trang_thai": "Chờ đến"}


@pytest.mark.parametrize("thieu", [{"ten": "  "}, {"sdt": ""}, {"ngay": ""}, {"ban": None}, {"so": 0}], ids=["ten", "sdt", "ngay", "ban", "so-khach-0"])
def test_thieu_thong_tin_thi_khong_lap_duoc(m, thieu):
    if thieu.get("so") == 0:
        thieu = {**thieu, "ban": None}
    expect(m.lap(**thieu)).to_be_disabled()


@pytest.mark.parametrize("sai", [{"sdt": "12345"}, {"sdt": "09770002223"}, {"ngay": "2026-11-14", "gio": "19:59"}], ids=["sdt-5-so", "sdt-11-so", "gio-da-qua"])
def test_du_lieu_sai_bi_chan(m, nv, sai):
    truoc = nv.dem("dat_ban")
    m.lap(**sai).click()
    m.bao_loi(re.compile("."))
    expect(m.hop()).to_be_visible()                        # hộp thoại giữ nguyên để sửa
    assert nv.dem("dat_ban") == truoc


@pytest.mark.parametrize("so,ban_co", [(4, "B01"), (5, "B05"), (6, "B05")])
def test_chi_goi_y_ban_du_cho(m, so, ban_co):
    m.lap(ban=None, so=so)
    expect(m.o_ban(ban_co)).to_be_visible()
    expect(m.o_ban("B01")).to_have_count(1 if so <= 4 else 0)
    expect(m.o_ban("P01")).to_have_count(0)                # phòng VIP đặt ở F1.1.5


def test_khong_co_ban_du_7_cho(m):
    m.lap(ban=None, so=7)
    expect(m.page.get_by_text("Không có bàn nào đủ 7 chỗ.")).to_be_visible()


@pytest.mark.parametrize("gio,duoc", [("16:59", True), ("17:00", True), ("17:01", False), ("19:00", False), ("20:59", False), ("21:00", True)])
def test_khung_trung_2_gio(m, nv, gio, duoc):
    """QT-BG-02: B01 đã đặt 19:00, cùng bàn phải cách ít nhất 2 giờ."""
    _dat(nv)
    m.lap(gio=gio).click()
    m.bao("Đã lập DB-") if duoc else m.bao_loi("đã có đặt bàn khác trong khung giờ này")
    assert nv.dem("dat_ban", "ban_id = ? AND substr(gio_hen, 1, 10) = ?", (nv.ban_id("B01"), MAI)) == (2 if duoc else 1)


# ------------------------------------------------------------------ sửa, hủy, không đến
def test_sua_so_khach_va_doi_ban(m, nv):
    p = _dat(nv)
    m.xem_ngay().muc("Anh Bình E2E").click()
    m.nut("Sửa phiếu").click()
    m.dien("Số khách", 6, m.hop())
    m.o_ban("B06").click()
    m.hop().get_by_role("button", name="Lưu").click()
    m.bao("Đã lưu DB-")
    assert nv.may.sql("SELECT so_khach, ban_id FROM dat_ban WHERE id = ?", (p["id"],))[0] == {"so_khach": 6, "ban_id": nv.ban_id("B06")}


def test_doi_sang_ban_da_co_khach_dat_bi_chan(m, nv):
    _dat(nv, "B02", tenKhach="Người đặt trước")
    p = _dat(nv, "B01")
    m.xem_ngay().muc("Anh Bình E2E").click()
    m.nut("Sửa phiếu").click()
    m.o_ban("B02").click()
    m.hop().get_by_role("button", name="Lưu").click()
    m.bao_loi("đã có đặt bàn khác trong khung giờ này")
    assert nv.may.gt("SELECT ban_id FROM dat_ban WHERE id = ?", (p["id"],)) == nv.ban_id("B01")


def test_huy_dat_ban_phai_co_ly_do(m, nv):
    p = _dat(nv)
    m.xem_ngay().nut("Hủy đặt bàn").click()
    expect(m.hop().get_by_role("button", name="Hủy phiếu")).to_be_disabled()
    m.xac_nhan("Hủy phiếu", "Khách báo bận")
    m.bao("Đã hủy DB-")
    assert nv.may.gt("SELECT trang_thai FROM dat_ban WHERE id = ?", (p["id"],)) == "Đã hủy"
    _dat(nv)                                               # bàn được nhả, đặt lại cùng giờ được


@pytest.mark.parametrize("may", [{"gio": "2026-11-14 18:00:00"}], indirect=True, ids=["18-gio"])
@pytest.mark.parametrize("gio,duoc", [("19:14:00", False), ("19:15:30", True)], ids=["qua-14-phut", "qua-15-phut"])
def test_khach_khong_den_chi_ghi_sau_15_phut(phien, nv, may, gio, duoc):
    p = _dat(nv, gio="2026-11-14 19:00:00")
    may.dat_gio("2026-11-14 " + gio)
    m = DatBan(phien(THU_NGAN_BAN)).mo()
    m.muc("Anh Bình E2E").click()
    m.nut("Khách không đến").click()
    m.xac_nhan("Xác nhận")
    m.bao("Đã ghi khách không đến") if duoc else m.bao_loi("Chưa quá giờ hẹn 15 phút")
    assert nv.may.gt("SELECT trang_thai FROM dat_ban WHERE id = ?", (p["id"],)) == ("Không đến" if duoc else "Chờ đến")


def test_danh_sach_cho(m, nv):
    m.nut("Thêm vào danh sách chờ").click()
    h = m.hop()
    expect(h.get_by_role("button", name="Thêm", exact=True)).to_be_disabled()
    m.dien("Tên khách", "Nhóm chị Hà", h)
    h.get_by_role("button", name="Thêm", exact=True).click()
    m.bao("Đã thêm vào danh sách chờ")
    m.muc("Nhóm chị Hà").click()
    m.nut("Khách bỏ chờ").click()
    m.xac_nhan("Hủy phiếu", "Khách đi quán khác")
    m.bao("Đã hủy")
    assert nv.may.gt("SELECT trang_thai FROM dat_ban WHERE ten_khach = 'Nhóm chị Hà'") == "Đã hủy"


# ------------------------------------------------------------------ đặt online (F1.8.4)
class DatOnline(Man):
    ma = "F1.8.4"

    def __init__(self, page: Page):
        super().__init__(page)
        self.nut_gui = page.get_by_role("button", name="Gửi yêu cầu đặt bàn")

    def khai(self, ngay=MAI, gio="19:00", ten="Khách web", sdt=SDT, so=None) -> "DatOnline":
        p = self.page
        p.get_by_label("Ngày", exact=True).fill(ngay)
        if gio:
            p.get_by_label("Giờ đến").select_option(gio)
        p.get_by_label("Họ tên").fill(ten)
        p.get_by_label("Số điện thoại", exact=True).fill(sdt)
        if so is not None:
            o = p.locator(".stepper b")
            n = int(o.inner_text())
            for _ in range(abs(so - n)):
                p.get_by_role("button", name="Thêm 1 khách" if so > n else "Bớt 1 khách").click()
            expect(o).to_have_text(str(so))
        return self


def _tra_cuu(p, sdt: str | None = None):
    """Tra cứu bằng số điện thoại và mã gửi về số đó (QT-KQ-07, NFR-10); đặt xong thì số đã điền sẵn."""
    if sdt:
        p.get_by_label("Số điện thoại đã đặt").fill(sdt)
    p.get_by_role("button", name="Gửi mã", exact=True).click()
    ma = re.search(r"Mã của bạn: (\d{6})", p.locator("aside").get_by_text("Mã của bạn").inner_text())[1]
    p.get_by_label("Mã xác nhận tra cứu").fill(ma)
    p.get_by_role("button", name="Xem đặt bàn").click()


def test_khach_dat_online_thu_ngan_xac_nhan_khach_thay(phien, nv):
    kh, tn = phien(None), phien(THU_NGAN_BAN)
    w = DatOnline(kh).mo().khai()
    kh.get_by_role("button", name="Sân trước", exact=True).click()
    w.nut_gui.click()
    expect(kh.get_by_role("heading", name="Đã gửi yêu cầu đặt bàn")).to_be_visible()
    m = DatBan(tn).mo().xem_ngay()
    tn.get_by_role("button", name=re.compile("^Yêu cầu online")).click()
    m.muc("Khách web").click()
    expect(m.nut("Xác nhận và giữ bàn")).to_be_disabled()
    expect(m.o_ban("B01")).to_have_count(0)                # khách chọn sân, chỉ gợi ý bàn sân
    m.o_ban("S05").click()
    m.nut("Xác nhận và giữ bàn").click()
    m.bao("Đã xác nhận, giữ S05")
    _tra_cuu(kh)
    expect(kh.locator("aside .li")).to_contain_text("Chờ đến")
    expect(kh.locator("aside .li")).to_contain_text("S05")


def test_tu_choi_yeu_cau_online_khach_thay_ly_do(phien, nv):
    kh, tn = phien(None), phien(THU_NGAN_BAN)
    DatOnline(kh).mo().khai().nut_gui.click()
    expect(kh.get_by_role("heading", name="Đã gửi yêu cầu đặt bàn")).to_be_visible()
    m = DatBan(tn).mo().xem_ngay()
    tn.get_by_role("button", name=re.compile("^Yêu cầu online")).click()
    m.nut("Từ chối yêu cầu").click()
    m.xac_nhan("Từ chối", "Tối 15/11 quán kín bàn")
    m.bao("Đã từ chối yêu cầu")
    _tra_cuu(kh)
    expect(kh.locator("aside .li")).to_contain_text("Tối 15/11 quán kín bàn")


@pytest.mark.parametrize("so,duoc", [(1, True), (12, True), (13, False)])
def test_so_khach_dat_online(phien, nv, so, duoc):
    w = DatOnline(phien(None)).mo().khai(so=so)
    if duoc:
        w.nut_gui.click()
        expect(w.page.get_by_role("heading", name="Đã gửi yêu cầu đặt bàn")).to_be_visible()
        assert nv.may.gt("SELECT so_khach FROM dat_ban ORDER BY id DESC LIMIT 1") == so
    else:
        expect(w.nut_gui).to_be_disabled()
        expect(w.page.get_by_text("Nhóm trên 12 khách")).to_be_visible()


def test_khong_bot_duoi_1_khach(phien):
    w = DatOnline(phien(None)).mo().khai(so=1)
    w.page.get_by_role("button", name="Bớt 1 khách").click()
    expect(w.page.locator(".stepper b")).to_have_text("1")


@pytest.mark.parametrize("may,dau", [({"gio": "2026-11-14 19:59:00"}, "21:00"), ({"gio": "2026-11-14 20:01:00"}, "21:30")], indirect=["may"], ids=["con-61-phut", "con-59-phut"])
def test_dat_online_hom_nay_phai_truoc_60_phut(phien, dau):
    w = DatOnline(phien(None)).mo()
    w.page.get_by_label("Ngày", exact=True).fill("2026-11-14")
    expect(w.page.get_by_label("Giờ đến").locator("option").first).to_have_text(dau)


@pytest.mark.parametrize("may", [{"gio": "2026-11-14 19:59:00"}], indirect=True, ids=["19h59"])
def test_mo_trang_lau_roi_moi_gui_thi_may_chu_chan(phien, nv, may):
    """Chọn 21:00 lúc 19:59 rồi để trang mở tới 20:30: còn 30 phút nên máy chủ phải chặn (QT-KQ-07)."""
    w = DatOnline(phien(None)).mo().khai(ngay="2026-11-14", gio="21:00")
    may.dat_gio("2026-11-14 20:30:00")
    truoc = nv.dem("dat_ban")
    w.nut_gui.click()
    expect(w.page.get_by_role("alert")).to_be_visible()
    assert nv.dem("dat_ban") == truoc


@pytest.mark.parametrize("may", [{"gio": "2026-11-14 22:01:00"}], indirect=True, ids=["22h01"])
def test_het_gio_nhan_dat_trong_ngay(phien):
    w = DatOnline(phien(None)).mo()
    w.page.get_by_label("Ngày", exact=True).fill("2026-11-14")
    expect(w.page.get_by_text("Hôm nay đã hết giờ nhận đặt")).to_be_visible()
    expect(w.nut_gui).to_be_disabled()


@pytest.mark.parametrize("sai", [{"ten": "  "}, {"sdt": "09770"}, {"ngay": ""}], ids=["thieu-ten", "sdt-5-so", "thieu-ngay"])
def test_dat_online_thieu_thong_tin(phien, sai):
    if "ngay" in sai:
        w = DatOnline(phien(None)).mo().khai()
        w.page.get_by_label("Ngày", exact=True).fill("")
    else:
        w = DatOnline(phien(None)).mo().khai(**sai)
    expect(w.nut_gui).to_be_disabled()


def test_khach_huy_dat_bang_ma_xac_nhan(phien, nv):
    kh = phien(None)
    DatOnline(kh).mo().khai().nut_gui.click()
    expect(kh.get_by_role("heading", name="Đã gửi yêu cầu đặt bàn")).to_be_visible()
    _tra_cuu(kh)
    kh.get_by_role("button", name="Hủy đặt bàn").click()
    expect(kh.locator("aside").get_by_text("Mã của bạn")).to_have_count(2)                 # mã tra cứu và mã hủy riêng
    ma = re.search(r"Mã của bạn: (\d{6})", kh.locator("aside").get_by_text("Mã của bạn").last.inner_text())[1]
    sai = f"{(int(ma) + 1) % 1_000_000:06d}"
    kh.get_by_label("Mã xác nhận hủy").fill(sai)
    kh.get_by_role("button", name="Xác nhận hủy").click()
    expect(kh.locator("aside").get_by_role("alert")).to_be_visible()
    assert nv.may.gt("SELECT trang_thai FROM dat_ban ORDER BY id DESC LIMIT 1") == "Chờ xác nhận"
    kh.get_by_label("Mã xác nhận hủy").fill(ma)
    kh.get_by_role("button", name="Xác nhận hủy").click()
    expect(kh.locator("aside .li")).to_contain_text("Đã hủy")


def test_tra_cuu_sdt_khong_co_dat_ban(phien):
    w = DatOnline(phien(None)).mo()
    _tra_cuu(w.page, "0966123123")
    expect(w.page.get_by_text("Không có đặt bàn nào.")).to_be_visible()


# ------------------------------------------------------------------ F1.1.3 chuyển, gộp
class ChuyenGop(Man):
    ma, tieu_de = "F1.1.3", "Chuyển và gộp bàn"

    def o_ban(self, the: str, ma: str):
        return self.the(the).locator(".tcard").filter(has=self.page.locator(".code", has_text=re.compile(f"^{ma}$")))

    def lam(self, nguon: str, dich: str, gop: bool = False) -> None:
        if gop:
            self.nut("Gộp bàn").click()
        self.o_ban("Bàn nguồn", nguon).click()
        self.o_ban("Bàn đích", dich).click()
        if gop:
            self.nut(f"Dồn hết sang {dich}").click()
        self.nut(f"Gộp {nguon} vào {dich}" if gop else f"Chuyển {nguon} sang {dich}").click()


def test_chuyen_ban_giu_gio_goi_va_bep_doi_so_ban(phien, nv):
    o = nv.ban_co_mon("B05", {GA: 1})
    goi = nv.may.gt("SELECT thoi_diem_goi FROM dong_order WHERE don_goi_mon_id = ?", (o,))
    bep = ManBep(phien(BEP)).mo()
    expect(bep.phieu("B05")).to_have_count(1)
    m = ChuyenGop(phien(THU_NGAN_BAN)).mo()
    m.lam("B05", "B01")
    m.bao("Đã chuyển B05 sang B01")
    assert (nv.trang_thai_ban("B05"), nv.trang_thai_ban("B01")) == ("Chờ dọn", "Đang phục vụ")
    assert nv.may.gt("SELECT thoi_diem_goi FROM dong_order WHERE don_goi_mon_id = ?", (o,)) == goi
    expect(bep.phieu("B01")).to_have_count(1, timeout=20_000)
    expect(bep.phieu("B05")).to_have_count(0)


def test_chuyen_ban_huy_hoa_don_tam(phien, nv):
    o = nv.cho_thanh_toan("B05", {BIA: 2})
    h = nv.lap_hd(o)
    m = ChuyenGop(phien(THU_NGAN_BAN)).mo()
    m.lam("B05", "B01")
    m.bao("Đã chuyển B05 sang B01")
    assert nv.may.gt("SELECT trang_thai FROM hoa_don WHERE id = ?", (h["id"],)) == "Đã hủy"


def test_canh_bao_ban_dich_thieu_cho(phien, nv):
    nv.goi_mon(nv.mo_ban("B05", 6), {BIA: 1})
    m = ChuyenGop(phien(THU_NGAN_BAN)).mo()
    m.o_ban("Bàn nguồn", "B05").click()
    m.o_ban("Bàn đích", "B01").click()
    expect(m.page.get_by_text("B01 có 4 chỗ, sau khi chuyển là 6 khách.")).to_be_visible()


def test_thu_ngan_khong_chuyen_ban_thuong_sang_phong_vip(phien, nv):
    """QT-BG-05: chuyển giữa bàn thường và phòng VIP cần quản lý ca."""
    nv.ban_co_mon("B05", {BIA: 1})
    m = ChuyenGop(phien(THU_NGAN_BAN)).mo()
    m.o_ban("Bàn nguồn", "B05").click()
    expect(m.o_ban("Bàn đích", "B01")).to_be_visible()
    if m.o_ban("Bàn đích", "P01").count():
        m.o_ban("Bàn đích", "P01").click()
        m.nut("Chuyển B05 sang P01").click()
        m.bao_loi("QT-BG-01")
    assert nv.trang_thai_ban("P01") == "Trống"


def test_quan_ly_ca_chuyen_ban_thuong_sang_phong_vip(phien, nv):
    nv.ban_co_mon("B05", {BIA: 1})
    m = ChuyenGop(phien(QUAN_LY_B)).mo()
    m.lam("B05", "P01")
    m.bao("Đã chuyển B05 sang P01")
    assert nv.trang_thai_ban("P01") == "Đang phục vụ"


def test_gop_ban_cong_khach_va_mon(phien, nv):
    a, b = nv.ban_co_mon("B05", {BIA: 2}, 3), nv.ban_co_mon("B06", {COCA: 1}, 2)
    m = ChuyenGop(phien(THU_NGAN_BAN)).mo()
    m.lam("B05", "B06", gop=True)
    m.bao("Đã gộp B05 vào B06")
    assert nv.trang_thai_ban("B05") == "Chờ dọn"
    assert nv.may.gt("SELECT so_khach FROM don_goi_mon WHERE id = ?", (b,)) == 5
    assert nv.may.gt("SELECT sum(so_luong_tinh * gia_luc_goi) FROM v_dong_order WHERE don_goi_mon_id = ?", (b,)) == 56_000
    assert nv.may.gt("SELECT trang_thai FROM don_goi_mon WHERE id = ?", (a,)) != "Đang mở"


def test_khong_gop_ban_da_tra_mot_phan(phien, nv):
    """B05 tách hai hóa đơn, trả một; phần còn lại không được nhập vào bàn khác."""
    o = nv.cho_thanh_toan("B05", {BIA: 4})
    d = nv.may.gt("SELECT id FROM dong_order WHERE don_goi_mon_id = ?", (o,))
    hs = nv.goi(THU_NGAN_TT, "POST", f"/order/{o}/hoa-don", {"tach": [[{"dongOrderId": d, "soLuong": 2}], [{"dongOrderId": d, "soLuong": 2}]]})
    nv.tra(hs[0])
    nv.ban_co_mon("B06", {BIA: 1})
    m = ChuyenGop(phien(THU_NGAN_BAN)).mo()
    m.lam("B05", "B06", gop=True)
    m.bao_loi("đã thanh toán một phần")


# ------------------------------------------------------------------ F1.1.4 tách bàn
@pytest.fixture
def tach(phien, nv):
    o = nv.goi_mon(nv.mo_ban("B05", 6), {BIA: 24, NEM: 2})
    m = Man(phien(THU_NGAN_BAN))
    m.ma = "F1.1.4"
    m.mo("?ban=B05")
    m.dong_id = o
    return m


def _chon_tach(m, bia: int, nem: int = 0, khach: int = 2, dich: str = "B06"):
    for ten, n in ((TEN[BIA], bia), (TEN[NEM], nem)):
        for _ in range(n):
            m.nut("Thêm " + ten).click()
    m.o("Bàn Trống").select_option(dich)
    m.dien("Số khách ở bàn đích", khach)
    return m.nut("Tách sang " + dich)


def test_tach_ban_vi_du_qt_bg_13(tach, nv):
    """24 bia và 2 nem, 2 khách sang B06 mang 6 chai: B06 có dòng bia 6 cùng giờ gọi, giá; B05 còn 18 và 2 nem."""
    _chon_tach(tach, 6).click()
    expect(tach.page).to_have_url(re.compile("F1-1-1$"))
    goc = nv.may.sql("SELECT b.ma, d.mon_id, d.so_luong_tinh AS sl, d.thoi_diem_goi, d.gia_luc_goi FROM v_dong_order d JOIN don_goi_mon o ON o.id = d.don_goi_mon_id"
                     " JOIN ban b ON b.id = o.ban_id WHERE o.trang_thai = 'Đang mở' ORDER BY b.ma, d.mon_id")
    assert [(x["ma"], x["mon_id"], x["sl"]) for x in goc] == [("B05", NEM, 2), ("B05", BIA, 18), ("B06", BIA, 6)]
    assert len({x["thoi_diem_goi"] for x in goc if x["mon_id"] == BIA}) == 1
    assert nv.may.gt("SELECT luong_dang_giu FROM v_ton_kha_dung WHERE nguyen_lieu_id = 1") == 24


def test_tach_het_mon_bi_chan(tach):
    expect(_chon_tach(tach, 24, 2)).to_be_disabled()
    expect(tach.page.get_by_text("Muốn chuyển hết thì dùng Chuyển bàn.")).to_be_visible()


@pytest.mark.parametrize("khach,duoc", [(0, False), (1, True), (5, True), (6, False)])
def test_so_khach_ban_dich(tach, khach, duoc):
    nut = _chon_tach(tach, 1, khach=khach)
    expect(nut).to_be_enabled() if duoc else expect(nut).to_be_disabled()


def test_khong_tach_qua_so_luong_da_goi(tach):
    _chon_tach(tach, 1, 3)
    expect(tach.dong(TEN[NEM]).locator(".stepper b")).to_have_text("2")


def test_ban_vip_khong_co_trong_ban_dich_cua_ban_thuong(tach):
    assert not [x for x in tach.o("Bàn Trống").locator("option").all_inner_texts() if x.startswith("P0")]


def test_so_do_ban_sau_khi_tach_hien_hai_ban_dang_phuc_vu(tach):
    _chon_tach(tach, 6).click()
    s = SoDoBan(tach.page)
    for ma in ("B05", "B06"):
        expect(s.trang_thai(ma)).to_have_text("Đang phục vụ")


@pytest.mark.parametrize("nguon,dich", [("B05", "P02"), ("P01", "B06")])
def test_quan_ly_ca_tach_ban_co_phong_vip(phien, nv, nguon, dich):
    """VL-48: mở từ nút Tách bàn này của màn chuyển, gộp; tách giữa bàn thường và phòng VIP được cả hai chiều."""
    nv.ban_co_mon(nguon, {BIA: 6}, 4)
    m = ChuyenGop(phien(QUAN_LY_B)).mo()
    m.o_ban("Bàn nguồn", nguon).click()
    m.page.get_by_role("link", name="Tách bàn này").click()
    _chon_tach(m, 2, dich=dich).click()
    expect(m.page).to_have_url(re.compile("F1-1-1$"))
    assert nv.trang_thai_ban(dich) == "Đang phục vụ"
