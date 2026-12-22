"""Fixture của bộ test API: giống tests/conftest.py nhưng lỗi chưa bắt được trả về dạng HTTP 500 thay vì ném ra test.

Mỗi test một CSDL tạm chép từ bản mẫu, pytest tự dọn thư mục tạm. Không đụng tới backend/quan_nhau.db.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from tests.conftest import May, _moi_truong, nguoi_goi_thu


def _client(token_thu: bool) -> TestClient:
    from app.chung import xac_thuc
    from app.main import tao_app
    app = tao_app()
    if token_thu:
        app.dependency_overrides[xac_thuc.nguoi_goi] = nguoi_goi_thu
    return TestClient(app, raise_server_exceptions=False)


@pytest.fixture
def may(ban_mau, tmp_path, monkeypatch):
    """Token viết tắt (`nv002`, `may-kho@TB07#nv013`)."""
    duong_dan = _moi_truong(ban_mau, tmp_path, monkeypatch)
    with _client(True) as c:
        yield May(c, duong_dan)


@pytest.fixture
def may_that(ban_mau, tmp_path, monkeypatch):
    """Token thật lấy từ /auth."""
    duong_dan = _moi_truong(ban_mau, tmp_path, monkeypatch)
    with _client(False) as c:
        yield May(c, duong_dan)


def _dung_chung(ban_mau, tmp_path_factory, token_thu):
    with pytest.MonkeyPatch.context() as mp:
        duong_dan = _moi_truong(ban_mau, tmp_path_factory.mktemp("chung"), mp)
        with _client(token_thu) as c:
            yield May(c, duong_dan)


@pytest.fixture(scope="module")
def may_chung(ban_mau, tmp_path_factory):
    """Một máy chủ cho cả file, CHỈ dùng cho request đọc hoặc request phải bị chặn (không đổi dữ liệu)."""
    yield from _dung_chung(ban_mau, tmp_path_factory, True)


@pytest.fixture(scope="module")
def may_that_chung(ban_mau, tmp_path_factory):
    yield from _dung_chung(ban_mau, tmp_path_factory, False)
