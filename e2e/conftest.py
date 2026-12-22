"""Fixture của bộ E2E. Mỗi ca thử bắt đầu từ CSDL mẫu nguyên vẹn; ảnh chụp và trace được lưu khi fail."""
from __future__ import annotations

import json
import os
import re
from datetime import datetime

import pytest
from playwright.sync_api import BrowserContext, Page, expect

from ho_tro import may_chu
from ho_tro.may_chu import GIO_MAU, MayChu
from ho_tro.nghiep_vu import NghiepVu, NguoiDung

expect.set_options(timeout=10_000)

# window.print của trình duyệt mở hộp thoại hệ điều hành: ghi lại nội dung in thay vì mở
_GHI_LAI_IN = """
window.__banIn = [];
window.print = () => {
  const k = document.querySelector('#in-hoa-don, #in-trang');
  window.__banIn.push(k ? k.innerText || k.textContent : 'TRANG');
  window.dispatchEvent(new Event('afterprint'));
};
"""


def pytest_configure(config):
    if not hasattr(config, "workerinput"):          # tiến trình điều khiển: dựng một lần cho mọi tiến trình con
        if not (config.option.collectonly or config.option.help):
            config._csdl_that = may_chu.bam_csdl_that()
            may_chu.chuan_bi()


def pytest_unconfigure(config):
    truoc = getattr(config, "_csdl_that", None)
    if truoc is not None and truoc != may_chu.bam_csdl_that():
        print("\nCẢNH BÁO: backend/quan_nhau.db đã đổi trong lúc chạy E2E. Kiểm xem có ai đang mở hệ thống thật không.")


@pytest.fixture(scope="session")
def _may_chu():
    m = MayChu(os.environ.get("PYTEST_XDIST_WORKER", "chinh"))
    m.bat()
    yield m
    m.tat()


@pytest.fixture
def may(_may_chu, request) -> MayChu:
    """Máy chủ với CSDL mới. Đổi giờ bắt đầu: @pytest.mark.parametrize('may', [{...}], indirect=True) hoặc may.dat_lai(...)."""
    _may_chu.dat_lai(**getattr(request, "param", {}))
    return _may_chu


@pytest.fixture
def nv(may) -> NghiepVu:
    return NghiepVu(may)


class GiamSat:
    """Gom lỗi JavaScript và phản hồi 5xx của mọi trang trong ca thử."""

    def __init__(self) -> None:
        self.loi: list[str] = []

    def theo_doi(self, page: Page) -> None:
        page.on("pageerror", lambda e: self.loi.append(f"Lỗi JavaScript ở {page.url}: {e}"))
        page.on("response", lambda r: self.loi.append(f"{r.status} {r.request.method} {r.url}") if r.status >= 500 else None)


@pytest.fixture
def giam_sat(request):
    g = GiamSat()
    yield g
    if not request.node.get_closest_marker("cho_loi_500"):
        assert not g.loi, "Trang phát sinh lỗi:\n" + "\n".join(g.loi)


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "locale": "vi-VN", "timezone_id": "Asia/Ho_Chi_Minh", "viewport": {"width": 1440, "height": 900}}


@pytest.fixture
def phien(may, nv, new_context, giam_sat):
    """phien(người dùng) mở một trình duyệt riêng đã đăng nhập; phien(None) là khách chưa đăng nhập.

    Phiên được ghi thẳng vào localStorage như giao diện tự ghi, để từng ca không phải đi lại màn đăng nhập
    (màn đăng nhập có bộ ca riêng ở test_p0_dang_nhap.py).
    """
    def _mo(nd: NguoiDung | None = None, khach: dict | None = None, **tuy_chon) -> Page:
        co = tuy_chon.pop("viewport", None)
        ctx: BrowserContext = new_context(base_url=may.web, **tuy_chon)
        ctx.set_default_timeout(10_000)
        ctx.route(lambda url: not url.startswith((may.web, "data:", "blob:")), lambda r: r.abort())   # ảnh, phông ngoài
        ctx.add_init_script(_GHI_LAI_IN)
        kho = {}
        if nd:
            t = nv.token(nd)
            toi = may.goi("GET", "/auth/toi", token=t)
            nguoi = toi["nguoiThaoTac"]
            kho = {"sq-token": t, "sq-role": nd.vai,
                   "sq-phien": json.dumps({"hoTen": nguoi["hoTen"] if nguoi else "", "ca": "", "chucDanh": "",
                                           "phutTuKhoa": toi["taiKhoan"]["phutTuKhoa"]})}
            if nd.thiet_bi:
                kho["sq-thiet-bi-" + nd.vai] = nd.thiet_bi
        if khach:
            kho |= {"sq-token-khach": khach["token"], "sq-member": khach["taiKhoan"]["hoTen"] or "Thành viên"}
        if kho:
            # chỉ ghi lần đầu của tab: đăng xuất trong ca thử phải mất phiên thật
            ctx.add_init_script("if (location.origin === %s && !sessionStorage.getItem('e2e')) { sessionStorage.setItem('e2e', '1');"
                                " for (const [k, v] of Object.entries(%s)) localStorage.setItem(k, v); }"
                                % (json.dumps(may.web), json.dumps(kho)))
        page = ctx.new_page()
        if co:
            page.set_viewport_size(co)
        giam_sat.theo_doi(page)
        return page
    return _mo


@pytest.fixture
def ban_in():
    """Nội dung các lần in của một trang, đọc sau khi lệnh in đầu tiên đã chạy (in sau khi màn vẽ xong bản in)."""
    def _doc(page: Page) -> list[str]:
        page.wait_for_function("window.__banIn.length > 0")
        return page.evaluate("window.__banIn")
    return _doc


def pytest_collection_modifyitems(items):
    for it in items:
        m = re.search(r"test_(p[0-3])_", it.nodeid)
        if m:
            it.add_marker(getattr(pytest.mark, m[1]))


def pytest_report_header():
    return f"E2E Sông Quê, giờ giả lập {GIO_MAU}, chạy lúc {datetime.now():%d/%m/%Y %H:%M}"
