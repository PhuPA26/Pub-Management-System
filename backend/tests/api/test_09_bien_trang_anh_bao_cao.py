"""P2 – Phân trang, định dạng request, ảnh món, báo cáo.

Căn cứ: thiết kế backend 4 (quy ước chung), 8.2 (ảnh món), 11 (báo cáo); QT-BC-01…06.
"""
from __future__ import annotations

import io

import pytest

from tests.api.tien_ich import (BIA, CHU_QUAN, GA, MAY_KHO, QLC_B, TN_BAN, TN_TT, ban_da_tra, chup, khong_doi, loi, mot_gt, ok)

DS = [(CHU_QUAN, "/khach-hang"), (CHU_QUAN, "/nhan-vien/ho-so"), (TN_TT, "/hoa-don"), (MAY_KHO, "/kho/phieu-nhap"), (MAY_KHO, "/kho/phieu-xuat"),
      (CHU_QUAN, "/quan-tri/tai-khoan"), (CHU_QUAN, "/thuc-don/mon"), (TN_BAN, "/dat-ban")]


TIM = [(CHU_QUAN, "/khach-hang"), (CHU_QUAN, "/nhan-vien/ho-so"), (CHU_QUAN, "/thuc-don/mon"), (MAY_KHO, "/kho/nguyen-lieu"), (MAY_KHO, "/kho/nha-cung-cap"),
       (MAY_KHO, "/kho/ton-kho")]                         # các danh sách thiết kế có tuKhoa


# =============================================================================================== phân trang
@pytest.mark.parametrize("token,url", DS, ids=[u for _, u in DS])
def test_phan_trang(may_chung, token, url):
    """Các trang ghép lại đủ và không trùng; trang quá cuối thì rỗng; tongSo không đổi."""
    goc = ok(may_chung.get(token, url, params={"soDong": 200}))
    assert {"duLieu", "tongSo"} <= goc.keys()
    ids = [d["id"] for d in goc["duLieu"]]
    assert len(ids) == min(goc["tongSo"], 200) and len(set(ids)) == len(ids)
    gop, trang = [], 1
    while len(gop) < min(len(ids), 21):
        r = ok(may_chung.get(token, url, params={"trang": trang, "soDong": 7}))
        assert r["tongSo"] == goc["tongSo"] and len(r["duLieu"]) <= 7
        if not r["duLieu"]:
            break
        gop += [d["id"] for d in r["duLieu"]]
        trang += 1
    assert gop == ids[:len(gop)] and len(gop) >= min(len(ids), 21)
    assert ok(may_chung.get(token, url, params={"trang": 9999}))["duLieu"] == []


@pytest.mark.parametrize("token,url", [(CHU_QUAN, "/quan-tri/tai-khoan"), (TN_BAN, "/dat-ban"), (TN_TT, "/hoa-don")])
def test_trang_bat_dau_tu_1(may_chung, token, url):
    """Thiết kế 4.3: trang từ 1; số trang sai thì báo lỗi, không lặng lẽ trả trang đầu."""
    for trang in (0, -1):
        loi(may_chung.get(token, url, params={"trang": trang}), 422)


@pytest.mark.parametrize("ts", [{"trang": 0}, {"trang": -1}, {"soDong": 0}, {"soDong": -5}, {"soDong": 201}, {"soDong": 10 ** 9}, {"trang": "abc"}, {"trang": 10 ** 30}],
                         ids=["trang-0", "trang-am", "0-dong", "dong-am", "201", "1-ty", "chu", "tran-so"])
def test_phan_trang_ngoai_bien(may_chung, ts):
    """Thiết kế 4.4: mặc định 50, tối đa 200. Ngoài khoảng thì 422 hoặc kẹp lại, không được trả quá 200 dòng hay lỗi 500."""
    r = may_chung.get(TN_TT, "/hoa-don", params=ts)
    if r.status_code == 200:
        assert len(r.json()["duLieu"]) <= 200 and r.json()["trang"] >= 1 and 1 <= r.json()["soDong"] <= 200, r.json().get("soDong")
    else:
        loi(r, 422)


@pytest.mark.parametrize("tu_khoa", ["' OR 1=1 --", "%", "_", "\\", "<script>", "x" * 5000, "\x00", "😀"],
                         ids=["sql", "phan-tram", "gach-duoi", "gach-cheo", "script", "5000", "null-byte", "emoji"])
@pytest.mark.parametrize("token,url", TIM, ids=[u for _, u in TIM])
def test_tu_khoa_la(may_chung, token, url, tu_khoa):
    """Từ khóa lạ là chuỗi tìm kiếm thường: không lỗi 500, không khớp mọi dòng."""
    tat_ca = ok(may_chung.get(token, url))["tongSo"]
    r = may_chung.get(token, url, params={"tuKhoa": tu_khoa})
    if r.status_code == 422:
        return
    n = ok(r)["tongSo"]
    if len(tu_khoa) > 1 and tat_ca:
        assert n == 0, f"{n}/{tat_ca} dòng khớp"


# =============================================================================================== định dạng request
@pytest.mark.parametrize("than,kieu", [(b"{", "application/json"), (b"", "application/json"), (b"[]", "application/json"), (b"<a/>", "application/xml"),
                                       (b"\xff\xfe", "application/json"), (b"null", "application/json"), (b"[" * 100000, "application/json")],
                         ids=["cut", "rong", "mang", "xml", "khong-utf8", "null", "long-100k"])
def test_than_request_hong(may, than, kieu):
    truoc = chup(may, "ban", "don_goi_mon")
    r = may.client.post("/api/ban/B05/xep", content=than, headers={"Authorization": f"Bearer {TN_BAN}", "Content-Type": kieu})
    loi(r, (400, 415, 422))
    khong_doi(may, truoc)


def test_url_va_method_la(may_chung):
    loi(may_chung.get(CHU_QUAN, "/khong-co"), 404)
    loi(may_chung.client.put("/api/hoa-don", headers={"Authorization": f"Bearer {TN_TT}"}), (404, 405))
    for u in ("/hoa-don/abc", "/hoa-don/1.5", f"/hoa-don/{10 ** 30}"):
        loi(may_chung.get(TN_TT, u), (404, 422))


# =============================================================================================== ảnh món
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89" + b"\x00" * 64
JPG = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00" + b"\x00" * 64


def _anh(may, nd, ten="a.png", kieu="image/png", mon=4, token=CHU_QUAN):
    return may.client.post(f"/api/thuc-don/mon/{mon}/anh", headers={"Authorization": f"Bearer {token}"}, files={"tep": (ten, io.BytesIO(nd), kieu)})


def test_anh_hop_le(may):
    u = ok(_anh(may, PNG))["hinhAnh"]
    assert mot_gt(may, "SELECT hinh_anh FROM mon WHERE id = 4")
    r = may.client.get(u if u.startswith("/api") else f"/api/tep/anh/{u.rsplit('/', 1)[-1]}")
    assert r.status_code == 200 and r.content == PNG and r.headers["content-type"] == "image/png"


@pytest.mark.parametrize("nd,ten,kieu", [(b"", "a.png", "image/png"), (b"MZ" + b"0" * 99, "a.exe", "application/octet-stream"),
                                         (b"<script>alert(1)</script>", "a.png", "image/png"), (b"<svg onload='x'/>", "a.svg", "image/svg+xml"),
                                         (b"<html>", "a.html", "text/html"), (JPG[:3] + b"0" * (5 * 1024 * 1024 + 1), "a.jpg", "image/jpeg")],
                         ids=["rong", "exe", "html-doi-ten-png", "svg", "html", "hon-5MB"])
def test_anh_sai(may, nd, ten, kieu):
    truoc = chup(may, "mon")
    loi(_anh(may, nd, ten, kieu), (409, 413, 415, 422))
    khong_doi(may, truoc)


def test_anh_mon_khong_co_va_thieu_tep(may):
    loi(_anh(may, PNG, mon=999), 404)
    loi(may.client.post("/api/thuc-don/mon/4/anh", headers={"Authorization": f"Bearer {CHU_QUAN}"}), 422)


@pytest.mark.parametrize("ma", ["../../x", "A/B", "A\\B", "CON", "A:B"], ids=["leo-thu-muc", "gach-cheo", "gach-nguoc", "ten-windows", "hai-cham"])
def test_ma_mon_la_khong_lam_hong_ten_tep_anh(may, ma):
    """Tên tệp ảnh ghép từ mã món: mã có ký tự đường dẫn phải bị chặn từ đầu, hoặc ảnh vẫn nằm đúng thư mục và xem được."""
    r = may.post(CHU_QUAN, "/thuc-don/mon", {"ma": ma, "ten": "Thử", "nhomMonId": 1, "donViBan": "đĩa", "noiCheBien": "Bếp", "thoiGianChuanPhut": 5})
    if r.status_code != 201:
        return loi(r, (409, 422))
    a = _anh(may, PNG, mon=r.json()["id"])
    u = ok(a)["hinhAnh"]
    assert may.client.get(f"/api/tep/anh/{u.rsplit('/', 1)[-1]}").status_code == 200, u


@pytest.mark.parametrize("ten", ["..%2F..%2Fapp%2Fmain.py", "..%5C..%5C.env", "%2e%2e%2f.env", "C:%5CWindows%5Cwin.ini", "%00"])
def test_doc_tep_ngoai_thu_muc_anh(may_chung, ten):
    r = may_chung.client.get(f"/api/tep/anh/{ten}")
    assert r.status_code in (400, 404, 422), (r.status_code, r.text[:200])


# =============================================================================================== báo cáo
BC = ["/bao-cao/doanh-thu", "/bao-cao/mon-ban-chay", "/bao-cao/ton-kho", "/bao-cao/that-thoat", "/bao-cao/ra-mon"]


@pytest.mark.parametrize("url", BC)
def test_ky_bao_cao_sai(may_chung, url):
    if url == "/bao-cao/ra-mon":
        assert may_chung.get(CHU_QUAN, url).status_code in (200, 403)
    for ts in ({"ky": "nam"}, {"ngay": "2026-02-30"}, {"ngay": "14/11/2026"}, {"ky": "tuy-chon"}, {"ky": "tuy-chon", "tuNgay": "2026-11-15", "denNgay": "2026-11-14"}):
        loi(may_chung.get(CHU_QUAN, url, params=ts), (409, 422))


@pytest.mark.parametrize("url", BC)
def test_ky_cuc_dai(may_chung, url):
    """Kỳ từ năm 1 tới 9999: phải bị giới hạn hoặc trả lời trong 10 giây, không lỗi 500."""
    import time
    t = time.perf_counter()
    r = may_chung.get(CHU_QUAN, url, params={"ky": "tuy-chon", "tuNgay": "0001-01-01", "denNgay": "9999-12-31"})
    assert r.status_code in (200, 409, 422), r.text[:200]
    assert time.perf_counter() - t < 10


@pytest.mark.parametrize("ngay", ["0001-01-01", "9999-12-31"])
@pytest.mark.parametrize("ky", ["ngay", "tuan", "thang"])
def test_ngay_o_bien_lich(may_chung, ky, ngay):
    r = may_chung.get(CHU_QUAN, "/bao-cao/doanh-thu", params={"ky": ky, "ngay": ngay})
    assert r.status_code in (200, 409, 422), r.text[:200]


def test_ngay_khong_co_du_lieu(may_chung):
    r = ok(may_chung.get(CHU_QUAN, "/bao-cao/doanh-thu", params={"ngay": "2025-01-01"}))
    assert r["tongQuan"]["doanhThuThuan"] == 0 and r["tongQuan"]["soHoaDon"] == 0


def test_so_lieu_kich_ban_14_11(may_chung):
    """Bộ số của kịch bản mẫu: 48.650.000 = 19.200.000 + 26.950.000 + 2.500.000; cộng theo ca bằng tổng."""
    r = ok(may_chung.get(CHU_QUAN, "/bao-cao/doanh-thu", params={"ngay": "2026-11-14"}))
    assert r["tongQuan"]["doanhThuThuan"] == 48650000
    assert sum(p["soTien"] for p in r["theoPhuongThuc"]) == 48650000
    assert sum(c["doanhThuThuan"] for c in r["theoCa"]) == 48650000


def test_doanh_thu_theo_ca_khop_tong_sau_hoan_tien(may):
    """QT-BC-01: doanh thu thuần đã trừ hoàn tiền; cộng theo ca, theo phương thức đều phải bằng tổng."""
    may.dat_gio("2026-11-15 17:00:00")
    may.vao_ca("2026-11-15")
    ts = {"ngay": "2026-11-15"}
    goc = ok(may.get(CHU_QUAN, "/bao-cao/doanh-thu", params=ts))
    h = ban_da_tra(may, "B05", {BIA: 10, GA: 1})
    p = ok(may.post(TN_TT, f"/hoa-don/{h['id']}/hoan-tien", {"phuongThucTtId": 1, "lyDo": "x", "dong": [{"dongHoaDonId": h["dong"][0]["id"], "soLuong": 1}]}), 201)
    ok(may.post(QLC_B, f"/hoan-tien/{p['id']}/duyet"))
    r = ok(may.get(CHU_QUAN, "/bao-cao/doanh-thu", params=ts))
    assert r["tongQuan"]["doanhThuThuan"] == goc["tongQuan"]["doanhThuThuan"] + h["tongCong"] - p["soTienHoan"]
    assert sum(c["doanhThuThuan"] for c in r["theoCa"]) == r["tongQuan"]["doanhThuThuan"]
    # theo phương thức là tiền thực thu nên lệch doanh thu phần cọc thu ngày khác: so phần thay đổi, không so tổng
    thu = [sum(x["soTien"] for x in b["theoPhuongThuc"]) for b in (goc, r)]
    assert thu[1] - thu[0] == h["tongCong"] - p["soTienHoan"]


def test_doanh_thu_giua_dem_thuoc_ngay_truoc(may):
    """QT-BC-01: hóa đơn trả lúc 00:20 thuộc ngày kinh doanh 14/11."""
    from tests.api.tien_ich import goi_mon, lap_hd, mo_ban, tra
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 1})
    h = lap_hd(may, o)
    may.dat_gio("2026-11-15 00:20:00")
    ok(tra(may, h))
    assert mot_gt(may, "SELECT ngay_kd FROM hoa_don WHERE id = ?", (h["id"],)) == "2026-11-14"


@pytest.mark.parametrize("ngay,ma", [("2026-11-14", 409), ("2026-11-20", (404, 409, 422)), ("abc", 422)], ids=["da-chot", "tuong-lai", "sai"])
def test_chot_bao_cao_sai(may, ngay, ma):
    truoc = chup(may, "bao_cao_ngay")
    loi(may.post(QLC_B, f"/bao-cao/bao-cao-ngay/{ngay}/chot"), ma)
    khong_doi(may, truoc)


def test_xuat_excel_khong_chen_cong_thuc(may):
    """Tên khách, tên món bắt đầu bằng = không được thành công thức khi mở tệp Excel."""
    openpyxl = pytest.importorskip("openpyxl")
    ok(may.patch(CHU_QUAN, "/thuc-don/mon/8", {"ten": "=1+1"}))
    ban_da_tra(may)
    r = may.get(CHU_QUAN, "/bao-cao/mon-ban-chay", params={"ngay": "2026-11-14", "dinhDang": "xlsx"})
    assert r.status_code == 200
    o = [c for row in openpyxl.load_workbook(io.BytesIO(r.content)).active.iter_rows() for c in row if c.data_type == "f"]
    assert not o, [(c.coordinate, c.value) for c in o]
