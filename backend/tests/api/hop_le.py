"""Bảng dữ liệu gửi lên hợp lệ của MỌI endpoint có thân request, và khuôn trường đọc từ OpenAPI.

Bảng THAN viết tay theo contract trong docs/design/thiet-ke-backend.md. Từ một thân hợp lệ, test_10 đổi từng trường một,
nên khi bị từ chối thì chắc chắn do đúng trường đó. test_10 cũng kiểm bảng này đủ mọi endpoint: thêm API mới mà quên khai báo
ở đây thì test fail.
"""
from __future__ import annotations

import copy
import re
from functools import lru_cache

from tests.api.tien_ich import (BEP_TRUONG, BIA, CHU_QUAN, MAT_KHAU_KHACH, MAY_BAR, MAY_BEP, MAY_CHAM_CONG, MAY_KHO, NAM, PHUC_VU, QLC_B,
                                TN_BAN, TN_TT)

KHACH = "KHACH"          # token khách, dựng trong test
CONG_KHAI = None
LY_DO = {"lyDo": "Lý do kiểm thử"}
SDT = "0912345678"
DN = {"ngayCanHang": "2026-11-21", "ghiChu": "x", "dong": [{"nguyenLieuId": 7, "soLuong": 3.5, "ghiChu": "x"}]}
PN = {"nhaCungCapId": 2, "phieuDeNghiNhapId": None, "soPhieuGiao": "G1", "ghiChu": "x",
      "dong": [{"nguyenLieuId": 1, "dvtNhap": "két", "soLuongGiao": 5, "soLuongTraLai": 0, "donGia": 300000, "maLo": "LO-THU-1",
                "hanSuDung": "2027-10-05", "ngaySanXuat": "2026-10-05", "ghiChu": "x", "lyDoTraLai": None}]}
PX_DONG = [{"nguyenLieuId": 1, "maLo": None, "soLuong": 3, "lyDo": "Vỡ", "soCanThucTe": None}]
GIA = {"hieuLucTu": "2026-11-17 06:00:00", "lyDo": "x", "ghiChu": "x", "dong": [{"monId": 4, "gia": 190000}]}
CT = {"ma": "KM-T1", "ten": "Khuyến mãi thử", "loaiGiam": "%", "mucGiam": 10, "giamToiDa": 50000, "hoaDonToiThieu": 0,
      "phamVi": "Theo món", "gioTu": "17:00", "gioDen": "19:00", "thuApDung": "2345678", "hieuLucTu": "2026-11-14 06:00:00",
      "hieuLucDen": "2026-11-30 23:59:59", "dangDung": True, "nhomMonIds": [], "monIds": [BIA]}
PT = {"ma": "PT-T1", "ten": "Phụ thu thử", "loai": "Phòng riêng", "cachTinh": "%", "giaTri": 5, "hieuLucTu": "2026-11-14",
      "hieuLucDen": "2026-12-31", "dangDung": True, "khuVucIds": [3]}
CS = {"soTienMoiDiem": 10000, "hanDiemThang": 12, "soThangXetHang": 12, "ngayXetHang": 1, "hieuLucTu": "2026-12-01",
      "nguong": [{"hangId": 1, "chiTieuToiThieu": 0, "mauVoucherLenHangId": None, "hienTrenHdDatBan": True},
                 {"hangId": 2, "chiTieuToiThieu": 5000000, "mauVoucherLenHangId": 3, "hienTrenHdDatBan": True},
                 {"hangId": 3, "chiTieuToiThieu": 15000000, "mauVoucherLenHangId": 4, "hienTrenHdDatBan": True}]}
MV = {"ma": "MV-T1", "ten": "Voucher thử", "loaiGiam": "Số tiền", "mucGiam": 50000, "giamToiDa": None, "hoaDonToiThieu": 200000,
      "phamVi": "Tất cả", "soNgayHieuLuc": 30, "nguon": "Đợt phát", "soDiemDoi": None, "dangDung": True}
DP = {"mauVoucherId": 5, "dkHangTuId": 1, "dkChiTieuTu": 0, "dkKhongGheTu": None, "hanDung": "2026-12-31", "loiNhan": "Mời khách quay lại"}
PTTT = {"ma": "MOMO", "ten": "Ví thử", "laTienMat": False, "batBuocMaGd": True, "nganHang": "Ngân hàng thử", "soTaiKhoan": "0000000001",
        "chuTaiKhoan": "QUAN THU", "mauNoiDungCk": "TT {so_hoa_don}", "hienTrenManTt": True, "dangDung": True}
GOI = {"ma": "GD-T1", "ten": "Gói thử", "noiDung": "x", "gia": 500000, "datTruocToiThieuGio": 12, "thoiGianChuanBiPhut": 60, "dangDung": True,
       "vatTu": [{"nguyenLieuId": 9, "soLuongMoiLan": 10}], "hangMuc": ["Treo chữ {chu}"]}
PK = {"ma": "PK-T1", "ten": "Phụ kiện thử", "gia": 50000, "donVi": "bộ", "nguyenLieuId": 9, "soLuongVatTu": 5, "dangDung": True}
DECOR = {"goiDecorId": 1, "dip": "Sinh nhật", "chuTheHien": "HAPPY", "mauChuDao": "Xanh",
         "phuKien": [{"phuKienDecorId": 1, "tenNgoaiBangGia": None, "soLuong": 1}]}
DC_DONG = [{"dongNhapId": 1, "dongXuatId": None, "soLuongSau": 1, "donGiaSau": None, "lyDo": "x"}]
HO_SO = {"ma": "NV-T01", "hoTen": "Người Thử", "ngaySinh": "2000-01-01", "sdt": "0911222333", "soCccd": "001200000001", "diaChi": "x",
         "viTriId": 4, "hinhThuc": "Chính thức", "ngayVaoLam": "2026-11-14"}

THAN: list[tuple[str, str, str | None, dict]] = [
    # F1.0
    ("POST", "/auth/dang-nhap", CONG_KHAI, {"tenDangNhap": "nv001", "matKhau": "sai-mat-khau-1"}),
    ("POST", "/auth/may", CONG_KHAI, {"may": "may-kho", "maDinhDanh": "DEV-LA", "matKhau": "sai-mat-khau-1", "nguoiTruc": None, "maPin": None}),
    ("POST", "/auth/may/nhan-may", "may-kho@TB07", {"tenDangNhap": "nv013", "maPin": "0000", "matKhau": None}),
    ("POST", "/auth/mo-khoa", PHUC_VU, {"maPin": "0000"}),
    ("POST", "/auth/doi-mat-khau", PHUC_VU, {"matKhauCu": "sai-mat-khau-1", "matKhauMoi": "moi2026abc"}),
    ("POST", "/auth/doi-pin", PHUC_VU, {"matKhau": "sai-mat-khau-1", "maPinMoi": "4321"}),
    ("POST", "/quan-tri/tai-khoan", CHU_QUAN,
     {"nhanVienId": 7, "tenDangNhap": "tk-thu", "matKhauTam": "tam2026abc", "maPinTam": "4321", "vaiTro": ["PHUC_VU"], "quyenBepTruong": False}),
    ("PUT", "/quan-tri/tai-khoan/{id_}/vai-tro", CHU_QUAN, {"vaiTro": ["PHUC_VU"], "quyenBepTruong": False}),
    ("POST", "/quan-tri/tai-khoan/{id_}/khoa", CHU_QUAN, LY_DO),
    ("POST", "/quan-tri/tai-khoan/{id_}/dat-lai", CHU_QUAN, {"matKhauMoi": "moi2026abc", "maPinMoi": "4321"}),
    ("PATCH", "/quan-tri/tai-khoan-may/{id_}", CHU_QUAN, {"phutTuKhoa": 5, "cachDoiNguoiTruc": "PIN cá nhân", "viTriNhanMay": [3]}),
    ("POST", "/quan-tri/thiet-bi", CHU_QUAN, {"ma": "TB-T1", "ten": "Máy thử", "maDinhDanh": "DEV-THU-1", "taiKhoanId": 101}),
    ("PATCH", "/quan-tri/thiet-bi/{id_}", CHU_QUAN, {"ten": "Máy thử", "maDinhDanh": "DEV-THU-2", "dangDung": True}),
    ("POST", "/quan-tri/khu-vuc", CHU_QUAN, {"ma": "T3", "ten": "Tầng 3", "loaiXep": "Thường", "laPhongRieng": False, "tienToMaBan": "C"}),
    ("PATCH", "/quan-tri/khu-vuc/{id_}", CHU_QUAN, {"ten": "Tầng một", "loaiXep": "Thường", "laPhongRieng": False, "dangDung": True}),
    ("POST", "/quan-tri/ban", CHU_QUAN, {"khuVucId": 1, "soCho": 4, "ma": None}),
    ("PATCH", "/quan-tri/ban/{id_}", CHU_QUAN, {"soCho": 4, "khuVucId": 1, "dangDung": True}),
    ("PUT", "/quan-tri/ban/{id_}/lien-ke", CHU_QUAN, {"banIds": [2]}),
    ("POST", "/quan-tri/ca-lam-viec", CHU_QUAN,
     {"ma": "C-T", "ten": "Ca thử", "gioBatDau": "08:00", "gioKetThuc": "12:00", "viTriId": 9, "coDsDongQuan": False}),
    ("PATCH", "/quan-tri/ca-lam-viec/{id_}", CHU_QUAN, {"ten": "Ca A", "gioBatDau": "10:00", "gioKetThuc": "16:00", "coDsDongQuan": False}),
    ("PUT", "/quan-tri/dinh-bien", CHU_QUAN, {"dong": [{"caLamViecId": 1, "viTriId": 4, "loaiNgay": "Thường", "soToiThieu": 2}]}),
    ("POST", "/quan-tri/phuong-thuc-tt", CHU_QUAN, PTTT),
    ("PATCH", "/quan-tri/phuong-thuc-tt/{id_}", CHU_QUAN, {**PTTT, "ma": "THE"}),
    ("PUT", "/quan-tri/tham-so", CHU_QUAN, {"dong": [{"ma": "PHUT_GIU_DAT_BAN", "giaTri": "20"}]}),
    ("PUT", "/quan-tri/tham-so/{ma}", CHU_QUAN, {"giaTri": "20"}),
    # F1.1
    ("POST", "/ban/{ma}/xep", TN_BAN, {"soKhach": 4, "nhanDatTruoc": False, "datBanId": None, "ghep": []}),
    ("POST", "/ban/yeu-cau-vip", TN_BAN, {"soKhach": 8, "ban": "P02"}),
    ("POST", "/ban/{ma}/chuyen", TN_BAN, {"banDich": "B07"}),
    ("POST", "/ban/{ma}/gop", TN_BAN, {"banDich": "B07", "cach": "Dồn sang"}),
    ("POST", "/ban/{ma}/tach", TN_BAN, {"banDich": "B07", "soKhach": 2, "dong": [{"dongOrderId": 1, "soLuong": 1}]}),
    ("POST", "/ban/{ma}/khach-di", NAM, LY_DO),
    ("POST", "/ban/{ma}/khach-bo-ve", NAM, LY_DO),
    ("POST", "/khach-bo-ve/{id_}/tu-choi", QLC_B, LY_DO),
    ("POST", "/dat-ban", TN_BAN, {"loai": "Đặt trước", "kenh": "Điện thoại", "tenKhach": "Chị Thử", "sdtKhach": SDT, "soKhach": 4,
                                  "gioHen": "2026-11-16 19:00:00", "banId": 7, "khuVucMongMuonId": None, "ghiChu": "x"}),
    ("PATCH", "/dat-ban/{id_}", TN_BAN, {"gioHen": "2026-11-21 20:00:00", "soKhach": 3, "banId": 20, "tenKhach": "Anh Thử", "sdtKhach": SDT,
                                         "ghiChu": "x"}),
    ("POST", "/dat-ban/{id_}/xac-nhan", QLC_B, {"banId": 27, "decor": {**DECOR, "ghiChuDecor": "x"}}),
    ("POST", "/dat-ban/{id_}/tu-choi", QLC_B, LY_DO),
    ("POST", "/dat-ban/{id_}/huy", QLC_B, {**LY_DO, "benHuy": "Khách"}),
    ("POST", "/dat-phong", QLC_B, {**DECOR, "ghiChuDecor": "x", "kenh": "Zalo", "tenKhach": "Chị Thử", "sdtKhach": SDT, "soKhach": 8,
                                   "gioHen": "2026-11-18 19:00:00", "banId": 27, "ghiChu": "x"}),
    ("PUT", "/yeu-cau-decor/{id_}", QLC_B, {"goiDecorId": 1, "dip": "x", "chuTheHien": "x", "mauChuDao": "x", "ghiChu": "x",
                                            "phuKienThem": [{"phuKienDecorId": 1, "tenNgoaiBangGia": None, "soLuong": 1}]}),
    ("POST", "/decor/phu-kien-cho-duyet/{id_}/duyet", CHU_QUAN, {"gia": 25000, "nguyenLieuId": 9, "soLuongVatTu": 2}),
    ("POST", "/decor/phu-kien-cho-duyet/{id_}/tu-choi", CHU_QUAN, LY_DO),
    ("PUT", "/decor/viec/{id_}/phan-cong", QLC_B, {"nhanVienIds": [7]}),
    ("POST", "/decor/viec/{id_}/tra-lai", QLC_B, LY_DO),
    ("POST", "/decor/hang-muc/{id_}", NAM, {"daXong": True}),
    ("POST", "/decor/goi", CHU_QUAN, GOI),
    ("PATCH", "/decor/goi/{id_}", CHU_QUAN, {**GOI, "ma": "GD01"}),
    ("POST", "/decor/phu-kien", CHU_QUAN, PK),
    ("PATCH", "/decor/phu-kien/{id_}", CHU_QUAN, {**PK, "ma": "PK01"}),
    # F1.2
    ("POST", "/order/{order_id}/gui-mon", NAM, {"dong": [{"monId": BIA, "soLuong": 2, "ghiChu": "ít đá"}]}),
    ("POST", "/order/dong/{dong_id}/huy", NAM, {"soLuong": 1, **LY_DO}),
    ("POST", "/order/dong/{dong_id}/de-nghi-huy", NAM, {"soLuong": 1, **LY_DO}),
    ("POST", "/order/dong/{dong_id}/khach-tra-mon", NAM, {"soLuong": 1, **LY_DO, "cachXuLy": "Làm lại"}),
    ("POST", "/order/dong/{dong_id}/tra-lai", NAM, {"soLuong": 1}),
    ("POST", "/order/dong/{dong_id}/tu-choi-qr", NAM, LY_DO),
    ("POST", "/huy-mon/{huy_id}/tu-choi", QLC_B, LY_DO),
    ("POST", "/bep/mon/{mon_id}/bao-het", MAY_BEP, LY_DO),
    # F1.3
    ("POST", "/thuc-don/nhom-mon", CHU_QUAN, {"ma": "NHOM-T", "ten": "Nhóm thử", "loai": "Khác", "thuTu": 10, "hienTrenApp": True}),
    ("PUT", "/thuc-don/nhom-mon/thu-tu", CHU_QUAN, {"thuTu": [{"id": i, "thuTu": i} for i in range(1, 10)]}),
    ("PATCH", "/thuc-don/nhom-mon/{nhom_id}", CHU_QUAN, {"ten": "Nhóm sửa", "loai": "Món ăn", "hienTrenApp": True, "dangDung": True}),
    ("POST", "/thuc-don/mon", CHU_QUAN, {"ma": "M-THU", "ten": "Món thử", "nhomMonId": 1, "donViBan": "đĩa", "noiCheBien": "Bếp",
                                         "thoiGianChuanPhut": 10, "coDinhMuc": True, "moTa": "x"}),
    ("PATCH", "/thuc-don/mon/{mon_id}", CHU_QUAN, {"ten": "Gà rang", "nhomMonId": 2, "donViBan": "đĩa", "noiCheBien": "Bếp", "moTa": "x",
                                                   "coDinhMuc": True, "anKhoiBanChay": False}),
    ("POST", "/thuc-don/mon/{mon_id}/ngung-kinh-doanh", CHU_QUAN, LY_DO),
    ("POST", "/thuc-don/mon/{mon_id}/de-xuat-thoi-gian", BEP_TRUONG, {"phutDeXuat": 22, **LY_DO}),
    ("POST", "/thuc-don/de-xuat-thoi-gian/{de_xuat_id}/tu-choi", CHU_QUAN, LY_DO),
    ("POST", "/thuc-don/phieu-ban-hanh-gia", CHU_QUAN, GIA),
    ("PUT", "/thuc-don/phieu-ban-hanh-gia/{phieu_id}", CHU_QUAN, GIA),
    ("POST", "/thuc-don/phieu-ban-hanh-gia/{phieu_id}/ban-hanh", CHU_QUAN, LY_DO),
    ("PUT", "/thuc-don/mon/{mon_id}/dinh-muc/ban-moi", BEP_TRUONG,
     {"hieuLucTu": "2026-11-16 06:00:00", "dong": [{"nguyenLieuId": 4, "luongDung": 0.12}], "duyetNgay": False}),
    ("POST", "/thuc-don/mon/{mon_id}/dinh-muc/ban-moi/tu-choi", CHU_QUAN, LY_DO),
    ("POST", "/thuc-don/mon/{mon_id}/tam-ngung", QLC_B, LY_DO),
    # F1.4
    ("POST", "/kho/nguyen-lieu", MAY_KHO, {"ma": "NL-T1", "ten": "Nguyên liệu thử", "loai": "Có hạn sử dụng", "dvtKho": "kg", "tonToiThieu": 1,
                                           "nguongCanHanNgay": 7, "kiemKeHangNgay": False, "quyDoi": [{"dvtNhap": "thùng", "heSo": 12}]}),
    ("PATCH", "/kho/nguyen-lieu/{nl_id}", MAY_KHO, {"ten": "Bia thử", "loai": "Có hạn sử dụng", "dvtKho": "chai", "tonToiThieu": 100,
                                                    "nguongCanHanNgay": 30, "kiemKeHangNgay": True, "dangDung": True,
                                                    "quyDoi": [{"dvtNhap": "két", "heSo": 24}]}),
    ("POST", "/kho/nha-cung-cap", MAY_KHO, {"ma": "NCC-T1", "ten": "Nhà cung cấp thử", "sdt": SDT, "diaChi": "x", "nguoiLienHe": "x",
                                            "ghiChu": "x", "matHang": [1]}),
    ("PATCH", "/kho/nha-cung-cap/{ncc_id}", MAY_KHO, {"ten": "Nhà cung cấp sửa", "sdt": SDT, "diaChi": "x", "nguoiLienHe": "x", "ghiChu": "x",
                                                      "matHang": [1]}),
    ("POST", "/kho/de-nghi-nhap", MAY_BEP, DN), ("PUT", "/kho/de-nghi-nhap/{dn_id}", BEP_TRUONG, DN),
    ("POST", "/kho/de-nghi-nhap/{dn_id}/huy", MAY_KHO, LY_DO),
    ("POST", "/kho/phieu-nhap", MAY_KHO, PN), ("PUT", "/kho/phieu-nhap/{phieu_id}", MAY_KHO, PN),
    ("POST", "/kho/phieu-nhap/{phieu_id}/xac-nhan-nhan", MAY_BAR, {"ketQua": "Đủ", "ghiChu": "x", "dongIds": None}),
    ("POST", "/kho/phieu-xuat", MAY_KHO, {"loai": "Hủy hàng hỏng", "lyDo": "x", "nhaCungCapId": None, "phieuNhapId": None, "gui": False,
                                          "dong": PX_DONG}),
    ("PUT", "/kho/phieu-xuat/{phieu_id}", MAY_KHO, {"lyDo": "x", "nhaCungCapId": None, "phieuNhapId": None, "dong": PX_DONG}),
    ("PATCH", "/kho/phieu-xuat/{phieu_id}/dong", QLC_B, {"dong": [{"id": 1, "nguyenLieuId": None, "soLuong": 1, "lyDoChenh": "x"}]}),
    ("POST", "/kho/phieu-xuat/{phieu_id}/gui", MAY_KHO, LY_DO), ("POST", "/kho/phieu-xuat/{phieu_id}/rut-lai", MAY_KHO, LY_DO),
    ("POST", "/kho/phieu-xuat/{phieu_id}/tra-lai", QLC_B, LY_DO), ("POST", "/kho/phieu-xuat/{phieu_id}/xac-nhan", QLC_B, LY_DO),
    ("POST", "/kho/phieu-xuat/{phieu_id}/huy", MAY_KHO, LY_DO),
    ("POST", "/kho/kiem-ke", QLC_B, {"loai": "Giữa ca", "ngayKd": "2026-11-14"}),
    ("PUT", "/kho/kiem-ke/{bb_id}/dong", QLC_B, {"dong": [{"nguyenLieuId": 1, "maLo": None, "soThucTe": 87, "lyDo": "x"}]}),
    ("POST", "/kho/kiem-ke/dong/{dong_id}/tu-choi", CHU_QUAN, LY_DO),
    ("POST", "/kho/phieu-dieu-chinh", MAY_KHO, {"loai": "Sửa phiếu nhập", "phieuNhapId": 1, "phieuXuatId": None, **LY_DO, "dong": DC_DONG}),
    ("PUT", "/kho/phieu-dieu-chinh/{pid}", MAY_KHO, {**LY_DO, "dong": DC_DONG}),
    # F1.5
    ("POST", "/order/{order_id}/hoa-don", TN_TT, {"maThanhVien": None, "sdt": None, "voucherId": None,
                                                  "tach": [[{"dongOrderId": 1, "soLuong": 1}]], "hoaDonId": None, "khachCuaHoaDonId": None}),
    ("POST", "/hoa-don/{h_id}/huy", TN_TT, LY_DO),
    ("POST", "/hoa-don/{h_id}/thanh-toan", TN_TT, {"phienBan": 1, "khoan": [{"phuongThucTtId": 1, "ma": None, "soTien": 180000,
                                                                             "tienKhachDua": 200000, "maGiaoDich": None}]}),
    ("POST", "/order/{order_id}/de-nghi-giam-gia", TN_TT, {"loaiGiam": "%", "mucGiam": 10, "nhomLyDo": "Phục vụ chậm", "lyDoChiTiet": "Ra trễ"}),
    ("POST", "/giam-gia/{id_}/tu-choi", QLC_B, LY_DO),
    ("POST", "/hoa-don/{h_id}/hoan-tien", TN_TT, {"phuongThucTtId": 1, **LY_DO, "maGiaoDich": None,
                                                  "dong": [{"dongHoaDonId": 1, "soLuong": 1, "soTien": 18000, "daPhucVu": True}]}),
    ("POST", "/hoan-tien/{id_}/chi", TN_TT, {"maGiaoDich": "FT1"}), ("POST", "/hoan-tien/{id_}/tu-choi", QLC_B, LY_DO),
    ("POST", "/yeu-cau-decor/{y_id}/thu-coc", TN_TT, {"phuongThucTtId": 1, "maGiaoDich": None}),
    ("POST", "/phieu-thu-coc/{t_id}/hoan-coc", TN_TT, {"phuongThucTtId": 1, "maGiaoDich": None}),
    ("POST", "/hoan-coc/{id_}/{hanh_dong}", QLC_B, {"maGiaoDich": None, "lyDo": "x"}),
    ("PUT", "/tien-dau-ca/{phan_ca_id}", QLC_B, {"soTien": 2000000}),
    ("POST", "/tien-dau-ca/{phan_ca_id}/xac-nhan", TN_TT, {"soTien": 2000000}),
    ("POST", "/chot-ca", TN_TT, {"soThucTe": {"TM": 2000000}, "lyDoChenhLech": "x"}),
    ("PUT", "/chot-ca/{id_}", TN_TT, {"soThucTe": {"TM": 2000000}, "lyDoChenhLech": "x"}),
    ("POST", "/chot-ca/{id_}/tra-lai", QLC_B, LY_DO),
    ("POST", "/chuong-trinh-giam-gia", CHU_QUAN, CT), ("PATCH", "/chuong-trinh-giam-gia/{id_}", CHU_QUAN, {**CT, "ma": "KM-11"}),
    ("POST", "/phu-thu", CHU_QUAN, PT), ("PATCH", "/phu-thu/{id_}", CHU_QUAN, {**PT, "ma": "PT01"}),
    ("PUT", "/ngay-le", CHU_QUAN, {"ngay": "2027-04-30", "ten": "30 tháng 4", "phuThuId": 2, "ghiDe": False}),
    # F1.6
    ("POST", "/nhan-vien/ho-so", CHU_QUAN, HO_SO),
    ("PATCH", "/nhan-vien/ho-so/{nv_id}", CHU_QUAN, {**{k: v for k, v in HO_SO.items() if k not in ("ma", "ngayVaoLam")}, "ngayNghiViec": None}),
    ("POST", "/nhan-vien/lich-ca", QLC_B, {"tuanBatDau": "2026-11-23", "chepTuTuan": "2026-11-09"}),
    ("PUT", "/nhan-vien/lich-ca/{lich_id}/phan-ca", QLC_B, {"thayDoi": [{"nhanVienId": 7, "ngay": "2026-11-23", "caLamViecId": 1, "viTriId": 4,
                                                                         "vaiThuNgan": None, "khuVucId": 1}]}),
    ("POST", "/nhan-vien/lich-ca/{lich_id}/trinh-duyet", QLC_B, LY_DO), ("POST", "/nhan-vien/lich-ca/{lich_id}/rut-lai", QLC_B, LY_DO),
    ("POST", "/nhan-vien/lich-ca/{lich_id}/duyet", CHU_QUAN, LY_DO), ("POST", "/nhan-vien/lich-ca/{lich_id}/tra-lai", CHU_QUAN, LY_DO),
    ("POST", "/nhan-vien/dieu-chuyen", QLC_B, {"phanCaId": 8, "vaiMoi": None, "khuVucMoiId": 2, **LY_DO}),
    ("PUT", "/nhan-vien/dong-quan", QLC_B, {"ngayKd": "2026-11-14", "dong": [{"nhanVienId": 6, "viec": ["Chốt ca"]}]}),
    ("POST", "/nhan-vien/dong-quan/{ds_id}/xong-viec", QLC_B, {"nhanVienId": 6, "viec": "Chốt ca"}),
    ("POST", "/nhan-vien/thay-ca", QLC_B, {"phanCaId": 22, "nguoiThayId": 9, **LY_DO}),
    ("POST", "/nhan-vien/doi-ca", PHUC_VU, {"phanCaXinId": 22, "nguoiNhanId": 9, "phanCaNhanId": None, **LY_DO, "gui": True}),
    *[("POST", f"/nhan-vien/doi-ca/{{pid}}/{v}", QLC_B if v in ("duyet", "tu-choi") else PHUC_VU, LY_DO)
      for v in ("gui", "rut-lai", "dong-y", "tu-choi-nhan", "duyet", "tu-choi")],
    ("POST", "/nhan-vien/cham-cong", MAY_CHAM_CONG, {"tenDangNhap": "nv010", "maPin": "0000", "kieu": "vao"}),
    ("POST", "/nhan-vien/cham-cong/{phan_ca_id}/bo-sung", QLC_B, {"gioVao": "2026-11-14 16:00:00", "gioRa": None, **LY_DO}),
    ("POST", "/nhan-vien/cham-cong/{phan_ca_id}/lam-them", QLC_B, {"xacNhan": True, "soPhut": 0, "ghiChu": "x"}),
    ("PUT", "/nhan-vien/dang-ky-ca/cua-toi", PHUC_VU, {"tuanBatDau": "2026-11-23", "ghiChu": "x",
                                                       "dong": [{"ngay": "2026-11-23", "caLamViecId": 2, "ghiChu": "x"}]}),
    ("POST", "/nhan-vien/dang-ky-ca/cua-toi/gui", PHUC_VU, {"tuanBatDau": "2026-11-23"}),
    # F1.7, hệ thống
    ("PUT", "/bao-cao/bao-cao-ngay/{ngay_kd}/ghi-chu", QLC_B, {"ghiChu": "x"}),
    ("POST", "/bao-cao/bao-cao-ngay/{ngay_kd}/chot", QLC_B, {"ghiChu": "x"}),
    ("POST", "/he-thong/viec-tu-dong/{ma}/chay", CHU_QUAN, {"ky": "2026-11-14", "chayLai": False}),
    # F1.8
    ("POST", "/app-khach/otp", CONG_KHAI, {"sdt": SDT, "mucDich": "Đăng ký", "datBanId": None}),
    ("POST", "/app-khach/dang-ky", CONG_KHAI, {"sdt": SDT, "maOtp": "000000", "matKhau": MAT_KHAU_KHACH, "hoTen": "Khách Thử",
                                               "ngaySinh": "2000-01-01", "dongYDieuKhoan": True}),
    ("POST", "/app-khach/dang-nhap", CONG_KHAI, {"sdt": SDT, "matKhau": MAT_KHAU_KHACH}),
    ("POST", "/app-khach/quen-mat-khau", CONG_KHAI, {"sdt": SDT, "maOtp": "000000", "matKhauMoi": MAT_KHAU_KHACH}),
    ("DELETE", "/app-khach/toi", KHACH, {"matKhau": "sai-mat-khau-1"}),
    ("POST", "/app-khach/dat-ban", CONG_KHAI, {"gioHen": "2026-11-16 19:00:00", "soKhach": 4, "khuVucMongMuonId": 1, "loaiBan": "Thường",
                                               "goiDecorId": None, "tenKhach": "Khách Thử", "sdtKhach": SDT, "ghiChu": "x"}),
    ("POST", "/app-khach/dat-ban/tra-cuu", CONG_KHAI, {"sdt": SDT, "maOtp": "000000"}),
    ("POST", "/app-khach/dat-ban/{dat_id}/huy", CONG_KHAI, {"sdt": SDT, "maOtp": "000000"}),
    ("POST", "/app-khach/ban/{ma_qr}/goi-mon", CONG_KHAI, {"soOrder": None, "dong": [{"monId": BIA, "soLuong": 1, "ghiChu": "x"}]}),
    ("POST", "/khach-hang/tao-nhanh", TN_TT, {"sdt": SDT}),
    ("POST", "/khach-hang/{kid}/khoa", CHU_QUAN, LY_DO),
    ("POST", "/chinh-sach-diem", CHU_QUAN, CS), ("PATCH", "/chinh-sach-diem/{id_}", CHU_QUAN, CS),
    ("POST", "/mau-voucher", CHU_QUAN, MV), ("PATCH", "/mau-voucher/{id_}", CHU_QUAN, {**MV, "ma": "MV05"}),
    ("POST", "/dot-phat", CHU_QUAN, DP), ("PATCH", "/dot-phat/{id_}", CHU_QUAN, DP),
    ("POST", "/dot-phat/{id_}/phat", CHU_QUAN, {"khachIds": [1]}),
]


# --------------------------------------------------------------------------------------------- khuôn từ OpenAPI
@lru_cache
def _dac_ta() -> dict:
    from app.main import tao_app
    return tao_app().openapi()


def _go(s: dict) -> dict:
    """Bỏ $ref và nhánh null của một khuôn."""
    if "$ref" in s:
        s = _dac_ta()["components"]["schemas"][s["$ref"].split("/")[-1]]
    if "anyOf" in s:
        con = [x for x in s["anyOf"] if x.get("type") != "null"]
        return {**_go(con[0]), "_null": len(con) < len(s["anyOf"])}
    return s


def endpoint_co_than() -> set[tuple[str, str]]:
    """Mọi endpoint nhận JSON."""
    return {(m.upper(), p.removeprefix("/api")) for p, ds in _dac_ta()["paths"].items() for m, d in ds.items()
            if "application/json" in d.get("requestBody", {}).get("content", {})}


def than_bat_buoc(m: str, p: str) -> bool:
    return bool(_dac_ta()["paths"]["/api" + p][m.lower()]["requestBody"].get("required"))


def cac_truong(m: str, p: str) -> list[tuple[tuple, dict, bool]]:
    """[(đường tới trường, khuôn, bắt buộc)], đi cả vào dòng con: ('dong', 0, 'soLuong')."""
    ra = []

    def di(s, duong):
        s = _go(s)
        for ten, con in s.get("properties", {}).items():
            g = _go(con)
            ra.append((duong + (ten,), g, ten in s.get("required", [])))
            if g.get("type") == "object":
                di(g, duong + (ten,))
            elif g.get("type") == "array":
                trong = _go(g["items"])
                if trong.get("type") == "array":                     # hóa đơn tách: danh sách của danh sách
                    di(trong["items"], duong + (ten, 0, 0))
                elif trong.get("type") == "object":
                    di(trong, duong + (ten, 0))

    di(_dac_ta()["paths"]["/api" + p][m.lower()]["requestBody"]["content"]["application/json"]["schema"], ())
    return ra


# --------------------------------------------------------------------------------------------- sửa một trường của thân
BO = object()


def sua(than: dict, duong: tuple, gia_tri) -> dict:
    """Bản sao của thân với một trường bị đổi (BO: bỏ hẳn trường đó)."""
    t = copy.deepcopy(than)
    x = t
    for k in duong[:-1]:
        x = x[k]
    if gia_tri is BO:
        x.pop(duong[-1], None)
    else:
        x[duong[-1]] = gia_tri
    return t


def duong_dan(p: str, **thay) -> str:
    """Thay tham số đường dẫn; tham số không nêu thì dùng giá trị có thật trong dữ liệu mẫu."""
    mac_dinh = {"ma": "B05", "ma_qr": "QR-LA", "ngay_kd": "2026-11-14", "ngay": "2026-09-02", "hanh_dong": "duyet"}
    if "/tham-so/" in p:
        mac_dinh["ma"] = "PHUT_GIU_DAT_BAN"
    if "/viec-tu-dong/" in p:
        mac_dinh["ma"] = "khach_hang.het_han"
    return re.sub(r"\{([^}]+)\}", lambda m: str(thay.get(m[1], mac_dinh.get(m[1], 1))), p)


def ten_truong(duong: tuple) -> str:
    return ".".join(str(x) for x in duong)
