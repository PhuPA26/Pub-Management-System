# Sơ đồ use case và sơ đồ hoạt động

Hệ thống thông tin quản lý quán nhậu Sông Quê. Vẽ theo ký hiệu UML của bài giảng: tác nhân, use case, biên hệ thống, quan hệ `<<include>>`, `<<extend>>`, tổng quát hóa; sơ đồ hoạt động có nút khởi đầu, kết thúc, rẽ nhánh, hợp nhất, fork/join và làn bơi theo người tham gia.

Căn cứ:

- Danh sách 18 use case cốt lõi: [khảo sát §8.2](../survey/README.md#82-use-case-cốt-lõi).
- Use case đi qua những form nào: [BFD §5.2](../survey/bfd-phan-ra-chuc-nang.md#52-use-case-và-các-form-nó-đi-qua).
- Tài khoản và người dùng của từng form: [BFD §3](../survey/bfd-phan-ra-chuc-nang.md#3-phân-rã-từng-nhánh).
- Các bước của từng giao dịch: [thiết kế CSDL mục 7](thiet-ke-co-so-du-lieu.md#7-các-giao-dịch-phức-hợp), quy trình thiết kế lại của [NV05 §4](../survey/05-quan-ly-khach-hang-than-thiet.md).

Mã nguồn PlantUML ở [uml/](uml/), ảnh SVG ở [uml/svg/](uml/svg/) (chèn thẳng vào báo cáo Word được). Cách vẽ lại ở mục 4.

## 1. Tác nhân

| Tác nhân | Là ai | Đăng nhập bằng |
| --- | --- | --- |
| Nhân viên | Mọi người làm ở quán; tác nhân cha của các tác nhân nhân viên dưới đây | Tài khoản cá nhân; chấm công trên máy chấm công |
| Chủ quán | Người điều hành quán: danh mục, giá, duyệt vượt ngưỡng, báo cáo, khách hàng | Tài khoản cá nhân |
| Quản lý ca | Điều hành ca A hoặc ca B: phòng VIP, duyệt hủy món, giảm giá, hoàn tiền, kiểm kê, lịch ca, chốt báo cáo | Tài khoản cá nhân |
| Thu ngân phụ trách bàn | Thu ngân giữ vai xếp bàn trong ca | Máy thu ngân, nhận máy bằng PIN |
| Thu ngân thanh toán | Thu ngân giữ vai lập hóa đơn, thu tiền, thu cọc, chốt ca | Máy thu ngân, nhận máy bằng PIN |
| Phục vụ | Gọi món cho bàn trong khu vực được phân, xác nhận món QR, làm việc decor | Máy phục vụ (máy tính bảng) |
| Bếp và bar | Bếp, phụ bếp, pha chế: chế biến, đề nghị nhập, nhận hàng, đếm kiểm kê ở quầy bar | Máy bếp, máy quầy bar |
| Bếp trưởng | Kế thừa Bếp và bar; lập định mức, đề xuất thời gian chuẩn, hủy hàng tươi cuối ngày | Tài khoản cá nhân và máy bếp |
| Thủ kho | Nhập, xuất, kiểm kê, theo dõi lô và tồn | Máy kho |
| Khách hàng | Khách đặt bàn online, gọi món qua QR tại bàn; không cần tài khoản | Không cần; tra cứu đặt bàn bằng mã OTP |
| Thành viên | Kế thừa Khách hàng; khách có tài khoản tích điểm | Số điện thoại và mật khẩu trên web của quán |

Làn **Hệ thống** trong sơ đồ hoạt động là phần hệ thống tự làm (kiểm tra, ghi dữ liệu, trigger, thông báo), không phải tác nhân.

## 2. Sơ đồ use case

### 2.1. Tổng quát

![Sơ đồ use case tổng quát – Hệ thống quản lý quán nhậu Sông Quê](uml/svg/uc-00-tong-quat.svg)

Use case UC-01 dùng chung; UC-02 đến UC-07, UC-13, UC-14 thuộc TV1; UC-08 đến UC-12, UC-15 đến UC-18 thuộc TV2. Tích điểm và dùng voucher (UC-15) mở rộng lập hóa đơn và thanh toán (UC-08), vì chỉ xảy ra khi hóa đơn gắn tài khoản khách.

### 2.2. Chi tiết phân hệ TV1

![Use case chi tiết TV1 (1/2) – Bàn, gọi món, đặt phòng VIP](uml/svg/uc-01-ban-goi-mon.svg)

![Use case chi tiết TV1 (2/2) – Thực đơn và kho](uml/svg/uc-02-thuc-don-kho.svg)

- `<<include>>`: phần luôn xảy ra, ví dụ gọi món luôn kiểm tra và giữ tồn rồi đẩy phiếu lên màn hình bếp; đặt phòng VIP luôn có thu cọc và việc decor.
- `<<extend>>`: phần chỉ xảy ra khi có điều kiện, ví dụ duyệt hủy món chỉ khi món đã chế biến; duyệt phụ kiện chỉ khi khách chọn phụ kiện ngoài bảng giá; duyệt chênh lệch chỉ khi số đếm lệch sổ sách.
- Chuyển bàn, gộp bàn, tách bàn là ba dạng cụ thể (tổng quát hóa) của UC-03.

### 2.3. Chi tiết phân hệ TV2

![Use case chi tiết TV2 (1/3) – Hóa đơn và thanh toán](uml/svg/uc-03-hoa-don.svg)

![Use case chi tiết TV2 (2/3) – Nhân viên và báo cáo](uml/svg/uc-04-nhan-vien-bao-cao.svg)

![Use case chi tiết TV2 (3/3) – Khách hàng thân thiết](uml/svg/uc-05-khach-hang.svg)

Hai luồng liên phân hệ TV1↔TV2 thấy rõ trên sơ đồ: đặt bàn online (UC-16, TV2) gồm bước thu ngân phụ trách bàn hoặc quản lý ca xác nhận và chọn bàn (TV1); gọi món qua QR (UC-17, TV2) gồm giữ tồn (kho, TV1) và phục vụ xác nhận dòng món trước khi lên bếp (TV1).

## 3. Sơ đồ hoạt động

Mỗi use case một sơ đồ; UC-14 có thêm sơ đồ nhánh hủy vì luồng hoàn cọc dài. Tiêu đề mỗi sơ đồ ghi form và mục thiết kế CSDL làm căn cứ.

### 3.1. UC-01 Đăng nhập và phân quyền

![UC-01 Đăng nhập và phân quyền (F1.0.1, QT-NV-07)](uml/svg/hd-01-dang-nhap.svg)

### 3.2. UC-02 Đăng ký và xếp bàn

![UC-02 Đăng ký và xếp bàn (F1.1.2, F1.1.1, mục 7.1 thiết kế CSDL)](uml/svg/hd-02-xep-ban.svg)

### 3.3. UC-03 Chuyển, gộp, tách bàn

![UC-03 Chuyển, gộp, tách bàn (F1.1.3, F1.1.4, mục 7.5 thiết kế CSDL)](uml/svg/hd-03-chuyen-gop-tach.svg)

### 3.4. UC-04 Hủy món và duyệt hủy

![UC-04 Hủy món và duyệt hủy (F1.2.2, F1.2.3, mục 7.3 thiết kế CSDL)](uml/svg/hd-04-huy-mon.svg)

### 3.5. UC-05 Quản lý thực đơn, giá và định mức

![UC-05 Quản lý thực đơn, giá và định mức (F1.3.2, F1.3.4, F1.3.3)](uml/svg/hd-05-thuc-don.svg)

### 3.6. UC-06 Nhập kho

![UC-06 Nhập kho (F1.4.3, F1.4.4, mục 7.9 thiết kế CSDL)](uml/svg/hd-06-nhap-kho.svg)

### 3.7. UC-07 Kiểm kê và xử lý chênh lệch

![UC-07 Kiểm kê và xử lý chênh lệch (F1.4.10, mục 7.10 thiết kế CSDL)](uml/svg/hd-07-kiem-ke.svg)

### 3.8. UC-08 Lập hóa đơn và thanh toán

![UC-08 Lập hóa đơn và thanh toán (F1.5.1–F1.5.4, mục 7.6, 7.7 thiết kế CSDL)](uml/svg/hd-08-thanh-toan.svg)

### 3.9. UC-09 Hoàn tiền và điều chỉnh hóa đơn

![UC-09 Hoàn tiền và điều chỉnh hóa đơn (F1.5.5, F1.5.6, mục 7.8 thiết kế CSDL)](uml/svg/hd-09-hoan-tien.svg)

### 3.10. UC-10 Chốt ca thu ngân

![UC-10 Chốt ca thu ngân (F1.5.9, mục 7.14 thiết kế CSDL)](uml/svg/hd-10-chot-ca.svg)

### 3.11. UC-11 Phân ca và chấm công

![UC-11 Phân ca và chấm công (F1.6.10, F1.6.2, F1.6.5, F1.6.6, F1.6.7, mục 7.16 thiết kế CSDL)](uml/svg/hd-11-phan-ca.svg)

### 3.12. UC-12 Lập báo cáo và chốt báo cáo ngày

![UC-12 Lập báo cáo và chốt báo cáo ngày (F1.7.1–F1.7.6, mục 7.15 thiết kế CSDL)](uml/svg/hd-12-bao-cao.svg)

### 3.13. UC-13 Gọi món trên app

![UC-13 Gọi món trên app (F1.2.1, F1.2.2, F1.2.4, mục 7.2 thiết kế CSDL)](uml/svg/hd-13-goi-mon.svg)

### 3.14. UC-14 Đặt phòng VIP kèm yêu cầu decor

![UC-14 Đặt phòng VIP kèm yêu cầu decor (F1.1.5–F1.1.8, F1.4.9, F1.5.7, F1.5.8, mục 7.12)](uml/svg/hd-14-dat-phong-vip.svg)

### 3.15. UC-14 nhánh hủy: hủy đặt phòng VIP và xử lý cọc

![UC-14 (nhánh hủy) Hủy đặt phòng VIP và xử lý cọc (F1.5.8, QT-BG-11, QT-HD-09)](uml/svg/hd-14b-huy-phong-vip.svg)

### 3.16. UC-15 Tích điểm và dùng voucher

![UC-15 Tích điểm và dùng voucher (F1.8.1, F1.8.3, F1.5.1, F1.5.3, NV05 §4.2)](uml/svg/hd-15-tich-diem.svg)

### 3.17. UC-16 Đặt bàn online

![UC-16 Đặt bàn online (F1.8.4, F1.1.2, F1.1.5, NV05 §4.3)](uml/svg/hd-16-dat-ban-online.svg)

### 3.18. UC-17 Gọi món qua QR tại bàn

![UC-17 Gọi món qua QR tại bàn (F1.8.5, F1.2.2, mục 7.13 thiết kế CSDL)](uml/svg/hd-17-goi-mon-qr.svg)

### 3.19. UC-18 Phát voucher cho khách quen

![UC-18 Phát voucher cho khách quen (F1.8.8, F1.8.9, F1.8.10)](uml/svg/hd-18-phat-voucher.svg)

## 4. Vẽ lại sơ đồ

Cần Java 8 trở lên, Graphviz (cho sơ đồ use case) và `plantuml.jar` bản 1.2023.13 (Maven Central, `net.sourceforge.plantuml:plantuml`). Sửa file `.puml` rồi chạy trong thư mục `docs/design/uml`:

```powershell
java -jar plantuml.jar -charset UTF-8 -tsvg -o svg uc-*.puml hd-*.puml
```

Cần ảnh PNG cho báo cáo thì đổi `-tsvg` thành `-tpng`. Kiểu chữ, màu dùng chung ở `uml/_kieu.iuml`.
