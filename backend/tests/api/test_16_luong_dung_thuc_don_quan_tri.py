"""Luồng đúng và biên của F1.3 (thực đơn), F1.0 (quản trị, đăng nhập): kiểm cả phản hồi lẫn dữ liệu trong CSDL.

Căn cứ: thiết kế mục 8, 16; QT-TD-01…05; QT-NV-01, 07; NFR-02.
"""
from __future__ import annotations

import pytest

from tests.api.tien_ich import (BEP_TRUONG, BIA, CHU_QUAN, GA, LAU, MAY_BEP, MAY_KHO, NAM, PHUC_VU, QLC_B, TN_BAN, chup, dang_nhap, goi_mon, hd, khong_doi,
                                loi, mat_khau_mau, mo_ban, mot_gt, ok, pin_mau)


def _dong(may, bang, id_):
    return may.sql(f"SELECT * FROM {bang} WHERE id = ?", (id_,))[0]


# =============================================================================================== nhóm món
def test_nhom_mon_sua_va_doi_thu_tu(may):
    ok(may.patch(CHU_QUAN, "/thuc-don/nhom-mon/7", {"ten": "Đồ khác", "hienTrenApp": False}))
    r = _dong(may, "nhom_mon", 7)
    assert (r["ten"], r["hien_tren_app"], r["thu_tu"], r["ma"]) == ("Đồ khác", 0, 7, "KHAC")
    moi = [{"id": i, "thuTu": 10 - i} for i in range(1, 10)]
    ok(may.put(QLC_B, "/thuc-don/nhom-mon/thu-tu", {"thuTu": moi}))
    assert [n["id"] for n in ok(may.get(PHUC_VU, "/thuc-don/nhom-mon"))["duLieu"]] == list(range(9, 0, -1))
    truoc = chup(may, "nhom_mon")
    loi(may.patch(CHU_QUAN, "/thuc-don/nhom-mon/2", {"dangDung": False}), 409)        # còn món đang bán
    khong_doi(may, truoc)


def test_nhom_mon_trong_thi_ngung_dung_duoc(may):
    n = ok(may.post(CHU_QUAN, "/thuc-don/nhom-mon", {"ma": "MOI", "ten": "Nhóm mới", "loai": "Khác"}), 201)
    assert n["thuTu"] == 10 and n["soMonDangBan"] == 0                                # thứ tự trống: lớn nhất + 1
    loi(may.post(CHU_QUAN, "/thuc-don/nhom-mon", {"ma": "MOI", "ten": "x", "loai": "Khác"}), 409, "TRUNG_LAP")
    ok(may.patch(CHU_QUAN, f"/thuc-don/nhom-mon/{n['id']}", {"dangDung": False}))
    assert n["id"] not in [x["id"] for x in ok(may.get(PHUC_VU, "/thuc-don/nhom-mon", params={"dangDung": "true"}))["duLieu"]]


# =============================================================================================== món
def test_chi_tiet_mon(may):
    m = ok(may.get(PHUC_VU, f"/thuc-don/mon/{GA}"))
    assert (m["giaHienHanh"], m["thoiGianChuanPhut"], m["deXuatDangCho"]) == (180000, 20, {"id": 1, "phutDeXuat": 22})
    assert m["deXuat"][0]["trangThai"] == "Chờ duyệt" and m["lichSuGia"][0]["gia"] == 180000


def test_ngung_kinh_doanh_va_kinh_doanh_lai(may):
    u = f"/thuc-don/mon/{BIA}"
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 1})
    truoc = chup(may, "mon", "nhat_ky_trang_thai_mon")
    loi(may.post(CHU_QUAN, f"{u}/ngung-kinh-doanh", {"lyDo": "Đổi nhà cung cấp"}), 409)       # còn dòng đang chế biến
    khong_doi(may, truoc)
    loi(may.post(CHU_QUAN, f"/thuc-don/mon/{GA}/kinh-doanh-lai"), 409)                # đang bán
    loi(may.post(CHU_QUAN, f"/thuc-don/mon/{GA}/ngung-kinh-doanh", {"lyDo": ""}), 422)
    ok(may.post(CHU_QUAN, f"/thuc-don/mon/{GA}/ngung-kinh-doanh", {"lyDo": "Hết mùa"}))
    assert _dong(may, "mon", GA)["trang_thai"] == "Ngừng kinh doanh"
    nk = may.sql("SELECT * FROM nhat_ky_trang_thai_mon WHERE mon_id = ? ORDER BY id DESC LIMIT 1", (GA,))[0]
    assert (nk["trang_thai_moi"], nk["ly_do"], nk["nhan_vien_id"]) == ("Ngừng kinh doanh", "Hết mùa", 1)
    r = may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": GA, "soLuong": 1}]})
    assert r.status_code == 409 or r.json()["biChan"], r.text
    loi(may.post(CHU_QUAN, f"/thuc-don/mon/{GA}/ngung-kinh-doanh", {"lyDo": "x"}), 409)
    ok(may.post(CHU_QUAN, f"/thuc-don/mon/{GA}/kinh-doanh-lai"))
    assert _dong(may, "mon", GA)["trang_thai"] == "Đang bán"
    goi_mon(may, o, {GA: 1})


def test_kinh_doanh_lai_mon_het_ton_thi_tam_ngung(may):
    """8.2: món 5 hết mực, kinh doanh lại vẫn phải tạm ngưng ngay vì hết tồn."""
    ok(may.post(CHU_QUAN, "/thuc-don/mon/5/ngung-kinh-doanh", {"lyDo": "x"}))
    ok(may.post(CHU_QUAN, "/thuc-don/mon/5/kinh-doanh-lai"))
    m = _dong(may, "mon", 5)
    assert (m["trang_thai"], m["ly_do_tam_ngung"]) == ("Tạm ngưng", "Hết tồn")


@pytest.mark.parametrize("phut", [1, 2, 19, 21, 60])
def test_de_xuat_thoi_gian_trong_bien(may, phut):
    ok(may.post(BEP_TRUONG, "/thuc-don/de-xuat-thoi-gian/1/rut-lai"))
    d = may.post(BEP_TRUONG, f"/thuc-don/mon/{GA}/de-xuat-thoi-gian", {"phutDeXuat": phut, "lyDo": "Đo lại"})
    assert d.status_code in (200, 201), d.text
    i = mot_gt(may, "SELECT max(id) FROM de_xuat_thoi_gian_chuan")
    ok(may.post(CHU_QUAN, f"/thuc-don/de-xuat-thoi-gian/{i}/duyet"))
    assert _dong(may, "mon", GA)["thoi_gian_chuan_phut"] == phut


def test_tu_choi_de_xuat_thoi_gian(may):
    loi(may.post(QLC_B, "/thuc-don/de-xuat-thoi-gian/1/tu-choi", {"lyDo": "x"}), 403)
    ok(may.post(CHU_QUAN, "/thuc-don/de-xuat-thoi-gian/1/tu-choi", {"lyDo": "Thêm người bếp"}))
    r = _dong(may, "de_xuat_thoi_gian_chuan", 1)
    assert (r["trang_thai"], r["ly_do_tu_choi"], r["nguoi_duyet_id"]) == ("Từ chối", "Thêm người bếp", 1)
    assert _dong(may, "mon", GA)["thoi_gian_chuan_phut"] == 20
    loi(may.post(CHU_QUAN, "/thuc-don/de-xuat-thoi-gian/1/tu-choi", {"lyDo": "x"}), 409)
    loi(may.post(CHU_QUAN, "/thuc-don/de-xuat-thoi-gian/1/duyet"), 409)


# =============================================================================================== giá
def test_phieu_gia_lap_sua_xem_xoa(may):
    p = ok(may.post(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia", {"hieuLucTu": "2026-11-17 06:00:00", "dong": [{"monId": GA, "gia": 190000}]}), 201)
    u = f"/thuc-don/phieu-ban-hanh-gia/{p['id']}"
    assert p["trangThai"] == "Nháp" and p["dong"][0]["giaHienHanh"] == 180000 and p["dong"][0]["chenhLechPhanTram"] == 5.6
    ok(may.put(CHU_QUAN, u, {"hieuLucTu": "2026-11-18 06:00:00", "ghiChu": "Tết", "dong": [{"monId": BIA, "gia": 20000}]}))
    r = ok(may.get(QLC_B, u))
    assert (r["hieuLucTu"], r["ghiChu"], [(d["monId"], d["giaMoi"]) for d in r["dong"]]) == ("2026-11-18 06:00:00", "Tết", [(BIA, 20000)])
    ds = ok(may.get(QLC_B, "/thuc-don/phieu-ban-hanh-gia"))["duLieu"]
    assert [x["id"] for x in ds] == [p["id"], 1] and ds[0]["soMon"] == 1
    assert [x["id"] for x in ok(may.get(QLC_B, "/thuc-don/phieu-ban-hanh-gia", params={"trangThai": "Đã ban hành"}))["duLieu"]] == [1]
    ok(may.delete(CHU_QUAN, u), 204)
    loi(may.get(QLC_B, u), 404)
    loi(may.delete(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia/1"), 409)                  # đã ban hành


@pytest.mark.parametrize("gia,ma", [(-1000, 422), (0, 422), (999, 422), (1000, 201), (1001, 422), (2000, 201), (150000, 201), (150500, 422)])
def test_gia_ban_boi_so_1000(may, gia, ma):
    r = may.post(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia", {"hieuLucTu": "2026-11-17 06:00:00", "dong": [{"monId": GA, "gia": gia}]})
    assert r.status_code == ma or (ma == 422 and r.status_code == 409), r.text
    assert mot_gt(may, "SELECT count(*) FROM phieu_ban_hanh_gia") == (2 if ma == 201 else 1)


@pytest.mark.parametrize("gio,gia", [("2026-11-17 05:59:30", 180000), ("2026-11-17 06:00:00", 190000), ("2026-11-17 06:00:01", 190000)])
def test_gia_moi_tu_dung_moc_hieu_luc(may, gio, gia):
    # Đồng hồ giả lập vẫn chạy theo giờ thật, nên mốc trước giờ hiệu lực phải chừa 30 giây cho máy chạy chậm
    p = ok(may.post(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia", {"hieuLucTu": "2026-11-17 06:00:00", "dong": [{"monId": GA, "gia": 190000}]}), 201)["id"]
    ok(may.post(CHU_QUAN, f"/thuc-don/phieu-ban-hanh-gia/{p}/ban-hanh", {"lyDo": "Giá nhập tăng"}))
    may.dat_gio(gio)
    assert ok(may.get(CHU_QUAN, f"/thuc-don/mon/{GA}"))["giaHienHanh"] == gia


# =============================================================================================== định mức
U = f"/thuc-don/mon/{LAU}/dinh-muc"
DM = {"dong": [{"nguyenLieuId": 3, "luongDung": 0.12}]}


def test_dinh_muc_lap_gui_rut_tu_choi_xoa(may):
    ds = ok(may.get(BEP_TRUONG, "/thuc-don/dinh-muc"))
    assert ds["tongSo"] == 7 == mot_gt(may, "SELECT count(*) FROM mon WHERE co_dinh_muc = 1 AND trang_thai <> 'Ngừng kinh doanh'")
    truoc = ok(may.get(BEP_TRUONG, U))["banHieuLuc"]
    loi(may.delete(BEP_TRUONG, f"{U}/ban-moi"), (404, 409))                            # chưa có bản mới
    ok(may.put(BEP_TRUONG, f"{U}/ban-moi", DM))
    r = ok(may.get(BEP_TRUONG, U))
    assert (r["banMoi"]["trangThai"], r["banMoi"]["soBan"], r["banMoi"]["hieuLucTu"]) == ("Nháp", truoc["soBan"] + 1, "2026-11-15 06:00:00")
    loi(may.post(BEP_TRUONG, f"{U}/ban-moi/rut-lai"), 409)
    ok(may.post(BEP_TRUONG, f"{U}/ban-moi/gui"))
    assert ok(may.get(CHU_QUAN, "/thuc-don/dinh-muc", params={"loc": "cho-duyet"}))["tongSo"] == 1
    loi(may.delete(BEP_TRUONG, f"{U}/ban-moi"), 409)                                  # đang chờ duyệt
    ok(may.post(BEP_TRUONG, f"{U}/ban-moi/rut-lai"))
    assert ok(may.get(BEP_TRUONG, U))["banMoi"]["trangThai"] == "Nháp"
    ok(may.post(BEP_TRUONG, f"{U}/ban-moi/gui"))
    loi(may.post(CHU_QUAN, f"{U}/ban-moi/tu-choi", {"lyDo": " "}), 422)
    ok(may.post(CHU_QUAN, f"{U}/ban-moi/tu-choi", {"lyDo": "Tốn tôm"}))
    r = ok(may.get(BEP_TRUONG, U))
    assert r["banHieuLuc"] == truoc and r["biTuChoi"][0]["lyDoTuChoi"] == "Tốn tôm" and r["banMoi"] is None
    ok(may.put(BEP_TRUONG, f"{U}/ban-moi", {"hieuLucTu": "2026-11-20 06:00:00", **DM}))
    ok(may.delete(BEP_TRUONG, f"{U}/ban-moi"), 204)
    assert ok(may.get(BEP_TRUONG, U))["banMoi"] is None


@pytest.mark.parametrize("luong,ma", [(0.0004, 422), (0.001, 200), (0.12, 200), (1, 200), (0.1234, 422)])
def test_dinh_muc_luong_dung_o_bien(may, luong, ma):
    """8.4: luongDung > 0, tối đa 3 số lẻ."""
    r = may.put(BEP_TRUONG, f"{U}/ban-moi", {"dong": [{"nguyenLieuId": 3, "luongDung": luong}]})
    assert r.status_code == ma or (ma == 422 and r.status_code == 409), r.text


def test_chu_quan_lap_duyet_ngay(may):
    ok(may.put(CHU_QUAN, f"{U}/ban-moi", {**DM, "hieuLucTu": "2026-11-14 20:00:00", "duyetNgay": True}))
    may.dat_gio("2026-11-14 20:01:00")
    r = ok(may.get(CHU_QUAN, U))
    assert r["banHieuLuc"]["trangThai"] == "Đã duyệt" and [d["luongDung"] for d in r["banHieuLuc"]["dong"]] == [0.12]
    loi(may.put(BEP_TRUONG, f"{U}/ban-moi", {**DM, "duyetNgay": True}), (403, 409))    # bếp trưởng không tự duyệt


# =============================================================================================== đăng nhập, máy
def _may(may, ten="may-kho", ma="DEV-KHO-01"):
    ma = mot_gt(may, "SELECT b.ma_dinh_danh FROM thiet_bi b JOIN tai_khoan t ON t.id = b.tai_khoan_id WHERE t.ten_dang_nhap = ?", (ten,)) or ma
    return ok(may.client.post("/api/auth/may", json={"may": ten, "maDinhDanh": ma, "matKhau": mat_khau_mau()}))


def test_nhan_may_giao_may_dang_xuat(may_that):
    d = _may(may_that)
    h = hd(d["token"])
    ds = ok(may_that.client.get("/api/auth/may/co-the-truc", headers=h))
    assert {"nv013"} <= {x["tenDangNhap"] for x in ds} and all(x["canCu"] in ("Lịch ca", "Danh sách đóng quán") for x in ds)
    ok(may_that.client.post("/api/auth/may/nhan-may", headers=h, json={"tenDangNhap": "nv013", "maPin": pin_mau()}))
    ds = ok(may_that.client.get("/api/auth/may/co-the-truc", headers=h))
    assert [x["tenDangNhap"] for x in ds if x["dangTruc"]] == ["nv013"]
    may_that.dat_gio("2026-11-14 20:05:00")
    ok(may_that.client.post("/api/auth/may/giao-may", headers=h))
    assert mot_gt(may_that, "SELECT count(*) FROM luot_truc_may WHERE thiet_bi_id = 7 AND gio_giao IS NULL") == 0
    assert ok(may_that.client.post("/api/auth/dang-xuat", headers=h))["ok"] is True
    ca_nhan = ok(dang_nhap(may_that, "nv007"))["token"]
    loi(may_that.client.get("/api/auth/may/co-the-truc", headers=hd(ca_nhan)), (403, 409))       # tài khoản cá nhân không phải máy


# =============================================================================================== tài khoản
def test_dat_lai_mat_khau_va_pin(may_that):
    cq = hd(ok(dang_nhap(may_that, "nv001"))["token"])
    cu = hd(ok(dang_nhap(may_that, "nv007"))["token"])
    loi(may_that.client.post("/api/quan-tri/tai-khoan/7/dat-lai", headers=cq, json={}), 422)
    ok(may_that.client.post("/api/quan-tri/tai-khoan/7/dat-lai", headers=cq, json={"matKhauMoi": "doimoi2026", "maPinMoi": "2468"}))
    loi(may_that.client.get("/api/auth/toi", headers=cu), 401)                        # token cũ hết hiệu lực
    loi(dang_nhap(may_that, "nv007"), 401)
    t = ok(dang_nhap(may_that, "nv007", "doimoi2026"))["token"]
    ok(may_that.client.post("/api/auth/mo-khoa", headers=hd(t), json={"maPin": "2468"}))
    loi(may_that.client.post("/api/auth/mo-khoa", headers=hd(t), json={"maPin": pin_mau()}), 401)
    nk = may_that.sql("SELECT du_lieu_cu, du_lieu_moi FROM nhat_ky_thao_tac ORDER BY id DESC LIMIT 1")[0]
    assert "doimoi2026" not in str(nk) and "2468" not in str(nk)


@pytest.mark.parametrize("phut", [1, 15, 60])
def test_sua_tai_khoan_may(may, phut):
    ok(may.patch(CHU_QUAN, "/quan-tri/tai-khoan-may/101", {"phutTuKhoa": phut, "cachDoiNguoiTruc": "Mật khẩu cá nhân", "viTriNhanMay": [3]}))
    r = _dong(may, "tai_khoan", 101)
    assert (r["phut_tu_khoa"], r["cach_doi_nguoi_truc"]) == (phut, "Mật khẩu cá nhân")
    assert [x["vi_tri_id"] for x in may.sql("SELECT vi_tri_id FROM vi_tri_nhan_may WHERE tai_khoan_id = 101")] == [3]


@pytest.mark.parametrize("id_,than", [(103, {"phutTuKhoa": 5}), (101, {"phutTuKhoa": None}), (1, {"phutTuKhoa": 5}), (101, {"viTriNhanMay": [99]})],
                         ids=["bep-khong-tu-khoa", "thu-ngan-phai-tu-khoa", "khong-phai-may", "vi-tri-khong-co"])
def test_sua_tai_khoan_may_sai(may, id_, than):
    truoc = chup(may, "tai_khoan", "vi_tri_nhan_may")
    loi(may.patch(CHU_QUAN, f"/quan-tri/tai-khoan-may/{id_}", than), (404, 409, 422))
    khong_doi(may, truoc)


def test_thiet_bi_them_va_ngung(may):
    than = {"ma": "TB10", "ten": "Máy phục vụ 4", "maDinhDanh": "DEV-PV-04", "taiKhoanId": 102}
    r = ok(may.post(CHU_QUAN, "/quan-tri/thiet-bi", than), 201)
    i = mot_gt(may, "SELECT id FROM thiet_bi WHERE ma = 'TB10'")
    assert (_dong(may, "thiet_bi", i)["tai_khoan_id"], _dong(may, "thiet_bi", i)["dang_dung"]) == (102, 1) and r
    loi(may.post(CHU_QUAN, "/quan-tri/thiet-bi", {**than, "ma": "TB11"}), 409, "TRUNG_LAP")      # trùng mã định danh
    loi(may.post(CHU_QUAN, "/quan-tri/thiet-bi", {**than, "ma": "TB11", "maDinhDanh": "y", "taiKhoanId": 1}), (409, 422))      # tài khoản cá nhân
    ok(may.patch(CHU_QUAN, f"/quan-tri/thiet-bi/{i}", {"dangDung": False}))
    loi(may.client.post("/api/auth/may", json={"may": "may-phuc-vu", "maDinhDanh": "DEV-PV-04", "matKhau": mat_khau_mau()}), 401)


# =============================================================================================== khu vực, bàn, ca, phương thức, tham số
@pytest.mark.parametrize("tien_to", ["X", "XY", "XYZ"])
def test_khu_vuc_moi_va_ban_tu_sinh_ma(may, tien_to):
    k = ok(may.post(CHU_QUAN, "/quan-tri/khu-vuc", {"ma": "T3", "ten": "Tầng 3", "loaiXep": "Thường", "tienToMaBan": tien_to}), 201)
    k = k["id"] if isinstance(k, dict) and "id" in k else mot_gt(may, "SELECT id FROM khu_vuc WHERE ma = 'T3'")
    ok(may.post(CHU_QUAN, "/quan-tri/ban", {"khuVucId": k, "soCho": 1}), 201)
    ok(may.post(CHU_QUAN, "/quan-tri/ban", {"khuVucId": k, "soCho": 20}), 201)
    ds = ok(may.get(CHU_QUAN, "/quan-tri/ban", params={"khuVucId": k}))
    assert [(b["ma"], b["soCho"], b["trangThai"]) for b in ds] == [(f"{tien_to}01", 1, "Trống"), (f"{tien_to}02", 20, "Trống")]
    assert all(b["maQr"].startswith("QR-") and len(b["maQr"]) == 15 for b in ds)
    assert next(x for x in ok(may.get(CHU_QUAN, "/quan-tri/khu-vuc")) if x["id"] == k)["soBan"] == 2
    loi(may.patch(CHU_QUAN, f"/quan-tri/khu-vuc/{k}", {"dangDung": False}), 409)      # còn bàn đang dùng
    ok(may.patch(CHU_QUAN, f"/quan-tri/khu-vuc/{k}", {"ten": "Sân thượng"}))
    assert _dong(may, "khu_vuc", k)["ten"] == "Sân thượng"


def test_loc_ban_theo_khu_dung_ten_tham_so(may_chung):
    """4.2: tên trường camelCase. Tham số `khuVucId` phải lọc được."""
    assert len(ok(may_chung.get(CHU_QUAN, "/quan-tri/ban", params={"khuVucId": 3}))) == 4


def test_doi_lien_ke_va_ma_qr(may):
    ok(may.put(CHU_QUAN, "/quan-tri/ban/1/lien-ke", {"banIds": [2, 3]}))
    lk = {(x["ban_id"], x["ban_lien_ke_id"]) for x in may.sql("SELECT ban_id, ban_lien_ke_id FROM ban_lien_ke WHERE 1 IN (ban_id, ban_lien_ke_id)")}
    assert lk == {(1, 2), (1, 3)}
    loi(may.put(CHU_QUAN, "/quan-tri/ban/1/lien-ke", {"banIds": [17]}), 409)          # khác khu
    loi(may.put(CHU_QUAN, "/quan-tri/ban/1/lien-ke", {"banIds": [1]}), 409)
    ok(may.put(CHU_QUAN, "/quan-tri/ban/1/lien-ke", {"banIds": []}))
    assert mot_gt(may, "SELECT count(*) FROM ban_lien_ke WHERE 1 IN (ban_id, ban_lien_ke_id)") == 0
    cu = _dong(may, "ban", 1)["ma_qr"]
    ok(may.post(CHU_QUAN, "/quan-tri/ban/1/doi-ma-qr"))
    assert _dong(may, "ban", 1)["ma_qr"] != cu
    loi(may.client.get(f"/api/app-khach/ban/{cu}"), 404)


def test_ca_lam_viec_them_sua_va_dinh_bien(may):
    ok(may.post(CHU_QUAN, "/quan-tri/ca-lam-viec", {"ma": "D", "ten": "Ca đêm", "gioBatDau": "22:00", "gioKetThuc": "02:00", "viTriId": 9}), 201)
    c = next(x for x in ok(may.get(CHU_QUAN, "/quan-tri/ca-lam-viec")) if x["ma"] == "D")
    assert (c["quaNuaDem"], c["daCoLich"], c["viTri"]["id"]) == (True, False, 9)
    ok(may.patch(CHU_QUAN, f"/quan-tri/ca-lam-viec/{c['id']}", {"gioBatDau": "23:00", "gioKetThuc": "03:00"}))
    assert _dong(may, "ca_lam_viec", c["id"])["gio_bat_dau"] == "23:00"
    truoc = chup(may, "ca_lam_viec")
    loi(may.patch(CHU_QUAN, "/quan-tri/ca-lam-viec/2", {"gioBatDau": "17:00"}), 409)   # ca đã có lịch
    khong_doi(may, truoc)
    for so in (0, 1, 5):
        ok(may.put(CHU_QUAN, "/quan-tri/dinh-bien", {"dong": [{"caLamViecId": c["id"], "viTriId": 9, "loaiNgay": "Thường", "soToiThieu": so}]}))
        assert mot_gt(may, "SELECT so_toi_thieu FROM dinh_bien WHERE ca_lam_viec_id = ?", (c["id"],)) == so


def test_phuong_thuc_thanh_toan_them_sua(may):
    ok(may.post(CHU_QUAN, "/quan-tri/phuong-thuc-tt", {"ma": "MOMO", "ten": "MoMo", "batBuocMaGd": True}), 201)
    p = next(x for x in ok(may.get(CHU_QUAN, "/quan-tri/phuong-thuc-tt")) if x["ma"] == "MOMO")
    assert (p["batBuocMaGd"], p["laTienMat"], p["dangDung"]) == (True, False, True)
    loi(may.post(CHU_QUAN, "/quan-tri/phuong-thuc-tt", {"ma": "MOMO", "ten": "x"}), 409, "TRUNG_LAP")
    ok(may.patch(CHU_QUAN, f"/quan-tri/phuong-thuc-tt/{p['id']}", {"ten": "Ví MoMo", "dangDung": False}))
    r = _dong(may, "phuong_thuc_tt", p["id"])
    assert (r["ten"], r["dang_dung"], r["bat_buoc_ma_gd"]) == ("Ví MoMo", 0, 1)
    loi(may.post(CHU_QUAN, "/quan-tri/phuong-thuc-tt", {"ten": "Thiếu mã"}), 422)


def test_tham_so_luu_nhieu_dong(may):
    ds = {t["ma"]: t for t in ok(may.get(CHU_QUAN, "/quan-tri/tham-so"))}
    assert len(ds) == 22 and ds["DON_VI_LAM_TRON"]["giaTri"] == "1000"
    ok(may.put(CHU_QUAN, "/quan-tri/tham-so", {"dong": [{"ma": "PHUT_DI_MUON", "giaTri": "15"}, {"ma": "GIO_MO_CUA", "giaTri": "09:30"}]}))
    ds = {t["ma"]: t for t in ok(may.get(CHU_QUAN, "/quan-tri/tham-so"))}
    assert (ds["PHUT_DI_MUON"]["giaTri"], ds["GIO_MO_CUA"]["giaTri"], ds["PHUT_DI_MUON"]["nguoiSua"]["id"]) == ("15", "09:30", 1)


BIEN_TS = [("TY_LE_COC_DECOR", "-1", 0), ("TY_LE_COC_DECOR", "0", 1), ("TY_LE_COC_DECOR", "50", 1), ("TY_LE_COC_DECOR", "100", 1), ("TY_LE_COC_DECOR", "101", 0),
           ("TY_LE_CANH_BAO_VANG", "0", 0), ("TY_LE_CANH_BAO_VANG", "1", 1), ("TY_LE_CANH_BAO_VANG", "99", 1), ("TY_LE_CANH_BAO_VANG", "100", 0),
           ("GIO_MO_CUA", "00:00", 1), ("GIO_MO_CUA", "23:59", 1), ("GIO_MO_CUA", "24:01", 0), ("GIO_MO_CUA", "9:00", 0), ("GIO_MO_CUA", "10:60", 0),
           ("PHUT_GIU_DAT_BAN", "0", 1), ("PHUT_GIU_DAT_BAN", "1.5", 0), ("PHUT_GIU_DAT_BAN", "abc", 0), ("DON_VI_LAM_TRON", "0", 0), ("DON_VI_LAM_TRON", "1", 1),
           ("DON_VI_LAM_TRON", "10000", 1), ("DON_VI_LAM_TRON", "999", 0), ("NGUONG_GIAM_GIA_QLC", "100", 1), ("NGUONG_GIAM_GIA_QLC", "100.1", 0),
           ("MOC_NGAY_KD", "06:00", 1)]


@pytest.mark.parametrize("ma,gt,duoc", BIEN_TS, ids=[f"{a}={b}" for a, b, _ in BIEN_TS])
def test_tham_so_o_bien(may, ma, gt, duoc):
    cu = mot_gt(may, "SELECT gia_tri FROM tham_so WHERE ma = ?", (ma,))
    r = may.put(CHU_QUAN, f"/quan-tri/tham-so/{ma}", {"giaTri": gt})
    if duoc:
        ok(r)
    else:
        loi(r, 422)
    assert mot_gt(may, "SELECT gia_tri FROM tham_so WHERE ma = ?", (ma,)) == (gt if duoc else cu)


def test_khong_vai_nao_khac_chu_quan_doi_duoc_quan_tri(may_chung):
    truoc = chup(may_chung)
    for t in (QLC_B, PHUC_VU, TN_BAN, MAY_KHO, MAY_BEP):
        for m, u, b in (("PATCH", "/quan-tri/tai-khoan-may/101", {"phutTuKhoa": 1}), ("POST", "/quan-tri/tai-khoan/7/dat-lai", {"matKhauMoi": "abc12345"}),
                        ("PUT", "/quan-tri/tham-so", {"dong": [{"ma": "PHUT_DI_MUON", "giaTri": "1"}]}),
                        ("POST", "/quan-tri/khu-vuc", {"ma": "Z", "ten": "z", "loaiXep": "Thường", "tienToMaBan": "Z"})):
            loi(may_chung._goi(m, t, u, json=b), 403)
    khong_doi(may_chung, truoc)
