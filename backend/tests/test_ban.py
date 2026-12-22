"""Ca thử F1.1 Bàn, đặt bàn, decor (thiết kế backend 17)."""
from tests.conftest import CHU_QUAN, QLC_B

TN_BAN = "may-thu-ngan@TB01#nv005"      # Đặng Thu Hằng, thu ngân phụ trách bàn ca B 14/11
TN_TT = "may-thu-ngan@TB09#nv006"       # Lê Thị Hoa, thu ngân thanh toán ca B
MAY_TN = "may-thu-ngan@TB01#nv005"


def test_so_do_va_xep_ban(may):
    kv = may.get(TN_BAN, "/khu-vuc").json()
    assert [k["ma"] for k in kv] == ["T1", "SAN", "T2"] and kv[0]["soBanTrong"] == kv[0]["soBan"]
    assert may.post(TN_TT, "/ban/B05/xep", {"soKhach": 4}).status_code == 403            # QT-BG-01: vai thanh toán
    assert may.post(TN_BAN, "/ban/P01/xep", {"soKhach": 8}).status_code == 403           # phòng VIP: quản lý ca
    r = may.post(MAY_TN, "/ban/B05/xep", {"soKhach": 10, "ghep": ["B06"]})
    assert r.status_code == 200, r.text
    b = r.json()
    assert b["trangThai"] == "Đang phục vụ" and b["order"]["banGhep"] == ["B06"] and b["canhBao"] == []
    assert may.get(TN_BAN, "/ban/B06").json()["trangThai"] == "Đang phục vụ"
    tb = may.sql("SELECT nhan_vien_id, noi_dung FROM thong_bao WHERE loai = 'Bàn mới' ORDER BY id DESC LIMIT 1")
    assert tb == [{"nhan_vien_id": 7, "noi_dung": "Bàn B05+B06, 10 khách"}]                # Nam phụ trách tầng 1
    assert may.post(TN_BAN, "/ban/B05/xep", {"soKhach": 2}).status_code == 409
    assert may.post(QLC_B, "/ban/P01/xep", {"soKhach": 8}).status_code == 200
    # chuyển B05 (đang ghép B06) sang B07: bỏ ghép, hai bàn cũ chờ dọn
    r = may.post(TN_BAN, "/ban/B05/chuyen", {"banDich": "B07"})
    assert r.status_code == 200 and r.json()["ma"] == "B07" and r.json()["order"]["banGhep"] == []
    trang = {x["ma"]: x["trangThai"] for x in may.get(TN_BAN, "/ban", params={"khuVuc": "T1"}).json()["duLieu"]}
    assert trang["B05"] == "Chờ dọn" and trang["B06"] == "Chờ dọn" and trang["B07"] == "Đang phục vụ"
    assert may.post("may-phuc-vu@TB02#nv007", "/ban/B05/don-xong").json()["trangThai"] == "Trống"


def test_dat_ban_thuong(may):
    r = may.post(TN_BAN, "/dat-ban", {"kenh": "Điện thoại", "tenKhach": "Anh Tùng", "sdtKhach": "0912000111",
                                      "soKhach": 4, "gioHen": "2026-11-14 21:00:00", "banId": 10})
    assert r.status_code == 201, r.text
    d = r.json()
    assert d["soPhieu"] == "DB-20261114-01" and d["ban"] == "B10" and d["chanDen"] == "2026-11-14 23:00:00"
    r = may.post(TN_BAN, "/dat-ban", {"kenh": "Zalo", "tenKhach": "Chị Lan", "sdtKhach": "0912000222", "soKhach": 2,
                                      "gioHen": "2026-11-14 22:30:00", "banId": 10})
    assert r.status_code == 409 and r.json()["quyTac"] == "QT-BG-02"                     # trùng khung 2 giờ
    # khách vãng lai vào B10 lúc 20:00: được xếp nhưng cảnh báo khách đặt 21:00
    r = may.post(TN_BAN, "/ban/B10/xep", {"soKhach": 2}).json()
    assert r["datCanChuyen"]["tenKhach"] == "Anh Tùng" and r["canhBao"]
    r = may.patch(TN_BAN, f"/dat-ban/{d['id']}", {"banId": 11})
    assert r.json()["ban"] == "B11"
    # tới 20:45 bàn B11 giữ cho khách, 21:20 quá giờ 15 phút thì nhả
    may.dat_gio("2026-11-14 20:45:00")
    r = may.post(CHU_QUAN, "/he-thong/viec-tu-dong/ban.dat_ban/chay").json()
    assert r["ketQua"]["giuBan"] == ["DB-20261114-01"]
    assert may.get(TN_BAN, "/ban/B11").json()["trangThai"] == "Đã đặt"
    assert may.post(TN_BAN, "/ban/B11/xep", {"soKhach": 2}).status_code == 409           # chỉ xếp đúng khách đặt
    may.dat_gio("2026-11-14 21:20:00")
    r = may.post(CHU_QUAN, "/he-thong/viec-tu-dong/ban.dat_ban/chay").json()
    assert r["ketQua"]["khongDen"] == ["DB-20261114-01"]
    assert may.get(TN_BAN, "/ban/B11").json()["trangThai"] == "Trống"
    # danh sách chờ
    r = may.post(TN_BAN, "/dat-ban", {"loai": "Danh sách chờ", "kenh": "Tại quầy", "tenKhach": "Nhóm 8", "soKhach": 8})
    assert r.status_code == 201 and r.json()["loaiBan"] == "Thường"


def test_dat_phong_vip_va_phu_kien(may):
    r = may.post(QLC_B, "/dat-phong", {"kenh": "Điện thoại", "tenKhach": "Chị Hương", "sdtKhach": "0988777666",
                                       "soKhach": 10, "gioHen": "2026-11-16 19:00:00", "banId": 29, "goiDecorId": 2,
                                       "dip": "Sinh nhật", "chuTheHien": "HAPPY BIRTHDAY", "mauChuDao": "hồng và trắng",
                                       "phuKien": [{"phuKienDecorId": 1, "soLuong": 1},
                                                   {"tenNgoaiBangGia": "Pháo giấy", "soLuong": 2}]})
    assert r.status_code == 201, r.text
    d = r.json()
    y = d["yeuCauDecor"]
    assert d["soPhieu"] == "DP-20261114-01" and d["chanTu"] == "2026-11-16 17:30:00"
    assert y["phiDecor"] == 900000 and y["tienCoc"] == 450000 and y["trangThai"] == "Chờ cọc"
    assert y["gioPhaiXong"] == "2026-11-16 18:30:00" and y["hanCoc"][:16] == "2026-11-15 20:00"   # đồng hồ chạy
    cho = may.get(CHU_QUAN, "/decor/phu-kien-cho-duyet").json()
    assert [c["ten"] for c in cho] == ["Pháo giấy"]
    assert may.post(CHU_QUAN, f"/decor/phu-kien-cho-duyet/{cho[0]['id']}/duyet", {"gia": 25000}).json() == []
    y = may.get(QLC_B, f"/yeu-cau-decor/{y['id']}").json()
    assert y["phiDecor"] == 950000 and y["tienCoc"] == 475000
    # trùng phòng P03 trong khung chuẩn bị decor → 2 giờ sau giờ hẹn
    r = may.post(QLC_B, "/dat-phong", {"kenh": "Zalo", "tenKhach": "Anh Bình", "sdtKhach": "0912000333", "soKhach": 6,
                                       "gioHen": "2026-11-16 18:00:00", "banId": 29})
    assert r.status_code == 409
    # quá hạn cọc: hệ thống hủy
    may.dat_gio("2026-11-15 20:01:00")
    may.vao_ca("2026-11-15")
    r = may.post(CHU_QUAN, "/he-thong/viec-tu-dong/ban.dat_ban/chay").json()
    assert r["ketQua"]["huyQuaHanCoc"] == [y["soPhieu"]]
    assert may.get(QLC_B, f"/dat-ban/{d['id']}").json()["benHuy"] == "Hệ thống"
