"""P3. Trang chủ, thực đơn, 404, menu, thông báo, mất kết nối, màn hình nhỏ và độ đọc được của chữ (NFR-08, NFR-09, NFR-11)."""
from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from ho_tro.nghiep_vu import BAR, BEP, BIA, CHU_QUAN, KHO, PHUC_VU_SAN, PHUC_VU_T1, QUAN_LY_B
from pages.co_so import Man


def _man(page: Page, ma: str, ts: str = "") -> Man:
    m = Man(page)
    m.ma = ma
    return m.mo(ts)


# ------------------------------------------------------------------ trang ngoài
def test_dat_ban_nhanh_o_trang_chu_mang_sang_man_dat_ban(phien):
    page = phien(None)
    page.goto("/")
    page.locator("#dn-ngay").fill("2026-11-20")
    page.locator("#dn-gio").select_option("20:30")
    page.locator("#dn-khach").select_option("8")
    page.locator("#dn-khu").select_option("Tầng 1")
    page.get_by_role("button", name="Tiếp tục").click()
    expect(page).to_have_url(re.compile("F1-8-4$"))
    m = Man(page)
    expect(page.locator(".bk input[type=date]").first).to_have_value("2026-11-20")
    expect(page.get_by_label("Giờ đến")).to_have_value("20:30")
    expect(page.locator(".bk .stepper b")).to_have_text("8")
    expect(m.nut("Phòng VIP Phòng riêng, nhận trang trí tiệc")).to_have_attribute("aria-pressed", "false")


@pytest.mark.parametrize("khu,ten_khu", [("Sân", "Sân trước"), ("Tầng 1", "Tầng 1")], ids=["san-mac-dinh", "tang-1"])
def test_khu_chon_o_trang_chu_duoc_chon_san_o_man_dat_ban(phien, khu, ten_khu):
    """Khách đã chọn khu thì màn đặt bàn phải giữ lựa chọn đó, không quay về "Quán xếp giúp"."""
    page = phien(None)
    page.goto("/")
    page.locator("#dn-khu").select_option(khu)
    page.get_by_role("button", name="Tiếp tục").click()
    expect(page.locator(".bk .opt-row .chip.on")).to_have_text(ten_khu)


@pytest.mark.parametrize("so_khach", ["12", "13", "20"])
def test_so_khach_chon_duoc_o_trang_chu_phai_dat_duoc_hoac_duoc_bao(phien, so_khach):
    """Trang chủ cho chọn đến 20 người; đặt online chỉ nhận 12. Quá 12 phải báo rõ, không gửi được."""
    page = phien(None)
    page.goto("/")
    page.locator("#dn-khach").select_option(so_khach)
    page.get_by_role("button", name="Tiếp tục").click()
    gui = page.get_by_role("button", name="Gửi yêu cầu đặt bàn")
    expect(gui).to_be_visible()
    if so_khach != "12":
        expect(page.locator(".bk").get_by_text(re.compile("12 (khách|người)|gọi", re.I)).first).to_be_visible()
        expect(gui).to_be_disabled()


def test_thuc_don_hien_du_mon_dang_ban_va_het_mon(phien, nv):
    page = phien(None)
    page.goto("/thuc-don")
    expect(page.locator(".item").first).to_be_visible()
    expect(page.locator(".item")).to_have_count(nv.dem("mon", "trang_thai <> 'Ngừng kinh doanh'"))
    muc = page.locator(".item").filter(has_text="Mực nướng sa tế")
    expect(muc).to_contain_text("Hết món")
    page.locator(".menu-tabs").get_by_role("link", name="Bia", exact=True).click()
    expect(page).to_have_url(re.compile("#bia$"))
    expect(page.locator("#bia")).to_be_in_viewport()


def test_bam_mon_mo_chi_tiet_co_mo_ta_va_thoi_gian(phien, nv):
    page = phien(None)
    page.goto("/thuc-don")
    page.locator(".item").filter(has_text="Gà rang muối").click()
    expect(page).to_have_url(re.compile("/thuc-don/4$"))
    expect(page.get_by_role("heading", level=1)).to_have_text("Gà rang muối (nửa con)")
    expect(page.locator(".mon-ct")).to_contain_text("180.000 đ")
    expect(page.locator(".mon-ct-tg b")).to_have_text(re.compile(r"^Chế biến trong khoảng \d+ phút$"))
    expect(page.locator(".mon-ct-mt")).to_have_text(nv.may.gt("SELECT mo_ta FROM mon WHERE id = 4"))
    page.locator(".mon-khac-ds a").first.click()                      # sang món khác cùng nhóm
    expect(page.get_by_role("heading", level=1)).not_to_have_text("Gà rang muối (nửa con)")
    page.locator(".breadcrumb").get_by_role("link", name="Thực đơn").click()
    expect(page).to_have_url(re.compile("/thuc-don$"))
    page.goto("/thuc-don/9999")
    expect(page.get_by_role("heading", name="Không có món này")).to_be_visible()


def test_moi_mon_deu_co_anh(phien):
    """Món nào trên thực đơn cũng có ảnh tải được; trang chi tiết ghi nguồn ảnh minh họa."""
    page = phien(None)
    page.goto("/thuc-don")
    expect(page.locator(".item").first).to_be_visible()
    thieu = page.evaluate(r"""async () => {
        const tai = (src) => new Promise((r) => { const i = new Image(); i.onload = () => r(true); i.onerror = () => r(false); i.src = src; });
        const ds = await Promise.all([...document.querySelectorAll(".item")].map(async (e) => {
            const u = (getComputedStyle(e.querySelector(".ph")).backgroundImage.match(/url\("([^"]+)"\)$/) || [])[1];
            return u && await tai(u) && await tai(u.replace("/nho/", "/")) ? null : e.querySelector(".nm").textContent;
        }));
        return ds.filter(Boolean);
    }""")
    assert thieu == []
    page.locator(".item").filter(has_text="Rau muống xào tỏi").click()
    expect(page.locator(".mon-ct")).to_contain_text("Ảnh minh họa: Andy Wright, CC BY 2.0")


@pytest.mark.cho_loi_500
def test_thuc_don_mat_ket_noi_roi_thu_lai(phien):
    page = phien(None)
    page.route("**/api/app-khach/thuc-don", lambda r: r.abort())
    page.goto("/thuc-don")
    loi = page.locator(".banner.b-danger")
    expect(loi).to_contain_text("Không kết nối được máy chủ")
    page.unroute("**/api/app-khach/thuc-don")
    loi.get_by_role("button", name="Thử lại").click()
    expect(page.locator(".item").first).to_be_visible()


def test_duong_dan_cu_va_404(phien):
    page = phien(None)
    page.goto("/man-hinh/F1-8-4.html")
    expect(page).to_have_url(re.compile("/man-hinh/F1-8-4$"))
    page.goto("/thuc-don.html")
    expect(page).to_have_url(re.compile("/thuc-don$"))
    page.goto("/khong-co")
    page.get_by_role("link", name="Về trang chủ").click()
    expect(page.get_by_role("link", name="Đặt bàn ngay")).to_be_visible()


def test_bang_doi_chieu_bfd_du_78_man(phien):
    page = phien(None)
    page.goto("/kiem-tra-bfd")
    expect(page.locator("tr.leaf")).to_have_count(78)


# ------------------------------------------------------------------ khung ứng dụng
def test_tim_chuc_nang_khong_dau(phien):
    m = _man(phien(CHU_QUAN), "F1.7.1")
    m.nut("Mở menu").click()
    o = m.page.get_by_placeholder("Tìm chức năng")
    muc = m.page.locator("a.dw-i")
    o.fill("dinh muc")
    expect(muc).to_have_text(["Định mức món"])
    o.fill("khong co dau")
    expect(muc).to_have_count(0)
    o.fill("")
    m.page.keyboard.press("Escape")
    expect(m.page.locator("body")).not_to_have_class(re.compile("menu-open"))


def test_thong_bao_doc_roi_mo_dung_man(phien, nv):
    """Bếp báo xong thì phục vụ có thông báo; bấm vào mở màn bàn của khu và giảm số chưa đọc."""
    nv.lam_xong(nv.goi_mon(nv.mo_ban("B05"), {BIA: 1})[BIA], BAR)
    page = phien(PHUC_VU_T1)
    m = _man(page, "F1.2.2")
    dem = page.locator(".topbar .badge")
    expect(dem).to_be_visible()
    truoc = int(dem.inner_text())
    m.nut(re.compile("^Thông báo")).first.click()
    page.locator(".tb-pop.show a.pop-i:not(.muted)").first.click()
    expect(page).to_have_url(re.compile("F1-2-1"))
    if truoc > 1:
        expect(dem).to_have_text(str(truoc - 1))
        m.nut(re.compile("^Thông báo")).first.click()
        page.get_by_text("Đánh dấu đã đọc hết").click()
    expect(dem).to_have_count(0)


def test_mat_ket_noi_khi_luu_khong_mat_du_lieu_dang_nhap(phien, nv):
    m = _man(phien(QUAN_LY_B), "F1.6.3")
    m.dong("Nguyễn Thị Mai").click()
    m.page.locator(".seg").get_by_text("Tầng 1").click()
    m.dien("Lý do", "Trời mưa")
    m.page.route("**/api/nhan-vien/dieu-chuyen", lambda r: r.abort())
    m.nut("Lưu điều chuyển").click()
    m.bao_loi("Không kết nối được máy chủ")
    expect(m.o("Lý do")).to_have_value("Trời mưa")
    assert nv.dem("dieu_chuyen_trong_ca", "ly_do = 'Trời mưa'") == 0
    m.page.unroute("**/api/nhan-vien/dieu-chuyen")
    m.nut("Lưu điều chuyển").click()
    m.bao("Đã điều chuyển")
    assert nv.dem("dieu_chuyen_trong_ca", "ly_do = 'Trời mưa'") == 1


# ------------------------------------------------------------------ màn hình nhỏ
def _tran(page: Page) -> int:
    return page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")


@pytest.mark.parametrize("rong", [360, 390])
@pytest.mark.parametrize("duong", ["/", "/thuc-don", "/man-hinh/F1-8-1", "/man-hinh/F1-8-2", "/man-hinh/F1-8-3", "/man-hinh/F1-8-4", "qr"])
def test_trang_khach_tren_dien_thoai_khong_tran_ngang(phien, nv, rong, duong):
    if duong == "qr":
        nv.mo_ban("B05")
        duong = "/man-hinh/F1-8-5?ban=" + nv.ma_qr("B05")
    khach = nv.khach_mau() if duong[-1] in "23" else None
    page = phien(khach=khach, viewport={"width": rong, "height": 800}, is_mobile=True, has_touch=True)
    page.goto(duong)
    expect(page.locator("h1, h2").first).to_be_visible()
    expect(page.get_by_text(re.compile("^Đang tải"))).to_have_count(0)
    assert _tran(page) <= 1


@pytest.mark.parametrize("co", [(1024, 768), (768, 1024)], ids=["ngang", "doc"])
@pytest.mark.parametrize("ma", ["F1.2.1", "F1.2.2"])
def test_man_phuc_vu_tren_may_tinh_bang(phien, nv, co, ma):
    """NFR-09."""
    nv.ban_co_mon("S03", {BIA: 2})
    page = phien(PHUC_VU_SAN, viewport={"width": co[0], "height": co[1]}, has_touch=True)
    m = _man(page, ma, "?ban=S03" if ma == "F1.2.2" else "")
    expect(page.locator(".app-main").get_by_text("S03").first).to_be_visible()
    assert _tran(page) <= 1
    assert m.nut("Mở menu").bounding_box()["x"] >= 0


# ------------------------------------------------------------------ chữ đọc được
_TUONG_PHAN = """() => {
  const so = (c) => { const m = c.match(/[\\d.]+/g).map(Number); return m.length > 3 ? m : [...m, 1]; };
  const sang = (c) => { const f = c.slice(0, 3).map((v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
  const nen = (e) => { for (; e; e = e.parentElement) { const s = getComputedStyle(e); if (s.backgroundImage !== 'none') return null; const c = so(s.backgroundColor); if (c[3] === 1) return c; if (c[3] > 0) return null; } return [255, 255, 255, 1]; };
  const kq = [];
  for (const e of document.querySelectorAll('.app-main h1, .app-main h2, .app-main h3, .app-main td, .app-main .t2, .app-main button:not(:disabled)')) {
    if (!e.offsetParent || ![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue;
    const b = nen(e); if (!b) continue;
    const a = sang(so(getComputedStyle(e).color)), c = sang(b), t = (Math.max(a, c) + .05) / (Math.min(a, c) + .05);
    if (t < 3) kq.push(e.textContent.trim().slice(0, 40) + ' ' + t.toFixed(2));
  }
  return kq;
}"""


@pytest.mark.parametrize("nd,ma", [(BAR, "F1.4.10"), (BAR, "F1.4.3"), (BAR, "F1.4.13"), (BEP, "F1.4.4"), (BEP, "F1.2.4"), (KHO, "F1.4.10")],
                         ids=["bar-kiem-ke", "bar-de-nghi", "bar-can-han", "bep-nhap-kho", "bep-che-bien", "kho-kiem-ke"])
def test_chu_du_tuong_phan(phien, nd, ma):
    """Ngưỡng 3:1 là mức thấp nhất của WCAG AA cho chữ lớn; chữ thường cần 4,5:1."""
    m = _man(phien(nd), ma)
    expect(m.page.locator(".app-main h1, .app-main h2, .app-main h3, .kds").first).to_be_visible()
    m.page.wait_for_load_state("networkidle")
    mo = m.page.evaluate(_TUONG_PHAN)
    assert not mo, "Chữ khó đọc (tỷ lệ tương phản < 3): " + "; ".join(mo[:12])
