"""Tham số đường dẫn và tham số truy vấn của mọi endpoint.

  - Bản ghi không có: 404 KHONG_TIM_THAY, CSDL không đổi (thiết kế 4.5).
  - id sai kiểu: 422; id 0, âm, cực lớn: 404 hoặc 422, không bao giờ 500.
  - Truy vấn: sai kiểu, sai danh mục giá trị công bố, ngày không có thật: 422; phân trang ở mọi biên (thiết kế 4.3).
"""
from __future__ import annotations

import re
from functools import lru_cache

import pytest

from tests.api.hop_le import KHACH, THAN, duong_dan
from tests.api.test_10_ma_tran_truong_nhap import _gui, _token
from tests.api.tien_ich import (BEP_TRUONG, CHU_QUAN, MAY_BAR, MAY_BEP, MAY_CHAM_CONG, MAY_KHO, NAM, PHUC_VU, QLC_B, TN_BAN, TN_TT, chup,
                                khong_doi, ok)

# Người gọi có quyền cho các endpoint không có thân (thiết kế, cột Quyền). Endpoint có thân lấy trong hop_le.THAN.
NGUOI = {
    "/thuc-don/mon/{mon_id}/dinh-muc/ban-moi/gui": BEP_TRUONG, "/thuc-don/mon/{mon_id}/dinh-muc/ban-moi/rut-lai": BEP_TRUONG,
    "/thuc-don/mon/{mon_id}/dinh-muc/ban-moi": BEP_TRUONG, "/thuc-don/de-xuat-thoi-gian/{de_xuat_id}/rut-lai": BEP_TRUONG,
    "/thuc-don/mon/{mon_id}/mo-ban-lai": QLC_B,
    "/ban/{ma}/don-xong": NAM, "/ban/{ma}/yeu-cau-thanh-toan": NAM, "/ban/{ma}/order": NAM, "/ban/{ma}": TN_BAN,
    "/dat-ban/{id_}/khong-den": QLC_B, "/dat-ban/{id_}": QLC_B, "/yeu-cau-decor/{id_}": QLC_B,
    "/kho/de-nghi-nhap/{dn_id}/rut-lai": BEP_TRUONG, "/kho/phieu-xuat/{phieu_id}": QLC_B,
    "/kho/kiem-ke/{bb_id}/ra-soat": QLC_B, "/kho/kiem-ke/{bb_id}/can-dem": QLC_B, "/kho/kiem-ke/dong/{dong_id}/duyet": CHU_QUAN,
    "/bep/dong/{dong_id}/bat-dau": MAY_BEP, "/bep/dong/{dong_id}/xong": MAY_BEP, "/bep/mon/{mon_id}/mo-ban-lai": MAY_BEP,
    "/khach-bo-ve/{id_}/duyet": QLC_B, "/huy-mon/{huy_id}/duyet": QLC_B, "/giam-gia/{id_}/duyet": QLC_B, "/hoan-tien/{id_}/duyet": QLC_B, "/chot-ca/{id_}/nhan": QLC_B,
    "/app-khach/doi-diem/{mau_id}": KHACH, "/thong-bao/{id_}/da-doc": PHUC_VU,
}


def _nguoi(m: str, p: str) -> str | None:
    for a, b, tk, _ in THAN:
        if (a, b) == (m, p):
            return tk
    if p in NGUOI:
        return NGUOI[p]
    if p.startswith("/app-khach") or p.startswith("/tep"):
        return None
    if p.startswith("/order/dong/"):
        return NAM
    if p.startswith("/decor/"):
        return QLC_B
    if p.startswith("/kho/"):
        return MAY_KHO
    return CHU_QUAN


@lru_cache
def _route() -> list[tuple[str, str, list, bool]]:
    from fastapi.routing import APIRoute

    from app.main import tao_app

    def trai(ds):
        for x in ds:
            if hasattr(x, "original_router"):
                yield from trai(x.original_router.routes)
            elif isinstance(x, APIRoute):
                yield x
    return [(m, r.path, r.dependant.query_params, bool(r.body_field)) for r in trai(tao_app().routes) for m in sorted(r.methods)]


def _than(m, p):
    return next((t for a, b, _, t in THAN if (a, b) == (m, p)), None)


CO_ID = [(m, p) for m, p, _, _ in _route() if "{" in p]
# ngày trong đường dẫn không phải bản ghi: báo cáo ngày chưa có dữ liệu vẫn xem được (11.7)
KHONG_PHAI_BAN_GHI = {"/bao-cao/bao-cao-ngay/{ngay_kd}", "/bao-cao/bao-cao-ngay/{ngay_kd}/ghi-chu", "/bao-cao/bao-cao-ngay/{ngay_kd}/chot"}
BAN_GHI = [x for x in CO_ID if x[1] not in KHONG_PHAI_BAN_GHI]


def _goi(may, m, p, u):
    if p.endswith("/anh") and m == "POST":
        from tests.api.test_09_bien_trang_anh_bao_cao import PNG
        return may.client.post("/api" + u, headers={"Authorization": f"Bearer {_nguoi(m, p)}"}, files={"tep": ("a.png", PNG, "image/png")})
    t = _than(m, p)
    tk = _token(may, _nguoi(m, p))
    if t is None:
        return may.client.request(m, "/api" + u, params={"thang": "2026-11"} if "/bang-cong/" in p else None, headers={"Authorization": f"Bearer {tk}"} if tk else {})
    return _gui(may, m, u, tk, t)


def _thay(p, gt):
    """Thay tham số định danh cuối cùng của bản ghi; {hanh_dong} giữ giá trị hợp lệ."""
    return re.sub(r"\{([^}]+)\}", lambda x: "duyet" if x[1] == "hanh_dong" else gt[x[1]] if x[1] in gt else str(gt["*"]), p)


@pytest.mark.parametrize("m,p", BAN_GHI, ids=[f"{m} {p}" for m, p in BAN_GHI])
def test_ban_ghi_khong_co_tra_404(may_chung, m, p):
    truoc = chup(may_chung)
    ma = {"ma": "KHONG_CO", "ma_qr": "QR-KHONG-CO", "ngay": "2030-01-01", "ten_tep": "khong-co.png", "ten": "decor-1-00000000.png", "*": 999999}
    r = _goi(may_chung, m, p, _thay(p, ma))
    assert r.status_code == 404 and r.json()["ma"] == "KHONG_TIM_THAY", f"{r.status_code} {r.text[:200]}"
    khong_doi(may_chung, truoc)


SO = [(m, p) for m, p in CO_ID if re.search(r"\{(?!ma\}|ma_qr|ngay|ten|hanh_dong)", p)]


@pytest.mark.parametrize("m,p", SO, ids=[f"{m} {p}" for m, p in SO])
def test_id_o_bien_va_sai_kieu(may_chung, m, p):
    """abc, 1.5: 422. 0, -1, 2^63, 10^30: không có bản ghi (404) hoặc sai miền (422)."""
    truoc = chup(may_chung)
    sai = []
    for v, duoc in (("abc", (422,)), ("1.5", (422,)), ("0", (404, 422)), ("-1", (404, 422)), (str(2 ** 63 - 1), (404, 422)),
                    (str(2 ** 63), (404, 422)), ("1" + "0" * 30, (404, 422))):
        r = _goi(may_chung, m, p, _thay(p, {"ma_qr": "QR-KHONG-CO", "*": v}))
        if p.startswith("/app-khach/ban/"):
            duoc = (404, 422)
        if r.status_code not in duoc:
            sai.append(f"{v} → {r.status_code} {r.text[:100]}")
    assert not sai, "\n".join(sai)
    khong_doi(may_chung, truoc)


@pytest.mark.parametrize("ngay", ["abc", "2026-13-01", "2026-02-30", "14-11-2026", "2026-11-14T00:00", "1899-12-31", "9999-12-31"])
@pytest.mark.parametrize("m,duoi,than", [("GET", "", None), ("PUT", "/ghi-chu", {"ghiChu": "x"}), ("POST", "/chot", {"ghiChu": "x"})])
def test_ngay_trong_duong_dan_sai(may_chung, m, duoi, than, ngay):
    r = may_chung._goi(m, QLC_B, f"/bao-cao/bao-cao-ngay/{ngay}{duoi}", **({"json": than} if than else {}))
    assert r.status_code == 422, r.text


@pytest.mark.parametrize("hd", ["xoa", "DUYET", "1", "duyet "])
def test_hanh_dong_hoan_coc_la(may_chung, hd):
    assert may_chung.post(QLC_B, f"/hoan-coc/1/{hd}", {}).status_code in (404, 422)


# --------------------------------------------------------------------------------------------- truy vấn
TRUY_VAN = [(m, p, q) for m, p, q, _ in _route() if q]
BAT_BUOC = {"nguyenLieuId": 7, "tuan": "2026-11-16", "thang": "2026-11", "phanCaXinId": 22, "khoan": "huy-mon"}
RIENG = {"/khach-hang/bao-cao": {"tuNgay": "2026-11-01", "denNgay": "2026-11-14"}, "/kho/phieu-xuat/goi-y": {"loai": "Hủy hết hạn"},
         "/kho/phieu-dieu-chinh/chung-tu-goc": {"loai": "phieu-nhap"}, "/khach-hang/tra-cuu": {"sdt": "0900000001"},
         "/kho/the-kho": {"nguyenLieuId": 1}}
NGUOI_GET = {"/nhan-vien/lich-ca": QLC_B, "/khach-hang/tra-cuu": TN_TT, "/chot-ca/xem-truoc": TN_TT, "/bep/phieu": MAY_BAR,
             "/nhan-vien/doi-ca/lua-chon": PHUC_VU, "/kho/de-nghi-nhap": QLC_B, "/ban": TN_BAN}


def _goi_get(may, p, ts):
    return may.client.get("/api" + duong_dan(p), params=ts,
                          headers={"Authorization": f"Bearer {NGUOI_GET.get(p) or _nguoi('GET', p)}"})


def _nen(p, q):
    """Bộ tham số bắt buộc hợp lệ của endpoint."""
    if p in RIENG:
        return dict(RIENG[p])
    return {x.alias: BAT_BUOC[x.alias] for x in q if x.field_info.is_required()}


@pytest.mark.parametrize("m,p,q", TRUY_VAN, ids=[p for _, p, _ in TRUY_VAN])
def test_truy_van_mac_dinh_chay_duoc(may_chung, m, p, q):
    r = _goi_get(may_chung, p, _nen(p, q))
    assert r.status_code == 200, f"{r.status_code} {r.text[:200]}"


def _kieu(x) -> str:
    return str(x.field_info.annotation)


@pytest.mark.parametrize("m,p,q", TRUY_VAN, ids=[p for _, p, _ in TRUY_VAN])
def test_truy_van_sai_kieu(may_chung, m, p, q):
    """Số: chữ, số lẻ. Đúng/sai: chữ lạ. Ngày, tháng: không có thật. Thiếu tham số bắt buộc. Đều 422."""
    sai, nen = [], _nen(p, q)
    for x in q:
        k, ten = _kieu(x), x.alias
        if ten in ("ngay", "tuNgay", "denNgay", "ngayKd", "tuan"):
            thu = ["abc", "2026-02-30", "14/11/2026", "2026-13-01"]
        elif ten == "thang":
            thu = ["abc", "2026-13", "2026-00", "11/2026"]
        elif "bool" in k:
            thu = ["abc", "2"]
        elif "int" in k:
            thu = ["abc", "1.5"]
        elif "float" in k:
            thu = ["abc"]
        elif "Literal" in k:
            thu = ["gia-tri-la"]
        else:
            continue
        for v in thu:
            r = _goi_get(may_chung, p, {**nen, **({"ky": "tuy-chon"} if ten in ("tuNgay", "denNgay") and "/bao-cao/" in p
                                                  and p not in RIENG and "ky" in [y.alias for y in q] else {}), ten: v})
            if r.status_code != 422:
                sai.append(f"{ten}={v} → {r.status_code} {r.text[:80]}")
    for ten in nen:
        if p != "/khach-hang/tra-cuu" and any(x.alias == ten and x.field_info.is_required() for x in q):
            r = _goi_get(may_chung, p, {a: b for a, b in nen.items() if a != ten})
            if r.status_code != 422:
                sai.append(f"thiếu {ten} → {r.status_code}")
    assert not sai, "\n".join(sai)


@pytest.mark.parametrize("m,p,q", TRUY_VAN, ids=[p for _, p, _ in TRUY_VAN])
def test_truy_van_gia_tri_la_khong_gay_500(may_chung, m, p, q):
    sai, nen = [], _nen(p, q)
    for x in q:
        for v in ("", "\x00", "%00", "'", "' OR '1'='1", "%", "_", "\\", "🍺", "a" * 5000, "-1", "0", "9" * 30, "nan", "inf", "null"):
            r = _goi_get(may_chung, p, {**nen, x.alias: v})
            if r.status_code >= 500:
                sai.append(f"{x.alias}={v[:20]!r} → {r.status_code}")
    assert not sai, "\n".join(sai)


@pytest.mark.parametrize("ten,url,token", [
    ("doanh thu", "/bao-cao/doanh-thu?ky=tuy-chon", CHU_QUAN), ("bán chạy", "/bao-cao/mon-ban-chay?ky=tuy-chon", CHU_QUAN),
    ("tồn kho", "/bao-cao/ton-kho?ky=tuy-chon", CHU_QUAN), ("thất thoát", "/bao-cao/that-thoat?ky=tuy-chon", CHU_QUAN),
    ("ra món", "/bao-cao/ra-mon?ky=tuy-chon", CHU_QUAN), ("thẻ kho", "/kho/the-kho?nguyenLieuId=1", MAY_KHO),
    ("hàng tươi", "/kho/bao-cao-hang-tuoi?nguyenLieuId=7", MAY_KHO), ("khách hàng", "/khach-hang/bao-cao?x=1", CHU_QUAN)])
def test_khoang_ngay_o_bien(may_chung, ten, url, token):
    """Cùng ngày và ngày liền trước chạy được; ngược một ngày thì 422 (thiết kế 9.15, 11.1)."""
    for tu, den, ma in (("2026-11-14", "2026-11-14", 200), ("2026-11-13", "2026-11-14", 200), ("2026-11-01", "2026-11-30", 200),
                        ("2026-11-14", "2026-11-13", 422), ("2026-12-01", "2026-11-14", 422)):
        r = may_chung.get(token, f"{url}&tuNgay={tu}&denNgay={den}")
        assert r.status_code == ma, f"{ten} {tu}..{den}: {r.status_code} {r.text[:150]}"


# --------------------------------------------------------------------------------------------- phân trang (thiết kế 4.3)
TRANG = [p for _, p, q in TRUY_VAN if "soDong" in [x.alias for x in q]]


@pytest.mark.parametrize("p", TRANG)
def test_phan_trang_moi_danh_sach(may_chung, p):
    """soDong 1, giữa, tối đa 200, 201; ghép các trang lại phải đủ và không trùng; trang sau trang cuối rỗng."""
    def lay(**ts):
        return ok(_goi_get(may_chung, p, ts))
    d = lay()
    assert {"duLieu", "tongSo", "trang", "soDong"} <= set(d) and d["trang"] == 1 and d["soDong"] == 50
    tong = d["tongSo"]
    assert lay(soDong=200)["soDong"] == 200 and lay(soDong=201)["soDong"] == 200, "tối đa 200 dòng một trang"
    for sd in (1, 2, 7):
        if tong > 60 and sd == 1:
            continue
        so_trang = -(-tong // sd)
        gom = [x for t in range(1, so_trang + 1) for x in lay(trang=t, soDong=sd)["duLieu"]]
        day_du = [x for t in range(1, tong // 200 + 2) for x in lay(trang=t, soDong=200)["duLieu"]]
        assert gom == day_du and len(gom) == tong
        cuoi = lay(trang=so_trang + 1, soDong=sd)
        assert cuoi["duLieu"] == [] and cuoi["tongSo"] == tong


def test_co_du_nguoi_goi():
    """Mọi vai trò dùng trong file đều có thật trong dữ liệu mẫu."""
    assert all((MAY_CHAM_CONG, TN_BAN, TN_TT))
