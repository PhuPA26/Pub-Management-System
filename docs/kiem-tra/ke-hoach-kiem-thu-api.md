# Kế hoạch kiểm thử API backend

**Trạng thái:** đã duyệt và đã thực hiện ngày 22/12/2026. Kết quả nằm trong [báo cáo kiểm thử](bao-cao-kiem-thu-api.md). Các nghi vấn ở mục 4 viết trước khi chạy; chỗ nào khác báo cáo thì theo báo cáo.

## 1. Kết quả khảo sát

| Mục | Kết quả |
|---|---|
| Framework | FastAPI, pydantic v2. `app/main.py` tự nạp mọi `app/*/router.py`, tiền tố `/api`. |
| CSDL | SQLite, SQL viết tay. Nhiều quy tắc nằm trong trigger và CHECK của `db/schema.sql` và `backend/sql/bo-sung.sql`; `app/chung/loi.py` đổi lỗi SQLite sang mã HTTP. |
| Xác thực | Token tự ký HMAC-SHA256, hạn mặc định 12 giờ, đổi mật khẩu thì token cũ hết hiệu lực. Token nhân viên và token khách tách nhau. Mật khẩu và PIN băm PBKDF2. |
| Phân quyền | Ba lớp: vai trò cá nhân (chủ quán, quản lý ca, bếp trưởng), vai trò của người trực trên tài khoản máy và chỉ có hiệu lực trong ca, việc đóng quán được giao (hết hạn 02:00 hôm sau). |
| Lỗi | Thân `{message, ma, quyTac?, chiTiet?}`. 401 chưa hoặc sai đăng nhập, 403 thiếu quyền, 404 không có, 409 sai trạng thái, vi phạm quy tắc hoặc trùng, 422 input sai, 503 CSDL bận. |
| Thời gian | Đồng hồ giả lập, ngày kinh doanh từ 06:00 đến 05:59 hôm sau. |
| Test hiện có | 91 ca trong `backend/tests/`, chạy ngày 22/12/2026: 91 đạt, 62 giây. Chủ yếu là luồng đúng; thiếu 401, 403, giá trị biên, truy cập dữ liệu người khác và chạy đồng thời. |

## 2. Bảng endpoint

Tổng cộng 326 endpoint. Method, URL, quyền, input và mã thành công lấy trực tiếp từ các route của app.

- Dấu `*`: trường bắt buộc.
- Cột "Quyền" là lớp kiểm ở route. Một số endpoint còn kiểm thêm bên trong: loại bàn, khu vực, người lập phiếu, loại phiếu xuất.
- Cột "Lỗi cần kiểm" suy ra theo loại endpoint, là danh sách mã sẽ thử, không phải mã đã xác nhận. Mọi endpoint đều phải không bao giờ trả 500.

### 2.1 Hệ thống và thông báo: 7 endpoint

| Method | URL | Quyền | Input | Thành công | Lỗi cần kiểm |
|---|---|---|---|---|---|
| GET | `/api/he-thong/dong-ho` | **Công khai** | – | 200 | – |
| GET | `/api/he-thong/viec-tu-dong` | Chủ quán | – | 200 | 401, 403 |
| GET | `/api/he-thong/viec-tu-dong/{ma}/lan-chay` | Chủ quán | – | 200 | 401, 403, 404 |
| POST | `/api/he-thong/viec-tu-dong/{ma}/chay` | Chủ quán | (thân tùy chọn) {ky, chayLai} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/thong-bao` | Đã đăng nhập | ?chuaDoc ?trang ?soDong | 200 | 401, 403, 422 |
| POST | `/api/thong-bao/{id_}/da-doc` | Đã đăng nhập | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/thong-bao/da-doc-het` | Đã đăng nhập | – | 200 | 401, 403, 409 |

### 2.2 Đăng nhập và quản trị (F1.0): 39 endpoint

| Method | URL | Quyền | Input | Thành công | Lỗi cần kiểm |
|---|---|---|---|---|---|
| POST | `/api/auth/dang-nhap` | **Công khai** | {tenDangNhap*, matKhau*} | 200 | 401, 409, 422 |
| POST | `/api/auth/may` | **Công khai** | {may*, maDinhDanh*, matKhau*, nguoiTruc, maPin} | 200 | 401, 403, 409, 422 |
| GET | `/api/auth/toi` | Token nhân viên hoặc máy | – | 200 | 401 |
| GET | `/api/auth/may/co-the-truc` | Token nhân viên hoặc máy | – | 200 | 401 |
| POST | `/api/auth/may/nhan-may` | Token nhân viên hoặc máy | {tenDangNhap*, maPin, matKhau} | 200 | 401, 403, 409, 422 |
| POST | `/api/auth/may/giao-may` | Token nhân viên hoặc máy | – | 200 | 401, 409 |
| POST | `/api/auth/mo-khoa` | Token nhân viên hoặc máy | {maPin*} | 200 | 401, 409, 422 |
| POST | `/api/auth/doi-mat-khau` | Token nhân viên hoặc máy | {matKhauCu*, matKhauMoi*} | 200 | 401, 409, 422 |
| POST | `/api/auth/doi-pin` | Token nhân viên hoặc máy | {matKhau*, maPinMoi*} | 200 | 401, 409, 422 |
| POST | `/api/auth/dang-xuat` | Token nhân viên hoặc máy | – | 200 | 401, 409 |
| GET | `/api/quan-tri/tai-khoan` | Chủ quán | ?loai | 200 | 401, 403, 422 |
| GET | `/api/quan-tri/tai-khoan/{id_}` | Chủ quán | – | 200 | 401, 403, 404, 422 |
| POST | `/api/quan-tri/tai-khoan` | Chủ quán | {nhanVienId*, tenDangNhap, matKhauTam*, maPinTam, vaiTro*, quyenBepTruong} | 201 | 401, 403, 409, 422 |
| PUT | `/api/quan-tri/tai-khoan/{id_}/vai-tro` | Chủ quán | {vaiTro*, quyenBepTruong} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/quan-tri/tai-khoan/{id_}/khoa` | Chủ quán | (thân tùy chọn) {lyDo} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/quan-tri/tai-khoan/{id_}/mo-khoa` | Chủ quán | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/quan-tri/tai-khoan/{id_}/dat-lai` | Chủ quán | {matKhauMoi, maPinMoi} | 200 | 401, 403, 404, 409, 422 |
| PATCH | `/api/quan-tri/tai-khoan-may/{id_}` | Chủ quán | {phutTuKhoa, cachDoiNguoiTruc, viTriNhanMay} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/quan-tri/thiet-bi` | Chủ quán | {ma*, ten*, maDinhDanh*, taiKhoanId*} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/quan-tri/thiet-bi/{id_}` | Chủ quán | {ten, maDinhDanh, dangDung} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/quan-tri/khu-vuc` | Chủ quán | – | 200 | 401, 403 |
| POST | `/api/quan-tri/khu-vuc` | Chủ quán | {ma*, ten*, loaiXep*, laPhongRieng, tienToMaBan*} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/quan-tri/khu-vuc/{id_}` | Chủ quán | {ten, loaiXep, laPhongRieng, dangDung} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/quan-tri/ban` | Chủ quán | ?khu_vuc_id | 200 | 401, 403, 422 |
| POST | `/api/quan-tri/ban` | Chủ quán | {khuVucId*, soCho*, ma} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/quan-tri/ban/{id_}` | Chủ quán | {soCho, khuVucId, dangDung} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/quan-tri/ban/{id_}/doi-ma-qr` | Chủ quán | – | 200 | 401, 403, 404, 409, 422 |
| PUT | `/api/quan-tri/ban/{id_}/lien-ke` | Chủ quán | {banIds*} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/quan-tri/ca-lam-viec` | Chủ quán | – | 200 | 401, 403 |
| POST | `/api/quan-tri/ca-lam-viec` | Chủ quán | {ma*, ten*, gioBatDau*, gioKetThuc*, viTriId, coDsDongQuan} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/quan-tri/ca-lam-viec/{id_}` | Chủ quán | {ten, gioBatDau, gioKetThuc, coDsDongQuan} | 200 | 401, 403, 404, 409, 422 |
| PUT | `/api/quan-tri/dinh-bien` | Chủ quán | {dong*[caLamViecId*, viTriId*, loaiNgay*, soToiThieu*]} | 200 | 401, 403, 409, 422 |
| GET | `/api/quan-tri/phuong-thuc-tt` | Chủ quán | – | 200 | 401, 403 |
| POST | `/api/quan-tri/phuong-thuc-tt` | Chủ quán | {ma, ten, laTienMat, batBuocMaGd, nganHang, soTaiKhoan, chuTaiKhoan, mauNoiDungCk, hienTrenManTt, dangDung} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/quan-tri/phuong-thuc-tt/{id_}` | Chủ quán | {ma, ten, laTienMat, batBuocMaGd, nganHang, soTaiKhoan, chuTaiKhoan, mauNoiDungCk, hienTrenManTt, dangDung} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/quan-tri/tham-so/nhat-ky` | Chủ quán | – | 200 | 401, 403 |
| PUT | `/api/quan-tri/tham-so` | Chủ quán | {dong*[giaTri*, ma*]} | 200 | 401, 403, 409, 422 |
| GET | `/api/quan-tri/tham-so` | Chủ quán | – | 200 | 401, 403 |
| PUT | `/api/quan-tri/tham-so/{ma}` | Chủ quán | {giaTri*} | 200 | 401, 403, 404, 409, 422 |

### 2.3 Bàn, đặt bàn, decor (F1.1): 42 endpoint

| Method | URL | Quyền | Input | Thành công | Lỗi cần kiểm |
|---|---|---|---|---|---|
| GET | `/api/khu-vuc` | Đã đăng nhập | – | 200 | 401, 403 |
| GET | `/api/ban` | Nhân viên (tài khoản cá nhân), Thu ngân, Phục vụ, Người đóng quán được giao “Thanh toán bàn cuối”, Người đóng quán được giao “Chốt ca” | ?khuVuc ?soKhach ?trangThai | 200 | 401, 403, 422 |
| GET | `/api/ban/{ma}` | Nhân viên (tài khoản cá nhân), Thu ngân, Phục vụ, Người đóng quán được giao “Thanh toán bàn cuối”, Người đóng quán được giao “Chốt ca” | – | 200 | 401, 403, 404 |
| POST | `/api/ban/{ma}/xep` | Thu ngân phụ trách bàn, Quản lý ca | {soKhach*, nhanDatTruoc, datBanId, ghep} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/ban/yeu-cau-vip` | Thu ngân phụ trách bàn | {soKhach*, ban} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/ban/{ma}/chuyen` | Thu ngân phụ trách bàn, Quản lý ca | {banDich*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/ban/{ma}/gop` | Thu ngân phụ trách bàn, Quản lý ca | {banDich*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/ban/{ma}/tach` | Thu ngân phụ trách bàn, Quản lý ca | {banDich*, soKhach*, dong*[dongOrderId*, soLuong*]} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/ban/{ma}/don-xong` | Phục vụ, Thu ngân phụ trách bàn, Quản lý ca | – | 200 | 401, 403, 404, 409 |
| POST | `/api/ban/{ma}/yeu-cau-thanh-toan` | Phục vụ, Quản lý ca | – | 200 | 401, 403, 404, 409 |
| GET | `/api/dat-ban` | Thu ngân phụ trách bàn, Thu ngân, Quản lý ca, Chủ quán | ?ngay ?trangThai ?loaiBan ?loai ?tuNgay | 200 | 401, 403, 422 |
| GET | `/api/dat-ban/{id_}` | Thu ngân phụ trách bàn, Thu ngân, Quản lý ca, Chủ quán | – | 200 | 401, 403, 404, 422 |
| POST | `/api/dat-ban` | Thu ngân phụ trách bàn | {loai, kenh*, tenKhach, sdtKhach, soKhach*, gioHen, banId, khuVucMongMuonId, ghiChu} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/dat-ban/{id_}` | Thu ngân phụ trách bàn, Quản lý ca | {gioHen, soKhach, banId, tenKhach, sdtKhach, ghiChu} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/dat-ban/{id_}/xac-nhan` | Thu ngân phụ trách bàn, Quản lý ca | {banId*, decor[goiDecorId, dip, chuTheHien, mauChuDao, ghiChuDecor, phuKien]} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/dat-ban/{id_}/tu-choi` | Thu ngân phụ trách bàn, Quản lý ca | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/dat-ban/{id_}/huy` | Thu ngân phụ trách bàn, Quản lý ca | {lyDo*, benHuy} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/dat-ban/{id_}/khong-den` | Thu ngân phụ trách bàn, Quản lý ca | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/dat-phong` | Quản lý ca | {goiDecorId, dip, chuTheHien, mauChuDao, ghiChuDecor, phuKien[phuKienDecorId, tenNgoaiBangGia, soLuong], kenh*, tenKhach*, sdtKhach*, soKhach*, gioHen*, banId*, ghiChu} | 201 | 401, 403, 409, 422 |
| GET | `/api/yeu-cau-decor/{id_}` | Thu ngân phụ trách bàn, Thu ngân, Quản lý ca, Chủ quán | – | 200 | 401, 403, 404, 422 |
| PUT | `/api/yeu-cau-decor/{id_}` | Quản lý ca | {goiDecorId, dip, chuTheHien, mauChuDao, ghiChu, phuKienThem[phuKienDecorId, tenNgoaiBangGia, soLuong]} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/decor/phu-kien-cho-duyet` | Chủ quán | – | 200 | 401, 403 |
| POST | `/api/decor/phu-kien-cho-duyet/{id_}/duyet` | Chủ quán | {gia*, nguyenLieuId, soLuongVatTu} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/decor/phu-kien-cho-duyet/{id_}/tu-choi` | Chủ quán | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/decor/lich` | Quản lý ca, Chủ quán | ?ngay | 200 | 401, 403, 422 |
| GET | `/api/decor/viec/{id_}` | Quản lý ca, Chủ quán, Phục vụ | – | 200 | 401, 403, 404, 422 |
| PUT | `/api/decor/viec/{id_}/phan-cong` | Quản lý ca | {nhanVienIds*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/decor/viec/{id_}/hoan-tat` | Quản lý ca | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/decor/viec/{id_}/tra-lai` | Quản lý ca | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/decor/phuc-vu` | Quản lý ca, Chủ quán | ?ngay | 200 | 401, 403, 422 |
| GET | `/api/decor/viec-cua-toi` | Phục vụ, Quản lý ca | – | 200 | 401, 403 |
| POST | `/api/decor/viec/{id_}/bat-dau` | Phục vụ, Quản lý ca | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/decor/hang-muc/{id_}` | Phục vụ, Quản lý ca | (thân tùy chọn) {daXong} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/decor/viec/{id_}/anh` | Phục vụ, Quản lý ca | {tep*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/decor/viec/{id_}/bao-xong` | Phục vụ, Quản lý ca | – | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/tep/anh/decor/{ten}` | **Công khai** | – | 200 | 404 |
| GET | `/api/decor/goi` | Nhân viên (tài khoản cá nhân) | – | 200 | 401, 403 |
| POST | `/api/decor/goi` | Chủ quán | {ma, ten, noiDung, gia, datTruocToiThieuGio, thoiGianChuanBiPhut, dangDung, vatTu[nguyenLieuId*, soLuongMoiLan*], hangMuc} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/decor/goi/{id_}` | Chủ quán | {ma, ten, noiDung, gia, datTruocToiThieuGio, thoiGianChuanBiPhut, dangDung, vatTu[nguyenLieuId*, soLuongMoiLan*], hangMuc} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/decor/phu-kien` | Nhân viên (tài khoản cá nhân) | – | 200 | 401, 403 |
| POST | `/api/decor/phu-kien` | Chủ quán | {ma, ten, gia, donVi, nguyenLieuId, soLuongVatTu, dangDung} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/decor/phu-kien/{id_}` | Chủ quán | {ma, ten, gia, donVi, nguyenLieuId, soLuongVatTu, dangDung} | 200 | 401, 403, 404, 409, 422 |

### 2.4 Gọi món, bếp và bar (F1.2): 20 endpoint

| Method | URL | Quyền | Input | Thành công | Lỗi cần kiểm |
|---|---|---|---|---|---|
| GET | `/api/phuc-vu/ban-cua-toi` | Phục vụ, Quản lý ca | – | 200 | 401, 403 |
| GET | `/api/goi-mon/thuc-don` | Phục vụ, Quản lý ca, Chủ quán | – | 200 | 401, 403 |
| GET | `/api/ban/{ma}/order` | Phục vụ, Thu ngân, Quản lý ca, Chủ quán | – | 200 | 401, 403, 404 |
| GET | `/api/order/{order_id}` | Phục vụ, Thu ngân, Quản lý ca, Chủ quán | – | 200 | 401, 403, 404, 422 |
| POST | `/api/order/{order_id}/gui-mon` | Phục vụ, Quản lý ca | {dong*[monId*, soLuong*, ghiChu]} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/order/dong/{dong_id}/huy` | Phục vụ, Quản lý ca | {soLuong*, lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/order/dong/{dong_id}/de-nghi-huy` | Phục vụ, Quản lý ca | {soLuong*, lyDo*} | 201 | 401, 403, 404, 409, 422 |
| POST | `/api/order/dong/{dong_id}/tra-lai` | Phục vụ, Quản lý ca | {soLuong*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/order/dong/{dong_id}/xac-nhan-qr` | Phục vụ, Quản lý ca | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/order/dong/{dong_id}/tu-choi-qr` | Phục vụ, Quản lý ca | (thân tùy chọn) {lyDo} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/order/dong/{dong_id}/da-phuc-vu` | Phục vụ, Quản lý ca | – | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/huy-mon/cho-duyet` | Quản lý ca | – | 200 | 401, 403 |
| POST | `/api/huy-mon/{huy_id}/duyet` | Quản lý ca | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/huy-mon/{huy_id}/tu-choi` | Quản lý ca | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/bep/phieu` | Bếp/bar trực máy, Máy bếp, Máy bar | ?tram | 200 | 401, 403, 422 |
| POST | `/api/bep/dong/{dong_id}/bat-dau` | Bếp/bar trực máy, Máy bếp, Máy bar | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/bep/dong/{dong_id}/xong` | Bếp/bar trực máy, Máy bếp, Máy bar | – | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/ra-mon/theo-doi` | Quản lý ca | – | 200 | 401, 403 |
| POST | `/api/bep/mon/{mon_id}/bao-het` | Bếp/bar trực máy, Máy bếp, Máy bar | (thân tùy chọn) {lyDo} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/bep/mon/{mon_id}/mo-ban-lai` | Bếp/bar trực máy, Máy bếp, Máy bar | – | 200 | 401, 403, 404, 409, 422 |

### 2.5 Thực đơn và định mức (F1.3): 34 endpoint

| Method | URL | Quyền | Input | Thành công | Lỗi cần kiểm |
|---|---|---|---|---|---|
| GET | `/api/thuc-don/nhom-mon` | Nhân viên (tài khoản cá nhân) | ?dangDung | 200 | 401, 403, 422 |
| POST | `/api/thuc-don/nhom-mon` | Chủ quán, Quản lý ca | {ma*, ten*, loai*, thuTu, hienTrenApp} | 201 | 401, 403, 409, 422 |
| PUT | `/api/thuc-don/nhom-mon/thu-tu` | Chủ quán, Quản lý ca | {thuTu*[id*, thuTu*]} | 200 | 401, 403, 409, 422 |
| PATCH | `/api/thuc-don/nhom-mon/{nhom_id}` | Chủ quán, Quản lý ca | {ten, loai, hienTrenApp, dangDung} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/thuc-don/mon` | Nhân viên (tài khoản cá nhân) | ?nhomMonId ?trangThai ?noiCheBien ?coDeXuatCho ?tuKhoa ?trang ?soDong | 200 | 401, 403, 422 |
| GET | `/api/thuc-don/mon/{mon_id}` | Nhân viên (tài khoản cá nhân) | – | 200 | 401, 403, 404, 422 |
| POST | `/api/thuc-don/mon` | Chủ quán, Quản lý ca | {ma*, ten*, nhomMonId*, donViBan*, noiCheBien*, thoiGianChuanPhut*, coDinhMuc, moTa} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/thuc-don/mon/{mon_id}` | Chủ quán, Quản lý ca | {ten, nhomMonId, donViBan, noiCheBien, moTa, coDinhMuc, anKhoiBanChay} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/thuc-don/mon/{mon_id}/anh` | Chủ quán, Quản lý ca | {tep*} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/tep/anh/{ten_tep}` | **Công khai** | – | 200 | 404 |
| POST | `/api/thuc-don/mon/{mon_id}/ngung-kinh-doanh` | Chủ quán | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/thuc-don/mon/{mon_id}/kinh-doanh-lai` | Chủ quán | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/thuc-don/mon/{mon_id}/de-xuat-thoi-gian` | Bếp trưởng | {phutDeXuat*, lyDo*} | 201 | 401, 403, 404, 409, 422 |
| POST | `/api/thuc-don/de-xuat-thoi-gian/{de_xuat_id}/rut-lai` | Bếp trưởng | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/thuc-don/de-xuat-thoi-gian/{de_xuat_id}/duyet` | Chủ quán | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/thuc-don/de-xuat-thoi-gian/{de_xuat_id}/tu-choi` | Chủ quán | (thân tùy chọn) {lyDo} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/thuc-don/phieu-ban-hanh-gia` | Chủ quán, Quản lý ca | ?trangThai ?trang ?soDong | 200 | 401, 403, 422 |
| GET | `/api/thuc-don/phieu-ban-hanh-gia/{phieu_id}` | Chủ quán, Quản lý ca | – | 200 | 401, 403, 404, 422 |
| POST | `/api/thuc-don/phieu-ban-hanh-gia` | Chủ quán | {hieuLucTu*, lyDo, ghiChu, dong*[monId*, gia*]} | 201 | 401, 403, 409, 422 |
| PUT | `/api/thuc-don/phieu-ban-hanh-gia/{phieu_id}` | Chủ quán | {hieuLucTu*, lyDo, ghiChu, dong*[monId*, gia*]} | 200 | 401, 403, 404, 409, 422 |
| DELETE | `/api/thuc-don/phieu-ban-hanh-gia/{phieu_id}` | Chủ quán | – | 204 | 401, 403, 404, 409, 422 |
| POST | `/api/thuc-don/phieu-ban-hanh-gia/{phieu_id}/ban-hanh` | Chủ quán | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/thuc-don/dinh-muc` | Chủ quán, Quản lý ca, Bếp trưởng, Máy kho | ?loc ?tuKhoa | 200 | 401, 403, 422 |
| GET | `/api/thuc-don/mon/{mon_id}/dinh-muc` | Chủ quán, Quản lý ca, Bếp trưởng, Máy kho | – | 200 | 401, 403, 404, 422 |
| PUT | `/api/thuc-don/mon/{mon_id}/dinh-muc/ban-moi` | Bếp trưởng, Chủ quán | {hieuLucTu, dong*[nguyenLieuId*, luongDung*], duyetNgay} | 200 | 401, 403, 404, 409, 422 |
| DELETE | `/api/thuc-don/mon/{mon_id}/dinh-muc/ban-moi` | Bếp trưởng, Chủ quán | – | 204 | 401, 403, 404, 409, 422 |
| POST | `/api/thuc-don/mon/{mon_id}/dinh-muc/ban-moi/gui` | Bếp trưởng | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/thuc-don/mon/{mon_id}/dinh-muc/ban-moi/rut-lai` | Bếp trưởng | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/thuc-don/mon/{mon_id}/dinh-muc/ban-moi/duyet` | Chủ quán | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/thuc-don/mon/{mon_id}/dinh-muc/ban-moi/tu-choi` | Chủ quán | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/thuc-don/tinh-trang-ban` | Quản lý ca, Bếp trưởng, Chủ quán, Máy bếp, Máy bar | ?noiCheBien ?trangThai ?tuKhoa | 200 | 401, 403, 422 |
| POST | `/api/thuc-don/mon/{mon_id}/tam-ngung` | Quản lý ca, Bếp trưởng | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/thuc-don/mon/{mon_id}/mo-ban-lai` | Quản lý ca, Bếp trưởng | – | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/thuc-don/thuc-don-dang-ban` | Quản lý ca, Bếp trưởng, Chủ quán | – | 200 | 401, 403 |

### 2.6 Kho (F1.4): 54 endpoint

| Method | URL | Quyền | Input | Thành công | Lỗi cần kiểm |
|---|---|---|---|---|---|
| GET | `/api/kho/nguyen-lieu` | Nhân viên (tài khoản cá nhân), Máy kho, Máy bếp, Máy bar | ?loai ?dangDung ?tuKhoa ?trang ?soDong | 200 | 401, 403, 422 |
| GET | `/api/kho/nguyen-lieu/{nl_id}` | Nhân viên (tài khoản cá nhân), Máy kho, Máy bếp, Máy bar | – | 200 | 401, 403, 404, 422 |
| POST | `/api/kho/nguyen-lieu` | Máy kho | {ma*, ten*, loai*, dvtKho*, tonToiThieu, nguongCanHanNgay, kiemKeHangNgay, quyDoi[dvtNhap*, heSo*]} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/kho/nguyen-lieu/{nl_id}` | Máy kho | {ten, loai, dvtKho, tonToiThieu, nguongCanHanNgay, kiemKeHangNgay, dangDung, quyDoi[dvtNhap*, heSo*]} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/kho/nha-cung-cap` | Máy kho, Quản lý ca, Chủ quán | ?dangDung ?tuKhoa ?trang ?soDong | 200 | 401, 403, 422 |
| GET | `/api/kho/nha-cung-cap/{ncc_id}` | Máy kho, Quản lý ca, Chủ quán | – | 200 | 401, 403, 404, 422 |
| POST | `/api/kho/nha-cung-cap` | Máy kho | {ma*, ten*, sdt, diaChi, nguoiLienHe, ghiChu, matHang} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/kho/nha-cung-cap/{ncc_id}` | Máy kho | {ten, sdt, diaChi, nguoiLienHe, ghiChu, matHang} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/nha-cung-cap/{ncc_id}/ngung-giao-dich` | Máy kho | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/nha-cung-cap/{ncc_id}/giao-dich-lai` | Máy kho | – | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/kho/de-nghi-nhap` | Máy kho, Máy bếp, Máy bar, Bếp trưởng, Quản lý ca | ?trangThai ?cuaToi ?trang ?soDong | 200 | 401, 403, 422 |
| GET | `/api/kho/de-nghi-nhap/{dn_id}` | Máy kho, Máy bếp, Máy bar, Bếp trưởng, Quản lý ca | – | 200 | 401, 403, 404, 422 |
| POST | `/api/kho/de-nghi-nhap` | Máy bếp, Máy bar, Bếp trưởng, Máy kho | {ngayCanHang*, ghiChu, dong*[nguyenLieuId*, soLuong*, ghiChu]} | 201 | 401, 403, 409, 422 |
| PUT | `/api/kho/de-nghi-nhap/{dn_id}` | Máy bếp, Máy bar, Bếp trưởng, Máy kho | {ngayCanHang*, ghiChu, dong*[nguyenLieuId*, soLuong*, ghiChu]} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/de-nghi-nhap/{dn_id}/rut-lai` | Máy bếp, Máy bar, Bếp trưởng, Máy kho | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/de-nghi-nhap/{dn_id}/huy` | Máy kho | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/de-nghi-nhap/{dn_id}/da-dat-hang` | Máy kho | – | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/kho/phieu-nhap` | Máy kho, Máy bếp, Máy bar, Quản lý ca, Chủ quán | ?ngayKd ?trangThai ?nhaCungCapId ?choNhanHang ?trang ?soDong | 200 | 401, 403, 422 |
| GET | `/api/kho/phieu-nhap/{phieu_id}` | Máy kho, Máy bếp, Máy bar, Quản lý ca, Chủ quán | – | 200 | 401, 403, 404, 422 |
| POST | `/api/kho/phieu-nhap` | Máy kho | {nhaCungCapId*, phieuDeNghiNhapId, soPhieuGiao, ghiChu, dong*[id, nguyenLieuId*, dvtNhap*, soLuongGiao*, soLuongTraLai, donGia*, maLo, hanSuDung, ngaySanXuat, ghiChu]} | 201 | 401, 403, 409, 422 |
| PUT | `/api/kho/phieu-nhap/{phieu_id}` | Máy kho | {nhaCungCapId*, phieuDeNghiNhapId, soPhieuGiao, ghiChu, dong*[id, nguyenLieuId*, dvtNhap*, soLuongGiao*, soLuongTraLai, donGia*, maLo, hanSuDung, ngaySanXuat, ghiChu]} | 200 | 401, 403, 404, 409, 422 |
| DELETE | `/api/kho/phieu-nhap/{phieu_id}` | Máy kho | – | 204 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/phieu-nhap/{phieu_id}/nhap-kho` | Máy kho | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/phieu-nhap/{phieu_id}/xac-nhan-nhan` | Máy bếp, Máy bar | {ketQua*, ghiChu, dongIds} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/kho/phieu-xuat` | Máy kho, Quản lý ca, Chủ quán, Bếp trưởng, Người đóng quán được giao “Hủy hàng tươi cuối ngày”, Người đóng quán được giao “Duyệt và chốt báo cáo” | ?loai ?trangThai ?ngayKd ?choToiXacNhan ?trang ?soDong | 200 | 401, 403, 422 |
| GET | `/api/kho/phieu-xuat/goi-y` | Máy kho, Quản lý ca, Chủ quán, Bếp trưởng, Người đóng quán được giao “Hủy hàng tươi cuối ngày”, Người đóng quán được giao “Duyệt và chốt báo cáo” | ?loai* ?ngayKd ?nguyenLieuId ?soLuong | 200 | 401, 403, 422 |
| GET | `/api/kho/phieu-xuat/{phieu_id}` | Máy kho, Quản lý ca, Chủ quán, Bếp trưởng, Người đóng quán được giao “Hủy hàng tươi cuối ngày”, Người đóng quán được giao “Duyệt và chốt báo cáo” | – | 200 | 401, 403, 404, 422 |
| POST | `/api/kho/phieu-xuat` | Đã đăng nhập | {loai*, lyDo, nhaCungCapId, phieuNhapId, gui, dong*[nguyenLieuId*, maLo, soLuong, lyDo, soCanThucTe]} | 201 | 401, 403, 409, 422 |
| PUT | `/api/kho/phieu-xuat/{phieu_id}` | Đã đăng nhập | {lyDo, nhaCungCapId, phieuNhapId, dong*[nguyenLieuId*, maLo, soLuong, lyDo, soCanThucTe]} | 200 | 401, 403, 404, 409, 422 |
| PATCH | `/api/kho/phieu-xuat/{phieu_id}/dong` | Đã đăng nhập | {dong*[id, nguyenLieuId, soLuong*, lyDoChenh]} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/phieu-xuat/{phieu_id}/gui` | Đã đăng nhập | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/phieu-xuat/{phieu_id}/rut-lai` | Đã đăng nhập | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/phieu-xuat/{phieu_id}/tra-lai` | Đã đăng nhập | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/phieu-xuat/{phieu_id}/xac-nhan` | Đã đăng nhập | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/phieu-xuat/{phieu_id}/huy` | Đã đăng nhập | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/kho/kiem-ke` | Máy kho, Máy bar, Quản lý ca, Chủ quán, Người đóng quán được giao “Kiểm kê” | ?ngayKd ?loai ?trang ?soDong | 200 | 401, 403, 422 |
| GET | `/api/kho/kiem-ke/{bb_id}` | Máy kho, Máy bar, Quản lý ca, Chủ quán, Người đóng quán được giao “Kiểm kê” | ?loc | 200 | 401, 403, 404, 422 |
| POST | `/api/kho/kiem-ke` | Máy kho, Máy bar, Quản lý ca, Người đóng quán được giao “Kiểm kê” | {loai*, ngayKd} | 201 | 401, 403, 409, 422 |
| GET | `/api/kho/kiem-ke/{bb_id}/can-dem` | Máy kho, Máy bar, Quản lý ca, Người đóng quán được giao “Kiểm kê” | – | 200 | 401, 403, 404, 422 |
| PUT | `/api/kho/kiem-ke/{bb_id}/dong` | Máy kho, Máy bar, Quản lý ca, Người đóng quán được giao “Kiểm kê” | {dong*[nguyenLieuId*, maLo, soThucTe*, lyDo]} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/kiem-ke/dong/{dong_id}/duyet` | Quản lý ca, Chủ quán, Người đóng quán được giao “Duyệt và chốt báo cáo” | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/kiem-ke/dong/{dong_id}/tu-choi` | Quản lý ca, Chủ quán, Người đóng quán được giao “Duyệt và chốt báo cáo” | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/kho/kiem-ke/{bb_id}/ra-soat` | Máy kho, Quản lý ca, Chủ quán, Người đóng quán được giao “Duyệt và chốt báo cáo” | – | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/kho/phieu-dieu-chinh` | Máy kho, Quản lý ca, Chủ quán | ?loai ?trangThai ?ngayKd ?trang ?soDong | 200 | 401, 403, 422 |
| GET | `/api/kho/phieu-dieu-chinh/chung-tu-goc` | Máy kho | ?loai* ?tuKhoa | 200 | 401, 403, 422 |
| GET | `/api/kho/phieu-dieu-chinh/{pid}` | Máy kho, Quản lý ca, Chủ quán | – | 200 | 401, 403, 404 |
| POST | `/api/kho/phieu-dieu-chinh` | Máy kho | {loai*, phieuNhapId, phieuXuatId, lyDo*, dong*[dongNhapId, dongXuatId, soLuongSau, donGiaSau, lyDo]} | 201 | 401, 403, 409, 422 |
| PUT | `/api/kho/phieu-dieu-chinh/{pid}` | Máy kho | {lyDo*, dong*[dongNhapId, dongXuatId, soLuongSau, donGiaSau, lyDo]} | 200 | 401, 403, 404, 409, 422 |
| DELETE | `/api/kho/phieu-dieu-chinh/{pid}` | Máy kho | – | 204 | 401, 403, 404, 409 |
| POST | `/api/kho/phieu-dieu-chinh/{pid}/ghi-so` | Máy kho | – | 200 | 401, 403, 404, 409 |
| GET | `/api/kho/ton-kho` | Máy kho, Quản lý ca, Chủ quán | ?loai ?canhBao ?tuKhoa ?dinhDang ?trang ?soDong | 200 | 401, 403, 422 |
| GET | `/api/kho/the-kho` | Máy kho, Chủ quán | ?nguyenLieuId* ?tuNgay ?denNgay ?maLo ?dinhDang | 200 | 401, 403, 422 |
| GET | `/api/kho/lo-hang/can-han` | Máy kho, Máy bar, Quản lý ca, Chủ quán | ?trangThai ?baoTruocNgay | 200 | 401, 403, 422 |
| GET | `/api/kho/bao-cao-hang-tuoi` | Máy kho, Quản lý ca, Chủ quán | ?nguyenLieuId* ?tuNgay ?denNgay ?dinhDang | 200 | 401, 403, 422 |

### 2.7 Hóa đơn và thanh toán (F1.5): 37 endpoint

| Method | URL | Quyền | Input | Thành công | Lỗi cần kiểm |
|---|---|---|---|---|---|
| GET | `/api/thu-ngan/ban-cho-thanh-toan` | Thu ngân, Quản lý ca, Chủ quán, Người đóng quán được giao “Thanh toán bàn cuối” | – | 200 | 401, 403 |
| POST | `/api/order/{order_id}/hoa-don` | Thu ngân thanh toán, Người đóng quán được giao “Thanh toán bàn cuối” | (thân tùy chọn) {maThanhVien, sdt, voucherId, tach[dongOrderId*, soLuong*], hoaDonId, khachCuaHoaDonId} | 201 | 401, 403, 404, 409, 422 |
| GET | `/api/hoa-don` | Thu ngân, Quản lý ca, Chủ quán, Người đóng quán được giao “Thanh toán bàn cuối” | ?so ?ban ?ngayKd ?phanCaId ?ca ?trangThai ?trang ?soDong | 200 | 401, 403, 422 |
| GET | `/api/hoa-don/{h_id}` | Thu ngân, Quản lý ca, Chủ quán, Người đóng quán được giao “Thanh toán bàn cuối” | – | 200 | 401, 403, 404, 422 |
| GET | `/api/hoa-don/{h_id}/uu-dai` | Thu ngân, Quản lý ca, Chủ quán, Người đóng quán được giao “Thanh toán bàn cuối” | – | 200 | 401, 403, 404, 422 |
| POST | `/api/hoa-don/{h_id}/in` | Thu ngân, Quản lý ca, Chủ quán, Người đóng quán được giao “Thanh toán bàn cuối” | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/hoa-don/{h_id}/huy` | Thu ngân thanh toán, Người đóng quán được giao “Thanh toán bàn cuối” | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/hoa-don/{h_id}/thanh-toan` | Thu ngân thanh toán, Người đóng quán được giao “Thanh toán bàn cuối” | {phienBan*, khoan*[phuongThucTtId, ma, soTien*, tienKhachDua, maGiaoDich]} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/phuong-thuc-tt` | Nhân viên (tài khoản cá nhân), Thu ngân, Người đóng quán được giao “Thanh toán bàn cuối”, Người đóng quán được giao “Chốt ca” | – | 200 | 401, 403 |
| POST | `/api/order/{order_id}/de-nghi-giam-gia` | Thu ngân thanh toán, Người đóng quán được giao “Thanh toán bàn cuối” | {loaiGiam*, mucGiam*, nhomLyDo*, lyDoChiTiet*} | 201 | 401, 403, 404, 409, 422 |
| GET | `/api/giam-gia` | Quản lý ca, Chủ quán | ?trangThai | 200 | 401, 403, 422 |
| POST | `/api/giam-gia/{id_}/duyet` | Quản lý ca, Chủ quán | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/giam-gia/{id_}/tu-choi` | Quản lý ca, Chủ quán | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/hoa-don/{h_id}/hoan-tien` | Thu ngân thanh toán, Người đóng quán được giao “Thanh toán bàn cuối” | {phuongThucTtId*, lyDo*, maGiaoDich, dong*[dongHoaDonId*, soLuong*, soTien, daPhucVu]} | 201 | 401, 403, 404, 409, 422 |
| GET | `/api/hoan-tien` | Thu ngân, Quản lý ca, Chủ quán, Người đóng quán được giao “Thanh toán bàn cuối” | ?trangThai | 200 | 401, 403, 422 |
| POST | `/api/hoan-tien/{id_}/duyet` | Quản lý ca, Chủ quán | (thân tùy chọn) {maGiaoDich} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/hoan-tien/{id_}/tu-choi` | Quản lý ca, Chủ quán | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/coc/cho-thu` | Thu ngân, Quản lý ca, Chủ quán, Người đóng quán được giao “Thanh toán bàn cuối” | – | 200 | 401, 403 |
| POST | `/api/yeu-cau-decor/{y_id}/thu-coc` | Thu ngân thanh toán, Người đóng quán được giao “Thanh toán bàn cuối” | {phuongThucTtId*, maGiaoDich} | 201 | 401, 403, 404, 409, 422 |
| POST | `/api/phieu-thu-coc/{t_id}/hoan-coc` | Thu ngân thanh toán, Người đóng quán được giao “Thanh toán bàn cuối” | {phuongThucTtId*, maGiaoDich} | 201 | 401, 403, 404, 409, 422 |
| GET | `/api/hoan-coc` | Thu ngân, Quản lý ca, Chủ quán, Người đóng quán được giao “Thanh toán bàn cuối” | – | 200 | 401, 403 |
| POST | `/api/hoan-coc/{id_}/{hanh_dong}` | Quản lý ca, Chủ quán, Thu ngân thanh toán | (thân tùy chọn) {maGiaoDich, lyDo} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/chot-ca/xem-truoc` | Thu ngân, Người đóng quán được giao “Chốt ca” | ?tienDauCa | 200 | 401, 403, 422 |
| POST | `/api/chot-ca` | Thu ngân, Người đóng quán được giao “Chốt ca” | {tienDauCa*, soThucTe*, lyDoChenhLech} | 201 | 401, 403, 409, 422 |
| GET | `/api/chot-ca` | Thu ngân, Quản lý ca, Chủ quán, Người đóng quán được giao “Chốt ca”, Người đóng quán được giao “Duyệt và chốt báo cáo” | ?ngayKd | 200 | 401, 403, 422 |
| GET | `/api/chot-ca/{id_}` | Thu ngân, Quản lý ca, Chủ quán, Người đóng quán được giao “Chốt ca”, Người đóng quán được giao “Duyệt và chốt báo cáo” | – | 200 | 401, 403, 404, 422 |
| POST | `/api/chot-ca/{id_}/nhan` | Quản lý ca, Chủ quán, Người đóng quán được giao “Duyệt và chốt báo cáo” | – | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/chot-ca/{id_}/tra-lai` | Quản lý ca, Chủ quán, Người đóng quán được giao “Duyệt và chốt báo cáo” | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| PUT | `/api/chot-ca/{id_}` | Thu ngân, Người đóng quán được giao “Chốt ca” | {soThucTe*, lyDoChenhLech} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/chuong-trinh-giam-gia` | Chủ quán, Quản lý ca | – | 200 | 401, 403 |
| POST | `/api/chuong-trinh-giam-gia` | Chủ quán | {ma, ten, loaiGiam, mucGiam, giamToiDa, hoaDonToiThieu, phamVi, gioTu, gioDen, thuApDung, hieuLucTu, hieuLucDen, dangDung, nhomMonIds, monIds} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/chuong-trinh-giam-gia/{id_}` | Chủ quán | {ma, ten, loaiGiam, mucGiam, giamToiDa, hoaDonToiThieu, phamVi, gioTu, gioDen, thuApDung, hieuLucTu, hieuLucDen, dangDung, nhomMonIds, monIds} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/phu-thu` | Chủ quán, Quản lý ca | – | 200 | 401, 403 |
| POST | `/api/phu-thu` | Chủ quán | {ma, ten, loai, cachTinh, giaTri, hieuLucTu, hieuLucDen, dangDung, khuVucIds} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/phu-thu/{id_}` | Chủ quán | {ma, ten, loai, cachTinh, giaTri, hieuLucTu, hieuLucDen, dangDung, khuVucIds} | 200 | 401, 403, 404, 409, 422 |
| PUT | `/api/ngay-le` | Chủ quán | {ngay*, ten*, phuThuId*, ghiDe} | 200 | 401, 403, 409, 422 |
| DELETE | `/api/ngay-le/{ngay}` | Chủ quán | – | 200 | 401, 403, 404, 409 |

### 2.8 Nhân viên (F1.6): 45 endpoint

| Method | URL | Quyền | Input | Thành công | Lỗi cần kiểm |
|---|---|---|---|---|---|
| GET | `/api/nhan-vien/vi-tri` | Đã đăng nhập | – | 200 | 401, 403 |
| GET | `/api/nhan-vien/ca-lam-viec` | Đã đăng nhập | – | 200 | 401, 403 |
| GET | `/api/nhan-vien/dinh-bien` | Quản lý ca, Chủ quán | – | 200 | 401, 403 |
| GET | `/api/nhan-vien/ho-so` | Chủ quán | ?viTriId ?trangThai ?tuKhoa ?trang ?soDong | 200 | 401, 403, 422 |
| GET | `/api/nhan-vien/ho-so/{nv_id}` | Chủ quán | – | 200 | 401, 403, 404, 422 |
| GET | `/api/nhan-vien/ho-so/{nv_id}/cccd` | Chủ quán | – | 200 | 401, 403, 404, 422 |
| POST | `/api/nhan-vien/ho-so` | Chủ quán | {ma, hoTen*, ngaySinh, sdt, soCccd, diaChi, viTriId*, hinhThuc*, ngayVaoLam*} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/nhan-vien/ho-so/{nv_id}` | Chủ quán | {hoTen, ngaySinh, sdt, soCccd, diaChi, viTriId, hinhThuc, ngayNghiViec} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/nhan-vien/lich-ca` | Quản lý ca, Chủ quán | ?tuan* ?viTriId | 200 | 401, 403, 422 |
| POST | `/api/nhan-vien/lich-ca` | Quản lý ca | {tuanBatDau*, chepTuTuan} | 201 | 401, 403, 409, 422 |
| PUT | `/api/nhan-vien/lich-ca/{lich_id}/phan-ca` | Quản lý ca | {thayDoi*[nhanVienId*, ngay*, caLamViecId*, viTriId, vaiThuNgan, khuVucId]} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/nhan-vien/lich-ca/{lich_id}/trinh-duyet` | Quản lý ca | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/nhan-vien/lich-ca/{lich_id}/rut-lai` | Quản lý ca | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/nhan-vien/lich-ca/{lich_id}/duyet` | Chủ quán | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/nhan-vien/lich-ca/{lich_id}/tra-lai` | Chủ quán | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/nhan-vien/dieu-chuyen/ca-hien-tai` | Quản lý ca | – | 200 | 401, 403 |
| POST | `/api/nhan-vien/dieu-chuyen` | Quản lý ca | {phanCaId*, vaiMoi, khuVucMoiId, lyDo*} | 200 | 401, 403, 409, 422 |
| GET | `/api/nhan-vien/dong-quan` | Đã đăng nhập | ?ngayKd | 200 | 401, 403, 422 |
| PUT | `/api/nhan-vien/dong-quan` | Quản lý ca, Người đóng quán được giao “Duyệt và chốt báo cáo” | {ngayKd*, dong*[nhanVienId*, viec*]} | 200 | 401, 403, 409, 422 |
| POST | `/api/nhan-vien/dong-quan/{ds_id}/xong-viec` | Đã đăng nhập | {nhanVienId*, viec*} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/nhan-vien/doi-ca` | Nhân viên (tài khoản cá nhân) | ?trangThai ?cuaToi | 200 | 401, 403, 422 |
| GET | `/api/nhan-vien/doi-ca/lua-chon` | Nhân viên (tài khoản cá nhân) | ?phanCaXinId* | 200 | 401, 403, 422 |
| GET | `/api/nhan-vien/doi-ca/{pid}` | Nhân viên (tài khoản cá nhân) | – | 200 | 401, 403, 404 |
| POST | `/api/nhan-vien/doi-ca` | Nhân viên (tài khoản cá nhân) | {phanCaXinId*, nguoiNhanId, phanCaNhanId, lyDo*, gui} | 201 | 401, 403, 409, 422 |
| POST | `/api/nhan-vien/doi-ca/{pid}/gui` | Nhân viên (tài khoản cá nhân) | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/nhan-vien/doi-ca/{pid}/rut-lai` | Nhân viên (tài khoản cá nhân) | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/nhan-vien/doi-ca/{pid}/dong-y` | Nhân viên (tài khoản cá nhân) | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/nhan-vien/doi-ca/{pid}/tu-choi-nhan` | Nhân viên (tài khoản cá nhân) | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/nhan-vien/doi-ca/{pid}/duyet` | Nhân viên (tài khoản cá nhân) | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/nhan-vien/doi-ca/{pid}/tu-choi` | Nhân viên (tài khoản cá nhân) | (thân tùy chọn) {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/nhan-vien/cham-cong` | Máy chấm công | {tenDangNhap*, maPin*, kieu*} | 200 | 401, 403, 409, 422 |
| GET | `/api/nhan-vien/cham-cong/vua-cham` | Máy chấm công | – | 200 | 401, 403 |
| GET | `/api/nhan-vien/cham-cong` | Quản lý ca, Chủ quán, Người đóng quán được giao “Duyệt và chốt báo cáo” | ?ngayKd ?caLamViecId ?canXuLy | 200 | 401, 403, 422 |
| POST | `/api/nhan-vien/cham-cong/{phan_ca_id}/bo-sung` | Quản lý ca, Người đóng quán được giao “Duyệt và chốt báo cáo” | {gioVao, gioRa, lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/nhan-vien/cham-cong/{phan_ca_id}/lam-them` | Quản lý ca, Người đóng quán được giao “Duyệt và chốt báo cáo” | {xacNhan*, soPhut, ghiChu} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/nhan-vien/cua-toi/tong-quan` | Nhân viên (tài khoản cá nhân) | – | 200 | 401, 403 |
| GET | `/api/nhan-vien/cua-toi/lich-ca` | Nhân viên (tài khoản cá nhân) | ?tuan | 200 | 401, 403, 422 |
| GET | `/api/nhan-vien/cua-toi/loi` | Nhân viên (tài khoản cá nhân) | ?thang | 200 | 401, 403, 422 |
| GET | `/api/nhan-vien/cua-toi/cham-cong` | Nhân viên (tài khoản cá nhân) | ?thang | 200 | 401, 403, 422 |
| GET | `/api/nhan-vien/bang-cong` | Quản lý ca, Chủ quán | ?thang* ?viTriId ?dinhDang | 200 | 401, 403, 422 |
| GET | `/api/nhan-vien/bang-cong/{nv_id}` | Quản lý ca, Chủ quán | ?thang* | 200 | 401, 403, 404, 422 |
| GET | `/api/nhan-vien/dang-ky-ca/cua-toi` | Nhân viên (tài khoản cá nhân) | ?tuan | 200 | 401, 403, 422 |
| PUT | `/api/nhan-vien/dang-ky-ca/cua-toi` | Nhân viên (tài khoản cá nhân) | {tuanBatDau*, ghiChu, dong*[ngay*, caLamViecId*, ghiChu]} | 200 | 401, 403, 409, 422 |
| POST | `/api/nhan-vien/dang-ky-ca/cua-toi/gui` | Nhân viên (tài khoản cá nhân) | {tuanBatDau*} | 200 | 401, 403, 409, 422 |
| GET | `/api/nhan-vien/dang-ky-ca` | Quản lý ca, Chủ quán | ?tuan* | 200 | 401, 403, 422 |

### 2.9 Báo cáo (F1.7): 9 endpoint

| Method | URL | Quyền | Input | Thành công | Lỗi cần kiểm |
|---|---|---|---|---|---|
| GET | `/api/bao-cao/doanh-thu` | Quản lý ca, Chủ quán | ?ky ?ngay ?tuNgay ?denNgay ?soSanh ?khuVucId ?dinhDang | 200 | 401, 403, 422 |
| GET | `/api/bao-cao/mon-ban-chay` | Quản lý ca, Chủ quán | ?ky ?ngay ?tuNgay ?denNgay ?sapXep ?loaiNhom ?nhomMonId ?dinhDang | 200 | 401, 403, 422 |
| GET | `/api/bao-cao/ton-kho` | Chủ quán, Máy kho | ?ky ?ngay ?tuNgay ?denNgay ?loai ?canhBao ?tuKhoa ?dinhDang | 200 | 401, 403, 422 |
| GET | `/api/bao-cao/that-thoat` | Chủ quán | ?ky ?ngay ?tuNgay ?denNgay ?nguoiDuyetId ?nguoiThucHienId ?dinhDang | 200 | 401, 403, 422 |
| GET | `/api/bao-cao/that-thoat/chi-tiet` | Chủ quán | ?khoan* ?ky ?ngay ?tuNgay ?denNgay ?nguoiDuyetId ?nguoiThucHienId | 200 | 401, 403, 422 |
| GET | `/api/bao-cao/ra-mon` | Quản lý ca, Chủ quán, Bếp trưởng, Máy kho | ?ky ?ngay ?tuNgay ?denNgay ?noiCheBien ?dinhDang | 200 | 401, 403, 422 |
| GET | `/api/bao-cao/bao-cao-ngay/{ngay_kd}` | Quản lý ca, Chủ quán, Người đóng quán được giao “Duyệt và chốt báo cáo” | ?dinhDang | 200 | 401, 403, 404, 422 |
| PUT | `/api/bao-cao/bao-cao-ngay/{ngay_kd}/ghi-chu` | Quản lý ca, Người đóng quán được giao “Duyệt và chốt báo cáo” | {ghiChu} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/bao-cao/bao-cao-ngay/{ngay_kd}/chot` | Quản lý ca, Người đóng quán được giao “Duyệt và chốt báo cáo” | (thân tùy chọn) {ghiChu} | 200 | 401, 403, 404, 409, 422 |

### 2.10 Khách hàng thân thiết (F1.8): 39 endpoint

| Method | URL | Quyền | Input | Thành công | Lỗi cần kiểm |
|---|---|---|---|---|---|
| POST | `/api/app-khach/otp` | **Công khai** | {sdt*, mucDich, datBanId} | 200 | 409, 422 |
| POST | `/api/app-khach/dang-ky` | **Công khai** | {sdt*, maOtp*, matKhau*, hoTen*, ngaySinh, dongYDieuKhoan*} | 201 | 409, 422 |
| POST | `/api/app-khach/dang-nhap` | **Công khai** | {sdt*, matKhau*} | 200 | 401, 409, 422 |
| POST | `/api/app-khach/quen-mat-khau` | **Công khai** | {sdt*, maOtp*, matKhauMoi*} | 200 | 409, 422 |
| DELETE | `/api/app-khach/toi` | Khách (token khách) | (thân tùy chọn) {matKhau*} | 204 | 401, 409, 422 |
| GET | `/api/app-khach/toi` | Khách (token khách) | – | 200 | 401 |
| GET | `/api/app-khach/thong-bao` | Khách (token khách) | – | 200 | 401 |
| GET | `/api/app-khach/voucher` | Khách (token khách) | – | 200 | 401 |
| POST | `/api/app-khach/doi-diem/{mau_id}` | Khách (token khách) | – | 201 | 401, 404, 409, 422 |
| GET | `/api/app-khach/khu-vuc` | **Công khai** | – | 200 | – |
| POST | `/api/app-khach/dat-ban` | Công khai (token khách tùy chọn) | {gioHen*, soKhach*, khuVucMongMuonId, loaiBan, goiDecorId, tenKhach, sdtKhach, ghiChu} | 201 | 409, 422 |
| POST | `/api/app-khach/dat-ban/tra-cuu` | **Công khai** | {sdt*, maOtp*} | 200 | 409, 422 |
| GET | `/api/app-khach/dat-ban` | Khách (token khách) | – | 200 | 401 |
| POST | `/api/app-khach/dat-ban/{dat_id}/huy` | Công khai (token khách tùy chọn) | (thân tùy chọn) {sdt, maOtp} | 200 | 404, 409, 422 |
| GET | `/api/app-khach/thuc-don` | **Công khai** | – | 200 | – |
| GET | `/api/app-khach/ban/{ma_qr}` | **Công khai** | – | 200 | 404 |
| POST | `/api/app-khach/ban/{ma_qr}/goi-mon` | Công khai (token khách tùy chọn) | {soOrder, dong*[monId*, soLuong*, ghiChu]} | 200 | 404, 409, 422 |
| POST | `/api/app-khach/ban/{ma_qr}/dong/{dong_id}/huy` | **Công khai** | – | 200 | 404, 409, 422 |
| POST | `/api/app-khach/ban/{ma_qr}/goi-thanh-toan` | **Công khai** | – | 200 | 404, 409 |
| POST | `/api/app-khach/ban/{ma_qr}/huy-goi-thanh-toan` | **Công khai** | – | 200 | 404, 409 |
| POST | `/api/khach-hang/tao-nhanh` | Thu ngân, Quản lý ca, Người đóng quán được giao “Thanh toán bàn cuối” | {sdt*} | 201 | 401, 403, 409, 422 |
| GET | `/api/khach-hang/tra-cuu` | Thu ngân, Quản lý ca, Người đóng quán được giao “Thanh toán bàn cuối” | ?maThanhVien ?sdt | 200 | 401, 403, 422 |
| GET | `/api/khach-hang` | Chủ quán, Quản lý ca | ?tuKhoa ?hangId ?lauChuaQuayLaiNgay ?trangThai ?trang ?soDong | 200 | 401, 403, 422 |
| GET | `/api/khach-hang/bao-cao` | Chủ quán | ?tuNgay* ?denNgay* ?khongGheNgay | 200 | 401, 403, 422 |
| GET | `/api/khach-hang/{kid}` | Chủ quán, Quản lý ca | – | 200 | 401, 403, 404 |
| POST | `/api/khach-hang/{kid}/khoa` | Chủ quán | {lyDo*} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/khach-hang/{kid}/mo-khoa` | Chủ quán | – | 200 | 401, 403, 404, 409 |
| GET | `/api/hang-thanh-vien` | Chủ quán, Quản lý ca | – | 200 | 401, 403 |
| GET | `/api/chinh-sach-diem` | Chủ quán | – | 200 | 401, 403 |
| POST | `/api/chinh-sach-diem` | Chủ quán | {soTienMoiDiem, hanDiemThang, soThangXetHang, ngayXetHang, hieuLucTu, nguong[hangId*, chiTieuToiThieu*, mauVoucherLenHangId, hienTrenHdDatBan]} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/chinh-sach-diem/{id_}` | Chủ quán | {soTienMoiDiem, hanDiemThang, soThangXetHang, ngayXetHang, hieuLucTu, nguong[hangId*, chiTieuToiThieu*, mauVoucherLenHangId, hienTrenHdDatBan]} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/chinh-sach-diem/{id_}/ban-hanh` | Chủ quán | – | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/mau-voucher` | Chủ quán | – | 200 | 401, 403 |
| POST | `/api/mau-voucher` | Chủ quán | {ma, ten, loaiGiam, mucGiam, giamToiDa, hoaDonToiThieu, phamVi, soNgayHieuLuc, nguon, soDiemDoi, dangDung} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/mau-voucher/{id_}` | Chủ quán | {ma, ten, loaiGiam, mucGiam, giamToiDa, hoaDonToiThieu, phamVi, soNgayHieuLuc, nguon, soDiemDoi, dangDung} | 200 | 401, 403, 404, 409, 422 |
| GET | `/api/dot-phat` | Chủ quán | – | 200 | 401, 403 |
| POST | `/api/dot-phat` | Chủ quán | {mauVoucherId, dkHangTuId, dkChiTieuTu, dkKhongGheTu, hanDung, loiNhan} | 201 | 401, 403, 409, 422 |
| PATCH | `/api/dot-phat/{id_}` | Chủ quán | {mauVoucherId, dkHangTuId, dkChiTieuTu, dkKhongGheTu, hanDung, loiNhan} | 200 | 401, 403, 404, 409, 422 |
| POST | `/api/dot-phat/{id_}/phat` | Chủ quán | (thân tùy chọn) {khachIds} | 200 | 401, 403, 404, 409, 422 |

## 3. Kế hoạch test

### 3.1 Thứ tự ưu tiên

| Ưu tiên | Nhóm | Nội dung kiểm | Số ca dự kiến |
|---|---|---|---|
| P0 | Tính tiền và thanh toán | Hóa đơn, tách hóa đơn, làm tròn, phụ thu, chương trình giảm giá, voucher, giảm giá ngoài chương trình ở mức 0, 20, trên 20 và 100%; thanh toán thiếu, đủ, thừa, nhiều phương thức; thanh toán hai lần; phiên bản hóa đơn cũ | 70 |
| P0 | Hoàn tiền, cọc, chốt ca | Hoàn vượt số còn lại, hoàn nhiều lần, hoàn sau khi chốt ca hoặc chốt báo cáo; thu và hoàn cọc hai lần; tự duyệt; số tiền âm; đối chiếu tiền mặt của ca | 50 |
| P0 | Điểm và voucher | Tích, trừ và đổi điểm ở biên 99, 100, 101; dùng voucher của người khác, hết hạn, đã dùng; tài khoản chưa kích hoạt; tra bằng số điện thoại so với quét QR | 35 |
| P0 | Xác thực và phân quyền | Ma trận chạy tham số trên mọi endpoint cần token: không token, token rác, sai chữ ký, hết hạn, token khách dùng cho nhân viên và ngược lại, tài khoản bị khóa, đã đổi mật khẩu, sai vai trò, hết ca | 60 hàm, chạy trên toàn bộ endpoint |
| P0 | Dữ liệu cá nhân và dữ liệu người khác | Voucher, đặt bàn, thông báo, phiếu đổi ca, đăng ký ca, bảng công, CCCD, số điện thoại phải che (NFR-10), phản hồi không chứa mật khẩu băm, PIN hay OTP | 40 |
| P1 | Chuỗi thao tác sai thứ tự | Gọi món khi chưa mở bàn, hủy món đã trả tiền, gộp, tách, chuyển bàn đang có hóa đơn, duyệt hai lần, duyệt phiếu đã rút, decor trả lại khi chưa làm xong | 60 |
| P1 | Chạy đồng thời | Hai yêu cầu cùng lúc: thanh toán, mở bàn, đổi điểm, giữ phần tồn cuối, duyệt cùng một phiếu, nhập kho cùng một phiếu | 12 |
| P1 | Kho | Tồn khả dụng, xuất theo hạn dùng gần nhất, lô hết hạn, xuất quá tồn, kiểm kê, phiếu điều chỉnh, hàng tươi cuối ngày | 45 |
| P1 | Nhân viên, bàn, gọi món, thực đơn, quản trị | Luồng đúng và luồng lỗi còn lại của từng nhóm, trùng mã, trùng tên đăng nhập | 80 |
| P2 | Input và danh sách | Giá trị biên, kiểu sai, trường thừa, chuỗi rỗng và rất dài, ngày sai, NaN, phân trang 0, âm, quá lớn; ký tự đặc biệt và chuỗi chèn SQL; tệp ảnh sai loại, rỗng, quá lớn; khoảng ngày báo cáo cực dài | 60 |

Tổng khoảng 510 ca. Con số thay đổi được khi viết, ưu tiên P0 trước.

### 3.2 Mỗi ca kiểm những gì

- Mã trạng thái, trường `ma` và `quyTac`, các trường chính trong phản hồi.
- Dữ liệu trong CSDL sau khi gọi. Với ca lỗi: các bảng liên quan không đổi dòng nào.
- Kết quả mong đợi lấy từ đặc tả (`docs/survey/`) và thiết kế (`docs/design/thiet-ke-backend.md`), không lấy từ kết quả chạy của mã.

### 3.3 Môi trường và cách chạy

- Test mới đặt trong `backend/tests/api/`, dùng lại `backend/tests/conftest.py`: mỗi ca chép một CSDL mẫu vào thư mục tạm và tự xóa. Không mở `backend/quan_nhau.db`.
- Tắt việc tự động, đồng hồ cố định 20:00 ngày 14/11/2026, thư mục ảnh và khóa ký token riêng cho test.
- Chia theo file để chạy song song.
- Test fail do hệ thống sai thì giữ nguyên trạng thái fail và ghi vào báo cáo, không đánh dấu bỏ qua.

## 4. Nghi vấn sẽ kiểm trước

| # | Mức dự kiến | Nghi vấn | Đối chiếu |
|---|---|---|---|
| 1 | Cao | Gửi `maThanhVien` không có chữ ký vẫn được coi là đã quét QR, nên dùng được voucher | QT-KQ-02 |
| 2 | Cao | Tra khách bằng số điện thoại và tạo nhanh tài khoản đều trả mã QR đủ chữ ký cho thu ngân | QT-KQ-02 |
| 3 | Cao | Hủy hoặc trả lại món đã nằm trong hóa đơn tách đã thanh toán | QT-HD-05, QT-HD-10 |
| 4 | Cao | Hoàn tiền mặt vào ca đã chốt; hoàn tiền làm đổi số của ngày đã chốt báo cáo | QT-HD-07 |
| 5 | Cao | Đua khi thanh toán, duyệt, hoàn cọc, phát voucher: trạng thái được đọc trước khi mở giao dịch | NFR-05 |
| 6 | Cao | Token có ký tự ngoài ASCII gây 500 thay vì 401 | Chuẩn mã lỗi |
| 7 | Trung bình | Mọi nhân viên xem được chi tiết phiếu đổi ca của người khác | Danh sách có lọc, chi tiết thì không |
| 8 | Trung bình | Duyệt giá phụ kiện của yêu cầu decor đã hủy hoặc đã xuất hóa đơn làm phí tăng | QT-HD-09 |
| 9 | Trung bình | Hủy món và gọi thanh toán qua QR không kiểm đúng phiên order | NFR-11, QT-KQ-08 |
| 10 | Trung bình | Báo cáo khoảng ngày tùy chọn không giới hạn độ dài, có thể làm treo máy chủ | – |
| 11 | Trung bình | Mã món chứa `/` hoặc `..` được dùng làm tên tệp ảnh | – |
| 12 | Trung bình | Doanh thu theo ca bỏ sót phần hoàn tiền khi ca đó không có hóa đơn | QT-BC-01 |
| 13 | Trung bình | Chính sách điểm so theo ngày lịch khi thanh toán, theo ngày kinh doanh ở chỗ khác: lệch sau nửa đêm | QT-KQ-03 |
| 14 | Trung bình | Số tiền thực tế khi chốt ca nhận số âm; `tienKhachDua` nhỏ hơn số phải trả | QT-HD-07 |
| 15 | Thấp | `PATCH /mau-voucher/0` sửa mẫu đầu tiên; `PATCH /dot-phat/{id không có}` trả 409 thay vì 404 | Chuẩn mã lỗi |
| 16 | Thấp | Số điện thoại có khoảng trắng hoặc `+84` không tìm ra khách | – |

## 5. Chỗ yêu cầu chưa rõ

Cột "Mặc định" là cách sẽ làm nếu kế hoạch được duyệt mà không có trả lời riêng.

| # | Câu hỏi | Mặc định |
|---|---|---|
| 1 | Giữ 91 ca cũ trong `backend/tests/` không? | Giữ nguyên, test mới đặt riêng. |
| 2 | Hoàn tiền bằng chuyển khoản sau khi ca đã chốt, hoặc sau khi báo cáo ngày đã chốt: chặn, hay ghi vào ca và ngày hiện tại? QT-HD-07 chỉ cấm tiền mặt. | Tiền mặt của ca đã chốt: phải chặn. Báo cáo đã chốt: số không được đổi. |
| 3 | Có yêu cầu giới hạn số lần nhập sai mật khẩu, PIN và OTP không? Đặc tả không nói. | Ghi là rủi ro bảo mật trong báo cáo, không viết ca fail. |
| 4 | `HIEN_MA_OTP` mặc định bật nên API trả luôn mã OTP. Thiết kế ghi là để demo. Bản phát hành là bản demo hay bản chạy thật? | Coi là bản chạy thật: bật mặc định thì chưa đủ điều kiện phát hành. |
| 5 | Phục vụ có được xem order của khu vực khác không? | Xem được, thao tác thì phải bị chặn (QT-BG-08). |
| 6 | Quản lý ca có được tự bổ sung giờ công và tự xác nhận làm thêm cho chính mình không? | Ghi là rủi ro, không viết ca fail. |
| 7 | Ảnh decor của khách xem được không cần token, có chủ ý không? | Ghi là rủi ro mức trung bình. |
| 8 | Đặt phòng VIP vượt số chỗ: lập phiếu thì chỉ cảnh báo, xác nhận đặt online thì chặn. Cách nào đúng? | Ghi là không nhất quán, không viết ca fail. |
