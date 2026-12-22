"""Ca thử F1.0 Quản trị: đăng nhập thật, nhận máy, tài khoản, bàn, ca, phương thức, tham số."""
from tests.conftest import CHU_QUAN, QLC_B

MK = "songque123"


def _dn(may, ten, mk=MK):
    return may.client.post("/api/auth/dang-nhap", json={"tenDangNhap": ten, "matKhau": mk})


def _hd(token):
    return {"Authorization": f"Bearer {token}"}


def test_dang_nhap_va_doi_mat_khau(may_that):
    c = may_that.client
    assert _dn(may_that, "nv002", "sai").status_code == 401
    assert _dn(may_that, "may-kho").status_code == 401                     # máy phải mở bằng /auth/may
    r = _dn(may_that, "NV002")
    assert r.status_code == 200, r.text
    tk = r.json()
    assert tk["nguoiThaoTac"]["hoTen"] == "Đỗ Minh Tuấn" and tk["vaiTro"] == ["QUAN_LY_CA"]
    assert tk["caHienTai"]["ca"] == "B"
    assert c.get("/api/auth/toi").status_code == 401
    assert c.get("/api/auth/toi", headers=_hd(tk["token"] + "x")).status_code == 401
    assert c.get("/api/quan-tri/tai-khoan", headers=_hd(tk["token"])).status_code == 403
    r = c.post("/api/auth/doi-mat-khau", headers=_hd(tk["token"]), json={"matKhauCu": MK, "matKhauMoi": "abc"})
    assert r.status_code == 422
    r = c.post("/api/auth/doi-mat-khau", headers=_hd(tk["token"]), json={"matKhauCu": MK, "matKhauMoi": "matkhau2026"})
    assert r.status_code == 200
    assert c.get("/api/auth/toi", headers=_hd(tk["token"])).status_code == 401      # token cũ hết hiệu lực
    assert c.get("/api/auth/toi", headers=_hd(r.json()["token"])).status_code == 200
    assert _dn(may_that, "nv002", "matkhau2026").status_code == 200


def test_mo_may_va_nhan_may(may_that):
    c = may_that.client
    r = c.post("/api/auth/may", json={"may": "may-thu-ngan", "maDinhDanh": "DEV-LA", "matKhau": MK})
    assert r.status_code == 401                                                     # thiết bị lạ (NFR-02)
    r = c.post("/api/auth/may", json={"may": "may-thu-ngan", "maDinhDanh": "DEV-POS-01", "matKhau": MK})
    assert r.status_code == 200, r.text
    m = r.json()
    assert m["nguoiThaoTac"] is None and {x["nhanVien"]["hoTen"] for x in m["coTheTruc"]} >= {"Đặng Thu Hằng", "Lê Thị Hoa"}
    h = _hd(m["token"])
    assert c.post("/api/auth/may/nhan-may", headers=h, json={"tenDangNhap": "nv005", "maPin": "000000"}).status_code == 401
    assert c.post("/api/auth/may/nhan-may", headers=h, json={"tenDangNhap": "nv007", "maPin": "123456"}).status_code == 409
    r = c.post("/api/auth/may/nhan-may", headers=h, json={"tenDangNhap": "nv005", "maPin": "123456"})
    assert r.status_code == 200, r.text
    assert r.json()["nguoiThaoTac"]["hoTen"] == "Đặng Thu Hằng" and r.json()["caHienTai"]["vaiThuNgan"] == "Phụ trách bàn"
    assert c.post("/api/auth/mo-khoa", headers=h, json={"maPin": "123456"}).status_code == 200
    luot = may_that.sql("SELECT nhan_vien_id, can_cu FROM luot_truc_may WHERE gio_giao IS NULL")
    assert luot == [{"nhan_vien_id": 5, "can_cu": "Lịch ca"}]


def test_tai_khoan_va_phan_quyen(may):
    r = may.get(CHU_QUAN, "/quan-tri/tai-khoan", params={"loai": "Máy"}).json()
    assert r["tongSo"] == 6 and len(r["vaiTro"]) == 6
    assert may.get(QLC_B, "/quan-tri/tai-khoan").status_code == 403
    nv = may.post(CHU_QUAN, "/nhan-vien/ho-so", {"hoTen": "Đinh Thu Hà", "viTriId": 4, "hinhThuc": "Bán thời gian",
                                                 "ngayVaoLam": "2026-11-14"}).json()
    r = may.post(CHU_QUAN, "/quan-tri/tai-khoan", {"nhanVienId": nv["id"], "matKhauTam": "batdau2026", "maPinTam": "2468",
                                                   "vaiTro": ["PHUC_VU"], "quyenBepTruong": True})
    assert r.status_code == 409                                                      # bếp trưởng phải kèm BEP_BAR
    r = may.post(CHU_QUAN, "/quan-tri/tai-khoan", {"nhanVienId": nv["id"], "matKhauTam": "batdau2026", "maPinTam": "2468",
                                                   "vaiTro": ["PHUC_VU"]})
    assert r.status_code == 201, r.text
    tk = r.json()
    assert tk["tenDangNhap"] == "nv014" and [v["ma"] for v in tk["vaiTro"]] == ["PHUC_VU"] and tk["daDatPin"]
    r = may.put(CHU_QUAN, f"/quan-tri/tai-khoan/{tk['id']}/vai-tro", {"vaiTro": ["PHUC_VU", "THU_NGAN"]})
    assert [v["ma"] for v in r.json()["vaiTro"]] == ["THU_NGAN", "PHUC_VU"]
    assert may.post(CHU_QUAN, f"/quan-tri/tai-khoan/{tk['id']}/khoa", {"lyDo": "Thử"}).json()["trangThai"] == "Đã khóa"
    assert may.post(CHU_QUAN, "/quan-tri/tai-khoan/1/khoa", {}).status_code == 409   # không tự khóa mình


def test_khu_vuc_ban_ca_phuong_thuc_tham_so(may):
    r = may.post(CHU_QUAN, "/quan-tri/ban", {"khuVucId": 2, "soCho": 4})
    assert r.status_code == 201 and r.json()["ma"] == "S11" and r.json()["maQr"].startswith("QR-")
    b = r.json()
    r = may.put(CHU_QUAN, f"/quan-tri/ban/{b['id']}/lien-ke", {"banIds": [26]})
    assert r.json()["lienKe"] == ["S10"]
    assert may.put(CHU_QUAN, f"/quan-tri/ban/{b['id']}/lien-ke", {"banIds": [1]}).status_code == 409   # khác khu
    assert may.post(CHU_QUAN, f"/quan-tri/ban/{b['id']}/doi-ma-qr").json()["maQr"] != b["maQr"]
    ca = may.get(CHU_QUAN, "/quan-tri/ca-lam-viec").json()
    b_ca = next(c for c in ca if c["ma"] == "B")
    assert b_ca["quaNuaDem"] and b_ca["daCoLich"]
    assert may.patch(CHU_QUAN, f"/quan-tri/ca-lam-viec/{b_ca['id']}", {"gioKetThuc": "23:00"}).status_code == 409
    r = may.put(CHU_QUAN, "/quan-tri/dinh-bien", {"dong": [{"caLamViecId": 2, "viTriId": 4, "loaiNgay": "Cuối tuần",
                                                           "soToiThieu": 8}]})
    assert any(d["soToiThieu"] == 8 for c in r.json() if c["id"] == 2 for d in c["dinhBien"])
    r = may.patch(CHU_QUAN, "/quan-tri/phuong-thuc-tt/4", {"dangDung": False})
    assert r.json()["dangDung"] is False
    r = may.put(CHU_QUAN, "/quan-tri/tham-so/PHUT_GIU_DAT_BAN", {"giaTri": "20"})
    assert r.status_code == 200 and r.json()["giaTri"] == "20" and r.json()["nguoiSua"]["id"] == 1
    assert may.put(CHU_QUAN, "/quan-tri/tham-so/GIO_DONG_BEP", {"giaTri": "25:00"}).status_code == 422
    assert may.sql("SELECT count(*) AS n FROM nhat_ky_thao_tac WHERE bang = 'tham_so'")[0]["n"] == 1


def test_nguoi_co_the_truc_theo_viec_dong_quan(may_that):
    """7.18 bước 2: người trong danh sách đóng quán chỉ nhận máy làm đúng việc được giao (VIEC_THEO_MAY)."""
    c = may_that.client

    def co_the_truc(may, tb):
        r = c.post("/api/auth/may", json={"may": may, "maDinhDanh": tb, "matKhau": MK})
        assert r.status_code == 200, r.text
        return {(x["nhanVien"]["hoTen"], x["canCu"]) for x in r.json()["coTheTruc"]}

    pv = co_the_truc("may-phuc-vu", "DEV-TAB-T1")
    assert pv and all(cc == "Lịch ca" for _, cc in pv)                  # trước đây hiện cả quản lý ca, thu ngân, pha chế
    assert co_the_truc("may-bep", "DEV-KDS-BEP") == {("Lương Văn Bình (giả định)", "Lịch ca")}
    dq = "Danh sách đóng quán"
    assert {t for t, cc in co_the_truc("may-kho", "DEV-PC-KHO") if cc == dq} == {"Đỗ Minh Tuấn", "Ngô Thị Lan"}   # Kiểm kê
    assert {t for t, cc in co_the_truc("may-quay-bar", "DEV-KDS-BAR") if cc == dq} == {"Đỗ Minh Tuấn"}
    assert all(cc == "Lịch ca" for _, cc in co_the_truc("may-thu-ngan", "DEV-POS-01"))  # Lê Thị Hoa đã có lịch ca
