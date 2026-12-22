"""Ca thử F1.6 Nhân viên (thiết kế backend 10)."""
from tests.conftest import CHU_QUAN, MAY_CHAM_CONG, PHUC_VU, QLC_B

NAM, LONG, MAI = "nv007", "nv009", "nv010"


def test_ho_so(may):
    r = may.get(CHU_QUAN, "/nhan-vien/ho-so").json()
    assert r["tongSo"] == 13 and r["demTheo"]["Phục vụ"] == 4
    assert may.get(QLC_B, "/nhan-vien/ho-so").status_code == 403
    may.sql("UPDATE nhan_vien SET so_cccd = '001203004789' WHERE id = 7")
    assert may.get(CHU_QUAN, "/nhan-vien/ho-so/7").json()["soCccd"] == "0012•••••789"
    assert may.get(CHU_QUAN, "/nhan-vien/ho-so/7/cccd").json()["soCccd"] == "001203004789"
    assert may.sql("SELECT hanh_dong FROM nhat_ky_thao_tac WHERE bang = 'nhan_vien' ORDER BY id DESC LIMIT 1")[0][
        "hanh_dong"] == "Xem CCCD"
    r = may.post(CHU_QUAN, "/nhan-vien/ho-so", {"hoTen": "Đinh Thu Hà", "viTriId": 4, "hinhThuc": "Bán thời gian",
                                               "ngayVaoLam": "2026-11-14"})
    assert r.status_code == 201 and r.json()["ma"] == "NV014" and r.json()["taiKhoan"] is None
    # còn ca sau ngày nghỉ việc
    assert may.patch(CHU_QUAN, "/nhan-vien/ho-so/8", {"ngayNghiViec": "2026-11-14"}).status_code == 409
    # tài khoản khóa từ ngày nghỉ việc nên còn ca đúng ngày đó cũng chặn; Lan không có ca từ 15/11
    assert may.patch(CHU_QUAN, "/nhan-vien/ho-so/12", {"ngayNghiViec": "2026-11-14"}).status_code == 409
    may.dat_gio("2026-11-15 08:00:00")
    r = may.patch(CHU_QUAN, "/nhan-vien/ho-so/12", {"ngayNghiViec": "2026-11-15"})
    assert r.json()["trangThai"] == "Đã nghỉ" and r.json()["taiKhoan"]["trangThai"] == "Đã khóa"


def test_lich_ca_tuan(may):
    tuan = "2026-11-16"
    r = may.get(QLC_B, "/nhan-vien/lich-ca", params={"tuan": tuan}).json()
    assert r["id"] is None and r["thaoTacDuocPhep"] == ["lap"]
    lich = may.post(QLC_B, "/nhan-vien/lich-ca", {"tuanBatDau": tuan}).json()
    r = may.put(QLC_B, f"/nhan-vien/lich-ca/{lich['id']}/phan-ca", {"thayDoi": [
        {"nhanVienId": 7, "ngay": "2026-11-16", "caLamViecId": 2}]})
    assert r.status_code == 409 and "khu vực" in r.json()["chiTiet"][0]["message"]
    r = may.put(QLC_B, f"/nhan-vien/lich-ca/{lich['id']}/phan-ca", {"thayDoi": [
        {"nhanVienId": 7, "ngay": "2026-11-16", "caLamViecId": 2, "khuVucId": 1},
        {"nhanVienId": 5, "ngay": "2026-11-16", "caLamViecId": 1}]})
    assert r.status_code == 200, r.text
    hang = next(n for n in r.json()["nhanVien"] if n["id"] == 5)
    assert hang["o"][0]["vaiThuNgan"] == "Cả hai"
    assert may.post(CHU_QUAN, f"/nhan-vien/lich-ca/{lich['id']}/duyet").status_code == 409     # chưa trình
    # ca B có người nhưng chưa có thu ngân: trigger trg_lich_ca_tuan_vai chặn trình duyệt (QT-NV-06, KT-21)
    r = may.post(QLC_B, f"/nhan-vien/lich-ca/{lich['id']}/trinh-duyet")
    assert r.status_code == 409 and r.json()["quyTac"] == "QT-NV-06", r.text
    # ca B hai thu ngân: tự gán người đầu phụ trách bàn, người sau thanh toán; thêm người thứ ba phụ trách bàn bị chặn
    r = may.put(QLC_B, f"/nhan-vien/lich-ca/{lich['id']}/phan-ca", {"thayDoi": [
        {"nhanVienId": 4, "ngay": "2026-11-16", "caLamViecId": 2},
        {"nhanVienId": 6, "ngay": "2026-11-16", "caLamViecId": 2}]})
    assert r.status_code == 200, r.text
    vai = {n["id"]: n["o"][0]["vaiThuNgan"] for n in r.json()["nhanVien"] if n["id"] in (4, 6)}
    assert vai == {4: "Phụ trách bàn", 6: "Thanh toán"}
    r = may.put(QLC_B, f"/nhan-vien/lich-ca/{lich['id']}/phan-ca", {"thayDoi": [
        {"nhanVienId": 5, "ngay": "2026-11-16", "caLamViecId": 2, "vaiThuNgan": "Phụ trách bàn"}]})
    assert r.status_code == 409 and "QT-BG-01" in r.json()["chiTiet"][0]["message"]
    assert may.post(QLC_B, f"/nhan-vien/lich-ca/{lich['id']}/trinh-duyet").status_code == 200
    r = may.post(CHU_QUAN, f"/nhan-vien/lich-ca/{lich['id']}/tra-lai", {"lyDo": "Thiếu phục vụ ca A thứ Hai"})
    assert r.json()["trangThai"] == "Nháp" and r.json()["traLai"]["lyDo"] == "Thiếu phục vụ ca A thứ Hai"
    may.post(QLC_B, f"/nhan-vien/lich-ca/{lich['id']}/trinh-duyet")
    r = may.post(CHU_QUAN, f"/nhan-vien/lich-ca/{lich['id']}/duyet").json()
    assert r["trangThai"] == "Đã duyệt" and r["canhBaoDuyet"] == ["Duyệt sau 20:00 thứ Sáu tuần trước"]
    assert may.sql("SELECT count(*) AS n FROM thong_bao WHERE loai = 'Lịch ca đã công bố'")[0]["n"] == 4   # Nam, Hằng, Ngân, Hoa


def test_dieu_chuyen(may):
    r = may.get(QLC_B, "/nhan-vien/dieu-chuyen/ca-hien-tai").json()
    assert r["ca"]["ma"] == "B" and {n["hoTen"] for n in r["nhanVien"]} >= {"Đặng Thu Hằng", "Trần Văn Nam"}
    r = may.post(QLC_B, "/nhan-vien/dieu-chuyen", {"phanCaId": 11, "vaiMoi": "Thanh toán", "lyDo": "Hoa nghỉ giữa ca"})
    assert r.status_code == 200, r.text
    hang = next(x for x in r.json()["daDieuChuyen"] if x["hoTen"] == "Đặng Thu Hằng")
    assert hang["vaiCu"] == "Phụ trách bàn" and len(r.json()["daDieuChuyen"]) == 2     # seed có điều chuyển của Trang
    assert may.sql("SELECT vai_thu_ngan FROM phan_ca WHERE id = 11")[0]["vai_thu_ngan"] == "Thanh toán"
    assert may.post(QLC_B, "/nhan-vien/dieu-chuyen", {"phanCaId": 8, "vaiMoi": "Thanh toán", "lyDo": "x"}).status_code == 422


def test_dong_quan(may):
    r = may.get(QLC_B, "/nhan-vien/dong-quan").json()
    assert r["trangThai"] == "Đang hiệu lực" and len(r["dong"]) == 4
    r = may.put(QLC_B, "/nhan-vien/dong-quan", {"ngayKd": "2026-11-14", "dong": [
        {"nhanVienId": 12, "viec": ["Hủy hàng tươi cuối ngày"]}]})
    assert r.status_code == 409
    # danh sách ngày 15/11 do quản lý ca B lập, 02:00 hôm sau tự khóa
    may.dat_gio("2026-11-15 23:00:00")
    may.vao_ca("2026-11-15")
    r = may.put(QLC_B, "/nhan-vien/dong-quan", {"ngayKd": "2026-11-15", "dong": [
        {"nhanVienId": 6, "viec": ["Thanh toán bàn cuối", "Chốt ca"]}, {"nhanVienId": 2, "viec": ["Duyệt và chốt báo cáo"]}]})
    assert r.status_code == 200, r.text
    assert r.json()["trangThai"] == "Đang hiệu lực" and len(r.json()["dong"]) == 2
    assert may.post("nv006", f"/nhan-vien/dong-quan/{r.json()['id']}/xong-viec",
                    {"nhanVienId": 6, "viec": "Chốt ca"}).status_code == 200
    may.dat_gio("2026-11-16 02:30:00")
    r = may.post(CHU_QUAN, "/he-thong/viec-tu-dong/nhan_vien.khoa_dong_quan/chay").json()
    assert r["ketQua"]["ngayKd"] == "2026-11-15" and r["soBanGhi"] == 1
    r = may.get(CHU_QUAN, "/nhan-vien/dong-quan", params={"ngayKd": "2026-11-15"}).json()
    assert r["trangThai"] == "Đã khóa" and r["thoiDiemKhoa"] == "2026-11-16 02:00:00"


def test_doi_ca(may):
    ds = may.get(NAM, "/nhan-vien/doi-ca/lua-chon", params={"phanCaXinId": 22}).json()["nguoiNhan"]
    ten = {x["nhanVien"]["hoTen"] for x in ds}
    assert "Hoàng Đức Long" in ten and "Nguyễn Thị Mai" not in ten          # Mai cùng ca B 15/11
    r = may.post(NAM, "/nhan-vien/doi-ca", {"phanCaXinId": 22, "nguoiNhanId": 9, "lyDo": "Có việc gia đình buổi tối"})
    assert r.status_code == 201, r.text
    p = r.json()
    assert p["soPhieu"] == "DOICA-20261115-01" and p["trangThai"] == "Chờ người nhận" and p["kiemTra"]["cungViTri"]
    assert may.post(MAI, f"/nhan-vien/doi-ca/{p['id']}/dong-y").status_code == 403
    assert may.post(LONG, f"/nhan-vien/doi-ca/{p['id']}/dong-y").json()["trangThai"] == "Chờ duyệt"
    r = may.post(QLC_B, f"/nhan-vien/doi-ca/{p['id']}/duyet")
    assert r.status_code == 200 and r.json()["trangThai"] == "Đã duyệt"
    assert may.sql("SELECT trang_thai FROM phan_ca WHERE id = 22")[0]["trang_thai"] == "Đã đổi"
    moi = may.sql("SELECT ca_lam_viec_id, khu_vuc_id FROM phan_ca WHERE nhan_vien_id = 9 AND ngay = '2026-11-15'"
                  " AND trang_thai = 'Hiệu lực'")
    assert moi == [{"ca_lam_viec_id": 2, "khu_vuc_id": 1}]


def test_cham_cong_va_cong_thuc(may):
    may.dat_gio("2026-11-15 16:12:00")
    assert may.post(PHUC_VU, "/nhan-vien/cham-cong", {"tenDangNhap": MAI, "maPin": "1", "kieu": "vao"}).status_code == 403
    r = may.post(MAY_CHAM_CONG, "/nhan-vien/cham-cong", {"tenDangNhap": MAI, "maPin": "123456", "kieu": "vao"})
    assert r.status_code == 200, r.text
    assert r.json()["diMuonPhut"] == 12 and "Đi muộn 12 phút" in r.json()["thongDiep"]
    assert may.post(MAY_CHAM_CONG, "/nhan-vien/cham-cong", {"tenDangNhap": MAI, "maPin": "123456", "kieu": "vao"}).status_code == 409
    may.dat_gio("2026-11-16 00:14:00")
    r = may.post(MAY_CHAM_CONG, "/nhan-vien/cham-cong", {"tenDangNhap": MAI, "maPin": "123456", "kieu": "ra"}).json()
    assert r["lamThemPhut"] == 14 and r["gioCongPhut"] == 468               # QT-NV-03: 16:12 → 24:00
    # công thức khớp dữ liệu mẫu: Nam 468 phút, Hoa (đóng quán xong 00:40) 520 phút
    from app.chung.ket_noi import mo_ket_noi
    from app.nhan_vien.dich_vu_cham_cong import tinh_cong
    conn = mo_ket_noi(may.duong_dan)
    for pc in (8, 12):
        tinh_cong(conn, pc)
    conn.close()
    cong = {r["phan_ca_id"]: r["gio_cong_phut"] for r in may.sql("SELECT phan_ca_id, gio_cong_phut FROM cham_cong"
                                                                 " WHERE phan_ca_id IN (8, 12)")}
    assert cong == {8: 468, 12: 520}


def test_bo_sung_va_lam_them(may):
    r = may.get(QLC_B, "/nhan-vien/cham-cong", params={"ngayKd": "2026-11-14"}).json()
    nam = next(d for d in r["duLieu"] if d["phanCaId"] == 8)
    assert nam["canXuLy"] == ["Làm thêm chờ xác nhận"]
    r = may.post(QLC_B, "/nhan-vien/cham-cong/8/lam-them", {"xacNhan": True, "ghiChu": "Ở lại dọn bàn"}).json()
    assert r["gioCongPhut"] == 482 and r["canXuLy"] == []
    assert may.post(QLC_B, "/nhan-vien/cham-cong/7/bo-sung", {"gioRa": "2026-11-14 23:58:00", "lyDo": "x"}).status_code == 422
    may.dat_gio("2026-11-14 23:59:00")                   # giờ bổ sung không được ở tương lai
    r = may.post(QLC_B, "/nhan-vien/cham-cong/7/bo-sung", {"gioRa": "2026-11-14 23:58:00", "lyDo": "Máy treo"})
    assert r.status_code == 200 and r.json()["veSomPhut"] == 2 and r.json()["laBoSung"]


def test_cua_toi_va_bang_cong(may):
    r = may.get(NAM, "/nhan-vien/cua-toi/tong-quan").json()
    assert r["caTiepTheo"]["ca"] == "B" and r["caTiepTheo"]["dangTrongCa"] and r["loiThang"]["diMuon"] == 1
    r = may.get(NAM, "/nhan-vien/cua-toi/loi", params={"thang": "2026-11"}).json()["duLieu"]
    assert r[0]["loai"] == "Đi muộn" and r[0]["anhHuong"] == "Trừ 12 phút công"
    bc = may.get(CHU_QUAN, "/nhan-vien/bang-cong", params={"thang": "2026-11"}).json()
    nam = next(d for d in bc["duLieu"] if d["nhanVien"]["id"] == 7)
    assert nam["diMuon"] == 1 and nam["tongGioCongPhut"] >= 468
    assert may.get(CHU_QUAN, "/nhan-vien/bang-cong", params={"thang": "2026-11", "dinhDang": "xlsx"}).status_code == 200


def test_dang_ky_ca(may):
    r = may.get(NAM, "/nhan-vien/dang-ky-ca/cua-toi").json()
    assert r["tuanBatDau"] == "2026-11-16" and r["trangThai"] == "Chưa lập"
    r = may.put(NAM, "/nhan-vien/dang-ky-ca/cua-toi", {"tuanBatDau": "2026-11-23", "ghiChu": "Muốn làm khu sân", "dong": [
        {"ngay": "2026-11-23", "caLamViecId": 2}, {"ngay": "2026-11-24", "caLamViecId": 2},
        {"ngay": "2026-11-26", "caLamViecId": 1, "ghiChu": "Ưu tiên B"}]}).json()
    assert r["tomTat"]["soCa"] == 3 and r["hanGui"] == "2026-11-19 00:00:00"
    r = may.post(NAM, "/nhan-vien/dang-ky-ca/cua-toi/gui", {"tuanBatDau": "2026-11-23"}).json()
    assert r["trangThai"] == "Đã gửi" and r["dungHan"] is True and r["canhBao"] == []
    assert may.put(NAM, "/nhan-vien/dang-ky-ca/cua-toi", {"tuanBatDau": "2026-11-23", "dong": []}).status_code == 409
    ds = may.get(QLC_B, "/nhan-vien/dang-ky-ca", params={"tuan": "2026-11-23"}).json()["duLieu"]
    assert len(ds) == 3 and all(d["dungHan"] for d in ds)
