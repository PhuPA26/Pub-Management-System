"""Luồng đúng và biên của F1.6 (nhân viên): kiểm cả phản hồi lẫn dữ liệu trong CSDL.

Căn cứ: thiết kế mục 10; QT-NV-01…08.
"""
from __future__ import annotations

import pytest

from tests.api.test_08_nhan_vien_thuc_don_quan_tri import LONG, NV7, _cc, _doi, _lich
from tests.api.tien_ich import CHU_QUAN, MAY_CHAM_CONG, PHUC_VU, QLC_B, chup, khong_doi, loi, mot_gt, ok


def _dong(may, bang, id_):
    return may.sql(f"SELECT * FROM {bang} WHERE id = ?", (id_,))[0]


# =============================================================================================== danh mục chỉ đọc
def test_danh_muc_nhan_vien(may_chung):
    vt = ok(may_chung.get(PHUC_VU, "/nhan-vien/vi-tri"))
    assert [v["ma"] for v in vt] == ["CHU_QUAN", "QUAN_LY_CA", "THU_NGAN", "PHUC_VU", "BEP_TRUONG", "PHU_BEP", "PHA_CHE", "THU_KHO", "BAO_VE"]
    ca = {c["ma"]: c for c in ok(may_chung.get(PHUC_VU, "/nhan-vien/ca-lam-viec"))}
    assert (ca["B"]["gioBatDau"], ca["B"]["gioKetThuc"], ca["B"]["coDsDongQuan"]) == ("16:00", "00:00", True)
    assert ca["KHO"]["viTriId"] == 8 and ca["A"]["quaNuaDem"] is False
    db = ok(may_chung.get(QLC_B, "/nhan-vien/dinh-bien"))
    assert len(db) == 20 and all(set(d) == {"caLamViecId", "viTriId", "loaiNgay", "soToiThieu"} for d in db)
    loi(may_chung.get(PHUC_VU, "/nhan-vien/dinh-bien"), 403)


# =============================================================================================== hồ sơ
def test_ho_so_them_sua_nghi_viec(may):
    r = ok(may.post(CHU_QUAN, "/nhan-vien/ho-so", {"hoTen": "Đinh Thu Hà", "viTriId": 4, "hinhThuc": "Bán thời gian", "ngayVaoLam": "2026-11-14"}), 201)
    assert r["ma"] and r["taiKhoan"] is None and r["trangThai"] == "Đang làm"
    nv = r["id"]
    ok(may.patch(CHU_QUAN, f"/nhan-vien/ho-so/{nv}", {"diaChi": "Hà Nội", "viTriId": 7, "hinhThuc": "Chính thức"}))
    d = _dong(may, "nhan_vien", nv)
    assert (d["dia_chi"], d["vi_tri_id"], d["hinh_thuc"], d["ho_ten"]) == ("Hà Nội", 7, "Chính thức", "Đinh Thu Hà")
    ok(may.patch(CHU_QUAN, f"/nhan-vien/ho-so/{nv}", {"ngayNghiViec": "2026-11-15"}))            # ngày mai: vẫn Đang làm
    assert _dong(may, "nhan_vien", nv)["trang_thai"] == "Đang làm"
    ok(may.patch(CHU_QUAN, f"/nhan-vien/ho-so/{nv}", {"ngayNghiViec": "2026-11-14"}))            # hôm nay: nghỉ ngay
    assert _dong(may, "nhan_vien", nv)["trang_thai"] == "Đã nghỉ"
    truoc = chup(may, "nhan_vien")
    loi(may.patch(CHU_QUAN, "/nhan-vien/ho-so/7", {"ngayNghiViec": "2026-11-14"}), 409)           # còn ca 15/11 (10.2)
    khong_doi(may, truoc)


@pytest.mark.parametrize("sua,ma", [({"sdt": "0912345678"}, 200), ({"sdt": "091234567"}, 422), ({"soCccd": "001203004789"}, 200), ({"soCccd": "00120300478"}, 422),
                                    ({"soCccd": "0012030047890"}, 422), ({"ngaySinh": "2026-11-15"}, 422)],
                         ids=["sdt-10", "sdt-9", "cccd-12", "cccd-11", "cccd-13", "sinh-ngay-mai"])
def test_do_dai_sdt_cccd_o_bien(may, sua, ma):
    r = may.patch(CHU_QUAN, "/nhan-vien/ho-so/9", sua)
    assert r.status_code == ma, r.text


# =============================================================================================== lịch ca
def test_chep_lich_va_rut_lai(may):
    r = ok(may.post(QLC_B, "/nhan-vien/lich-ca", {"tuanBatDau": "2026-11-16", "chepTuTuan": "2026-11-09"}), 201)
    lid = r["id"]
    so = mot_gt(may, "SELECT count(*) FROM phan_ca WHERE ngay BETWEEN '2026-11-16' AND '2026-11-22' AND trang_thai = 'Hiệu lực'")
    assert so == mot_gt(may, "SELECT count(*) FROM phan_ca WHERE ngay BETWEEN '2026-11-09' AND '2026-11-15' AND trang_thai = 'Hiệu lực'") > 0
    u = f"/nhan-vien/lich-ca/{lid}"
    loi(may.post(QLC_B, f"{u}/rut-lai"), 409)                                        # còn Nháp
    r = may.post(QLC_B, f"{u}/trinh-duyet")
    if r.status_code == 409:                                                         # lịch mẫu thiếu thu ngân theo định biên (QT-NV-06)
        assert r.json()["quyTac"] == "QT-NV-06"
        may.sql("SELECT 1")
        pytest.fail(f"lịch chép nguyên từ tuần đã duyệt lại không trình duyệt được: {r.text}")
    assert _dong(may, "lich_ca_tuan", lid)["trang_thai"] == "Chờ duyệt"
    loi(may.put(QLC_B, f"{u}/phan-ca", {"thayDoi": [{"nhanVienId": 7, "ngay": "2026-11-16", "caLamViecId": None}]}), 409)
    ok(may.post(QLC_B, f"{u}/rut-lai"))
    assert _dong(may, "lich_ca_tuan", lid)["trang_thai"] == "Nháp"


def _lich_trong(may):
    """Lịch không ai có ca A, B nên trình duyệt được (chỉ đòi thu ngân khi ca đã có người, 10.3)."""
    lid = _lich(may, "2026-11-23")
    ok(may.put(QLC_B, f"/nhan-vien/lich-ca/{lid}/phan-ca", {"thayDoi": [{"nhanVienId": 13, "ngay": "2026-11-23", "caLamViecId": 3}]}))
    return lid


def test_vong_doi_lich_ca(may):
    lid = _lich_trong(may)
    u = f"/nhan-vien/lich-ca/{lid}"
    loi(may.post(CHU_QUAN, f"{u}/duyet"), 409)
    ok(may.post(QLC_B, f"{u}/trinh-duyet"))
    ok(may.post(QLC_B, f"{u}/rut-lai"))
    ok(may.post(QLC_B, f"{u}/trinh-duyet"))
    loi(may.post(CHU_QUAN, f"{u}/tra-lai", {"lyDo": ""}), 422)
    loi(may.post(CHU_QUAN, f"{u}/tra-lai"), (409, 422))
    ok(may.post(CHU_QUAN, f"{u}/tra-lai", {"lyDo": "Thiếu người thứ Bảy"}))
    r = _dong(may, "lich_ca_tuan", lid)
    assert (r["trang_thai"], r["ly_do_tra_lai"], r["nguoi_tra_lai_id"]) == ("Nháp", "Thiếu người thứ Bảy", 1)
    ok(may.post(QLC_B, f"{u}/trinh-duyet"))
    # nhân viên chưa thấy lịch chưa duyệt
    assert ok(may.get("nv013", "/nhan-vien/cua-toi/lich-ca", params={"tuan": "2026-11-23"}))["daCongBo"] is False
    ok(may.post(CHU_QUAN, f"{u}/duyet"))
    r = ok(may.get("nv013", "/nhan-vien/cua-toi/lich-ca", params={"tuan": "2026-11-23"}))
    assert r["daCongBo"] and [len(d["ca"]) for d in r["duLieu"]] == [1, 0, 0, 0, 0, 0, 0] and r["duLieu"][1]["nghi"]
    truoc = chup(may, "lich_ca_tuan", "phan_ca")
    for t, v in ((QLC_B, "trinh-duyet"), (QLC_B, "rut-lai"), (CHU_QUAN, "duyet"), (CHU_QUAN, "tra-lai")):
        loi(may.post(t, f"{u}/{v}", {"lyDo": "x"}), 409)
    khong_doi(may, truoc)


def test_phan_ca_xoa_o_va_mot_o_loi_thi_khong_luu(may):
    lid = _lich(may, "2026-11-23")
    u = f"/nhan-vien/lich-ca/{lid}/phan-ca"
    o1 = {"nhanVienId": 7, "ngay": "2026-11-23", "caLamViecId": 1, "khuVucId": 1}
    ok(may.put(QLC_B, u, {"thayDoi": [o1]}))
    truoc = chup(may, "phan_ca")
    r = loi(may.put(QLC_B, u, {"thayDoi": [{"nhanVienId": 8, "ngay": "2026-11-23", "caLamViecId": 1, "khuVucId": 1},
                                           {"nhanVienId": 9, "ngay": "2026-12-23", "caLamViecId": 1, "khuVucId": 1}]}), 409)
    assert "1" in r["chiTiet"][0]["truong"]
    khong_doi(may, truoc)
    ok(may.put(QLC_B, u, {"thayDoi": [{"nhanVienId": 7, "ngay": "2026-11-23", "caLamViecId": None}]}))
    assert mot_gt(may, "SELECT count(*) FROM phan_ca WHERE ngay = '2026-11-23' AND trang_thai = 'Hiệu lực'") == 0


# =============================================================================================== đổi ca
def _tt(may, p):
    return _dong(may, "phieu_doi_ca", p)["trang_thai"]


def test_doi_ca_nhap_gui_tu_choi_nhan(may):
    p = ok(_doi(may, gui=False), 201)["id"]
    u = f"/nhan-vien/doi-ca/{p}"
    assert _tt(may, p) == "Nháp"
    loi(may.post(LONG, f"{u}/dong-y"), 409)                                          # chưa gửi
    loi(may.post(LONG, f"{u}/gui"), 403)
    ok(may.post(NV7, f"{u}/gui"))
    assert _tt(may, p) == "Chờ người nhận"
    loi(may.post(NV7, f"{u}/gui"), 409)
    loi(may.post(LONG, f"{u}/tu-choi-nhan", {"lyDo": " "}), 422)
    loi(may.post(LONG, f"{u}/tu-choi-nhan"), (409, 422))
    loi(may.post(NV7, f"{u}/tu-choi-nhan", {"lyDo": "x"}), 403)
    truoc = chup(may, "phan_ca")
    ok(may.post(LONG, f"{u}/tu-choi-nhan", {"lyDo": "Bận học"}))
    r = _dong(may, "phieu_doi_ca", p)
    assert (r["trang_thai"], r["ly_do_tu_choi"]) == ("Từ chối", "Bận học")
    khong_doi(may, truoc)
    ok(_doi(may), 201)                                                               # phiếu cũ kết thúc thì lập phiếu mới được


@pytest.mark.parametrize("buoc", ["Nháp", "Chờ người nhận", "Chờ duyệt"])
def test_doi_ca_rut_lai_o_moi_buoc(may, buoc):
    p = ok(_doi(may, gui=buoc != "Nháp"), 201)["id"]
    u = f"/nhan-vien/doi-ca/{p}"
    if buoc == "Chờ duyệt":
        ok(may.post(LONG, f"{u}/dong-y"))
    assert _tt(may, p) == buoc
    loi(may.post(LONG, f"{u}/rut-lai"), 403)
    ok(may.post(NV7, f"{u}/rut-lai"))
    r = _dong(may, "phieu_doi_ca", p)
    assert r["trang_thai"] == "Đã rút" and r["thoi_diem_rut"].startswith("2026-11-14 20:0")
    loi(may.post(NV7, f"{u}/rut-lai"), 409)
    loi(may.post(QLC_B, f"{u}/duyet"), 409)


def test_quan_ly_tu_choi_doi_ca(may):
    p = ok(_doi(may), 201)["id"]
    u = f"/nhan-vien/doi-ca/{p}"
    loi(may.post(QLC_B, f"{u}/tu-choi", {"lyDo": "x"}), 409)                          # người nhận chưa đồng ý
    ok(may.post(LONG, f"{u}/dong-y"))
    loi(may.post(QLC_B, f"{u}/tu-choi", {"lyDo": ""}), 422)
    truoc = chup(may, "phan_ca")
    ok(may.post(QLC_B, f"{u}/tu-choi", {"lyDo": "Thiếu người khu sân"}))
    r = _dong(may, "phieu_doi_ca", p)
    assert (r["trang_thai"], r["nguoi_duyet_id"], r["ly_do_tu_choi"]) == ("Từ chối", 2, "Thiếu người khu sân")
    khong_doi(may, truoc)


def test_duyet_doi_ca_chuyen_ca_va_khu_vuc(may):
    """10.6: người nhận được đúng ngày, ca, vị trí, khu vực của người xin."""
    p = ok(_doi(may), 201)["id"]
    ok(may.post(LONG, f"/nhan-vien/doi-ca/{p}/dong-y"))
    ok(may.post(QLC_B, f"/nhan-vien/doi-ca/{p}/duyet"))
    assert _dong(may, "phan_ca", 22)["trang_thai"] == "Đã đổi"
    m = may.sql("SELECT * FROM phan_ca WHERE nhan_vien_id = 9 AND ngay = '2026-11-15'")
    assert [(x["ca_lam_viec_id"], x["vi_tri_id"], x["khu_vuc_id"], x["trang_thai"]) for x in m] == [(2, 4, 1, "Hiệu lực")]


# =============================================================================================== chấm công
@pytest.mark.parametrize("gio,ma,muon", [("2026-11-15 13:59:00", 409, None), ("2026-11-15 14:00:00", 200, 0), ("2026-11-15 14:01:00", 200, 0),
                                         ("2026-11-15 16:00:00", 200, 0), ("2026-11-15 16:10:00", 200, 0), ("2026-11-15 16:11:00", 200, 11),
                                         ("2026-11-15 20:00:00", 200, 240), ("2026-11-15 23:59:00", 200, 479), ("2026-11-16 00:00:00", 409, None)])
def test_cham_vao_quanh_ca_b(may, gio, ma, muon):
    """10.7: chấm vào từ 120 phút trước giờ ca tới trước giờ hết ca; đi muộn chỉ tính khi quá 10 phút."""
    may.dat_gio(gio)
    r = _cc(may, "vao", "nv007")
    assert r.status_code == ma, r.text
    if ma == 200:
        c = may.sql("SELECT * FROM cham_cong WHERE phan_ca_id = 22")[0]
        assert c["gio_vao"] == c["gio_vao_he_thong"] and c["gio_vao"][:16] == gio[:16] and c["di_muon_phut"] == muon


def test_cham_vao_ra_va_man_vua_cham(may):
    may.dat_gio("2026-11-15 16:12:00")
    ok(_cc(may, "vao", "nv007"))
    may.dat_gio("2026-11-16 00:14:00")
    r = ok(_cc(may, "ra", "nv007"))
    assert (r["gioCongPhut"], r["lamThemPhut"], r["veSomPhut"]) == (468, 14, 0)       # ví dụ 10.7: 7 giờ 48 phút
    v = ok(may.get(MAY_CHAM_CONG, "/nhan-vien/cham-cong/vua-cham"))["duLieu"]
    assert len(v) <= 10 and {(x["hoTen"], x["kieu"]) for x in v} >= {("Trần Văn Nam", "vao"), ("Trần Văn Nam", "ra")}
    loi(may.get(PHUC_VU, "/nhan-vien/cham-cong/vua-cham"), 403)


@pytest.mark.parametrize("vao,ma", [("2026-11-15 11:59:00", 422), ("2026-11-15 12:00:00", 200), ("2026-11-15 16:00:00", 200), ("2026-11-15 16:30:00", 200),
                                    ("2026-11-15 17:30:00", 422)])
def test_bo_sung_gio_vao_trong_khung_4_gio(may, vao, ma):
    """10.8: giờ bổ sung nằm trong khung ca ± 4 giờ (ca B 16:00–00:00), và không ở tương lai (bây giờ 17:00)."""
    may.dat_gio("2026-11-15 16:00:00")
    ok(_cc(may, "vao", QLC_B))
    may.dat_gio("2026-11-15 17:00:00")
    r = may.post(QLC_B, "/nhan-vien/cham-cong/22/bo-sung", {"gioVao": vao, "lyDo": "Quên chấm"})
    assert r.status_code == ma or (ma == 422 and r.status_code == 409), r.text
    c = may.sql("SELECT * FROM cham_cong WHERE phan_ca_id = 22")
    if ma == 200:
        assert (c[0]["gio_vao"], c[0]["gio_vao_he_thong"], c[0]["la_bo_sung"], c[0]["nguoi_bo_sung_id"], c[0]["ly_do_bo_sung"]) == (vao, None, 1, 2, "Quên chấm")
    else:
        assert c == []


def _co_lam_them(may):
    """nv007 ra lúc 00:14, làm thêm 14 phút, chưa xác nhận."""
    may.dat_gio("2026-11-15 16:00:00")
    may.vao_ca("2026-11-15")
    may.dat_gio("2026-11-16 00:14:00")
    ok(_cc(may, "ra", "nv007"))


@pytest.mark.parametrize("than,cong,xn", [({"xacNhan": False}, 480, 0), ({"xacNhan": True}, 494, 1), ({"xacNhan": True, "soPhut": 0}, 480, 1),
                                          ({"xacNhan": True, "soPhut": 1}, 481, 1), ({"xacNhan": True, "soPhut": 7}, 487, 1), ({"xacNhan": True, "soPhut": 13}, 493, 1),
                                          ({"xacNhan": True, "soPhut": 14}, 494, 1)])
def test_xac_nhan_lam_them_trong_bien(may, than, cong, xn):
    _co_lam_them(may)
    # QT-NV-04: quản lý ca B còn thao tác được khi còn trong ca hoặc trong danh sách đóng quán, nên xác nhận lúc 23:59 ngày hôm sau
    may.dat_gio("2026-11-15 23:59:00")
    ok(may.post(QLC_B, "/nhan-vien/cham-cong/22/lam-them", than))
    c = may.sql("SELECT * FROM cham_cong WHERE phan_ca_id = 22")[0]
    assert (c["gio_cong_phut"], c["lam_them_da_xac_nhan"], c["lam_them_phut"]) == (cong, xn, 14)


def test_xac_nhan_lam_them_qua_so_phut(may):
    _co_lam_them(may)
    may.dat_gio("2026-11-15 23:59:00")
    truoc = chup(may, "cham_cong")
    loi(may.post(QLC_B, "/nhan-vien/cham-cong/22/lam-them", {"xacNhan": True, "soPhut": 15}), (409, 422))
    khong_doi(may, truoc)


# =============================================================================================== của tôi, bảng công
def test_lich_ca_cua_toi(may_chung):
    r = ok(may_chung.get(PHUC_VU, "/nhan-vien/cua-toi/lich-ca", params={"tuan": "2026-11-09"}))
    d = {x["ngay"]: x for x in r["duLieu"]}
    assert len(d) == 7 and r["daCongBo"] and d["2026-11-09"]["nghi"] and [c["ca"] for c in d["2026-11-14"]["ca"]] == ["B"]


def test_cham_cong_cua_toi_khop_bang_cong(may_chung):
    """Mẫu: Trần Văn Nam 14/11 vào 16:12, giờ công 7 giờ 48 phút, đi muộn 12 phút."""
    t = {x["ngay"]: x for x in ok(may_chung.get(PHUC_VU, "/nhan-vien/cua-toi/cham-cong", params={"thang": "2026-11"}))["duLieu"]}
    b = ok(may_chung.get(QLC_B, "/nhan-vien/bang-cong/7", params={"thang": "2026-11"}))
    assert b["thang"] == "2026-11" and {x["ngay"]: x for x in b["duLieu"]} == t
    assert (t["2026-11-14"]["gioCongPhut"], t["2026-11-14"]["diMuonPhut"], t["2026-11-14"]["gioVao"]) == (468, 12, "2026-11-14 16:12:00")
    assert ok(may_chung.get(QLC_B, "/nhan-vien/bang-cong/7", params={"thang": "2026-10"}))["duLieu"] == []
    tong = next(x for x in ok(may_chung.get(QLC_B, "/nhan-vien/bang-cong", params={"thang": "2026-11"}))["duLieu"] if x["nhanVien"]["id"] == 7)
    assert tong["tongGioCongPhut"] == sum(x["gioCongPhut"] or 0 for x in t.values()) and tong["diMuon"] == 1


# =============================================================================================== đóng quán, đăng ký ca
def test_lap_danh_sach_dong_quan_ngay_moi(may):
    may.dat_gio("2026-11-15 23:30:00")
    may.vao_ca("2026-11-15")
    r = ok(may.put(QLC_B, "/nhan-vien/dong-quan", {"ngayKd": "2026-11-15", "dong": [{"nhanVienId": 6, "viec": ["Thanh toán bàn cuối", "Chốt ca"]}]}))
    assert r["trangThai"] == "Đang hiệu lực" and r["ngayKd"] == "2026-11-15"
    ds = r["id"]
    loi(may.post(PHUC_VU, f"/nhan-vien/dong-quan/{ds}/xong-viec", {"nhanVienId": 6, "viec": "Chốt ca"}), 403)      # việc của người khác
    ok(may.post(QLC_B, f"/nhan-vien/dong-quan/{ds}/xong-viec", {"nhanVienId": 6, "viec": "Thanh toán bàn cuối"}))
    v = may.sql("SELECT viec_duoc_giao AS v, gio_xong AS g FROM dong_dong_quan WHERE danh_sach_dong_quan_id = ? ORDER BY 1", (ds,))
    xong = {x["v"]: x["g"] for x in v}
    assert xong["Chốt ca"] is None and xong["Thanh toán bàn cuối"].startswith("2026-11-15 23:3")
    assert set(xong) == {"Chốt ca", "Thanh toán bàn cuối", "Duyệt và chốt báo cáo"}              # quản lý ca B luôn có tên (QT-NV-04)
    loi(may.put(QLC_B, "/nhan-vien/dong-quan", {"ngayKd": "2026-11-15", "dong": [{"nhanVienId": 7, "viec": ["Chốt ca"]}]}), (409, 422))   # việc không hợp vị trí


@pytest.mark.parametrize("gio,dung", [("2026-11-18 23:59:00", True), ("2026-11-19 00:00:01", False)])
def test_han_gui_dang_ky_ca(may, gio, dung):
    """10.11: hạn là 00:00 thứ Năm của tuần trước tuần đăng ký; gửi muộn vẫn nhận nhưng đánh dấu."""
    ok(may.put(PHUC_VU, "/nhan-vien/dang-ky-ca/cua-toi", {"tuanBatDau": "2026-11-23", "dong": [{"ngay": "2026-11-23", "caLamViecId": 2},
                                                                                             {"ngay": "2026-11-29", "caLamViecId": 1}]}))
    may.dat_gio(gio)
    r = ok(may.post(PHUC_VU, "/nhan-vien/dang-ky-ca/cua-toi/gui", {"tuanBatDau": "2026-11-23"}))
    assert r["trangThai"] == "Đã gửi" and r["dungHan"] is dung and r["tomTat"]["soCa"] == 2
    truoc = chup(may, "phieu_dang_ky_ca", "dong_dang_ky_ca")
    loi(may.post(PHUC_VU, "/nhan-vien/dang-ky-ca/cua-toi/gui", {"tuanBatDau": "2026-11-23"}), 409)
    loi(may.put(PHUC_VU, "/nhan-vien/dang-ky-ca/cua-toi", {"tuanBatDau": "2026-11-23", "dong": []}), 409)
    khong_doi(may, truoc)
