"""Ca thử F1.3 Thực đơn (thiết kế backend 8)."""
from tests.conftest import BEP_TRUONG, CHU_QUAN, MAY_KHO, PHUC_VU, QLC_B


def test_nhom_mon(may):
    r = may.get(PHUC_VU, "/thuc-don/nhom-mon").json()
    assert r["tongSo"] == 9 and r["nhomHeThong"][0]["ten"] == "Bán chạy"
    moi = may.post(QLC_B, "/thuc-don/nhom-mon", {"ma": "HAI_SAN", "ten": "Hải sản", "loai": "Món ăn"})
    assert moi.status_code == 201 and moi.json()["thuTu"] == 10
    # nhóm còn món đang bán thì không ngừng dùng
    r = may.patch(CHU_QUAN, "/thuc-don/nhom-mon/1", {"dangDung": False})
    assert r.status_code == 409 and r.json()["ma"] == "VI_PHAM_QUY_TAC"
    assert may.post(PHUC_VU, "/thuc-don/nhom-mon", {"ma": "X", "ten": "X", "loai": "Khác"}).status_code == 403


def test_mon_va_quyen_an_ban_chay(may):
    r = may.get(PHUC_VU, "/thuc-don/mon", params={"tuKhoa": "ga rang"}).json()
    assert r["tongSo"] == 1 and r["duLieu"][0]["ma"] == "M021"
    assert r["duLieu"][0]["deXuatDangCho"]["phutDeXuat"] == 22
    assert may.patch(QLC_B, "/thuc-don/mon/4", {"anKhoiBanChay": True}).status_code == 403
    r = may.patch(CHU_QUAN, "/thuc-don/mon/4", {"anKhoiBanChay": True})
    assert r.status_code == 200 and r.json()["anKhoiBanChay"] is True
    # thời gian chuẩn không sửa qua PATCH
    assert may.patch(CHU_QUAN, "/thuc-don/mon/4", {"thoiGianChuanPhut": 30}).status_code == 422


def test_de_xuat_thoi_gian_chuan(may):
    # đã có đề xuất chờ (dữ liệu mẫu) → đề xuất thứ hai bị 409
    r = may.post(BEP_TRUONG, "/thuc-don/mon/4/de-xuat-thoi-gian", {"phutDeXuat": 25, "lyDo": "x"})
    assert r.status_code == 409
    assert may.post(QLC_B, "/thuc-don/de-xuat-thoi-gian/1/duyet").status_code == 403
    r = may.post(CHU_QUAN, "/thuc-don/de-xuat-thoi-gian/1/duyet")
    assert r.status_code == 200 and r.json()["trangThai"] == "Đã duyệt"
    assert may.sql("SELECT thoi_gian_chuan_phut FROM mon WHERE id = 4")[0]["thoi_gian_chuan_phut"] == 22
    # đề xuất mới rồi rút lại
    r = may.post(BEP_TRUONG, "/thuc-don/mon/2/de-xuat-thoi-gian", {"phutDeXuat": 12, "lyDo": "Rán hai lần"})
    assert r.status_code == 201
    r = may.post(BEP_TRUONG, f"/thuc-don/de-xuat-thoi-gian/{r.json()['id']}/rut-lai")
    assert r.json()["trangThai"] == "Đã rút"


def test_phieu_ban_hanh_gia(may):
    gia = lambda: may.sql("SELECT gia FROM v_gia_hien_hanh WHERE mon_id = 5")[0]["gia"]
    assert gia() == 150000
    r = may.post(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia",
                 {"hieuLucTu": "2026-11-17 06:00:00", "dong": [{"monId": 5, "gia": 165000}, {"monId": 7, "gia": 295000}]})
    assert r.status_code == 201, r.text
    p = r.json()
    assert p["soPhieu"] == "BHG-20261114-01" and p["dong"][0]["chenhLechPhanTram"] == 10.0
    assert may.post(CHU_QUAN, f"/thuc-don/phieu-ban-hanh-gia/{p['id']}/ban-hanh", {}).status_code == 422
    r = may.post(CHU_QUAN, f"/thuc-don/phieu-ban-hanh-gia/{p['id']}/ban-hanh", {"lyDo": "Giá mực nhập tăng"})
    assert r.status_code == 200 and r.json()["trangThai"] == "Đã ban hành"
    assert gia() == 150000                       # chưa tới mốc
    may.dat_gio("2026-11-17 07:00:00")
    assert gia() == 165000                       # qua mốc
    # phiếu đã ban hành không sửa, không xóa
    assert may.delete(CHU_QUAN, f"/thuc-don/phieu-ban-hanh-gia/{p['id']}").status_code == 409


def test_phieu_gia_loi_va_xoa_nhap(may):
    r = may.post(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia",
                 {"hieuLucTu": "2026-11-10 06:00:00", "dong": [{"monId": 5, "gia": 165500}]})
    assert r.status_code == 409 and len(r.json()["chiTiet"]) == 2
    r = may.post(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia", {"hieuLucTu": "2026-11-20 06:00:00",
                                                           "dong": [{"monId": 5, "gia": 160000}]})
    pid = r.json()["id"]
    assert may.delete(CHU_QUAN, f"/thuc-don/phieu-ban-hanh-gia/{pid}").status_code == 204
    assert may.get(CHU_QUAN, f"/thuc-don/phieu-ban-hanh-gia/{pid}").status_code == 404


def test_dinh_muc_ban_moi(may):
    # Lẩu thái hải sản: tôm 0,10 → 0,12 kg
    r = may.put(BEP_TRUONG, "/thuc-don/mon/7/dinh-muc/ban-moi", {"dong": [{"nguyenLieuId": 3, "luongDung": 0.12}]})
    assert r.status_code == 200, r.text
    b = r.json()["banMoi"]
    assert b["trangThai"] == "Nháp" and b["soBan"] == 2 and b["dong"][0]["luongBanTruoc"] == 0.1
    assert may.post(BEP_TRUONG, "/thuc-don/mon/7/dinh-muc/ban-moi/gui").status_code == 200
    # vật tư không vào định mức
    r = may.put(BEP_TRUONG, "/thuc-don/mon/1/dinh-muc/ban-moi", {"dong": [{"nguyenLieuId": 9, "luongDung": 1}]})
    assert r.status_code == 409
    assert may.post(BEP_TRUONG, "/thuc-don/mon/7/dinh-muc/ban-moi/duyet").status_code == 403
    r = may.post(CHU_QUAN, "/thuc-don/mon/7/dinh-muc/ban-moi/duyet")
    assert r.status_code == 200, r.text
    hl = r.json()["lichSu"][0]["hieuLucTu"]
    assert hl == "2026-11-15 06:00:00"
    cu = may.sql("SELECT hieu_luc_den FROM dinh_muc WHERE mon_id = 7 AND luong_dung = 0.1")
    assert cu[0]["hieu_luc_den"] == hl
    may.dat_gio("2026-11-15 07:00:00")
    assert may.sql("SELECT luong_dung FROM v_dinh_muc_hien_hanh WHERE mon_id = 7") == [{"luong_dung": 0.12}]


def test_tinh_trang_ban(may):
    r = may.get(MAY_KHO, "/thuc-don/tinh-trang-ban")
    assert r.status_code == 403
    r = may.get(QLC_B, "/thuc-don/tinh-trang-ban").json()
    muc = {m["ma"]: m for m in r["duLieu"]}
    assert muc["D031"]["soPhanConBan"] is None             # khăn lạnh không giới hạn tồn
    r = may.post(QLC_B, "/thuc-don/mon/2/tam-ngung", {"lyDo": "Bếp quá tải giờ cao điểm"})
    assert r.json()["lyDoTamNgung"] == "Quản lý ca tạm ngưng" and r.json()["duocMoBanLai"] is True
    r = may.post(QLC_B, "/thuc-don/mon/2/mo-ban-lai")
    assert r.json()["trangThai"] == "Đang bán"
    nk = may.sql("SELECT nguyen_nhan, nhan_vien_id FROM nhat_ky_trang_thai_mon WHERE mon_id = 2 ORDER BY id")
    assert [n["nguyen_nhan"] for n in nk] == ["Quản lý ca tạm ngưng", "Mở bán lại"] and nk[0]["nhan_vien_id"] == 2
    r = may.get(BEP_TRUONG, "/thuc-don/thuc-don-dang-ban").json()
    assert r["nhom"][0]["ten"] == "Món nhắm"
