# Giao diện hệ thống quán nhậu Sông Quê

Bản giao diện HTML tĩnh của hệ thống, trình bày như một hệ thống thật đưa vào hoạt động:

- **Trang ngoài cho khách:** trang chủ, thực đơn, đặt bàn không cần đăng nhập, khu thành viên, gọi món qua QR tại bàn.
- **Đăng nhập nhân viên:** tài khoản cá nhân (chủ quán, quản lý ca, nhân viên) và tài khoản máy của quán (thu ngân, phục vụ, bếp, bar, kho).
- **Hệ thống nội bộ:** thanh trên cùng có nút ☰. Bấm nút để mở menu chức năng; menu chỉ hiện các chức năng mà chức vụ đang đăng nhập được dùng.

Bản React của giao diện này nằm ở [`frontend/`](../../../frontend/README.md), dùng để nối API và cơ sở dữ liệu.

Mỗi chức năng lá `F1.x.y` trong [sơ đồ phân rã chức năng](../../survey/bfd-phan-ra-chuc-nang.md) là **đúng một màn** (`man-hinh/F1-x-y.html`). Giao diện không hiện mã BFD; việc đối chiếu làm trên trang riêng [kiem-tra-bfd.html](kiem-tra-bfd.html).

## Cách mở

Chạy máy chủ tĩnh, vì các trang dùng chung file CSS và JS:

```powershell
python -m http.server 8765 --directory "docs/ui/giao-dien"
```

- <http://localhost:8765/> là trang chủ của quán, điểm bắt đầu của người dùng.
- <http://localhost:8765/kiem-tra-bfd.html> là bảng đối chiếu 78 lá BFD với màn hình, dùng nội bộ cho nhóm.

Ảnh món ăn và không gian lấy từ Unsplash, biểu tượng lấy từ Lucide; cả hai tải qua mạng.

## Luồng sử dụng

1. **Khách** vào trang chủ: xem thực đơn, đặt bàn không cần tài khoản. Ai muốn tích điểm thì đăng ký thành viên bằng số điện thoại và mật khẩu (có mã xác nhận qua SMS), lần sau đăng nhập bằng số điện thoại và mật khẩu.
2. **Nhân viên** bấm "Đăng nhập › Nhân viên quán". Trang đăng nhập chia hai loại tài khoản:

   **Tài khoản cá nhân:** mỗi người một tài khoản.

   | Tài khoản | Tên đăng nhập | Dùng để |
   | --- | --- | --- |
   | Chủ quán | `hung.pq` | Danh mục, duyệt, báo cáo, khách hàng thành viên |
   | Quản lý ca | `tuan.dm` | Điều hành ca: xếp phòng VIP, duyệt hủy món và giảm giá, kho trong ca, lịch ca, chốt báo cáo |
   | Nhân viên | `nam.tv` | Trang cá nhân: lịch làm, công và lỗi; xin đổi ca, đăng ký ca |

   **Máy của quán:** tài khoản của thiết bị đặt sẵn tại quán, nhân viên trong ca dùng chung. Mỗi ca, người nhận máy chọn tên mình làm "người trực"; hệ thống ghi thao tác theo người trực. Đổi người trực ngay ở góc phải thanh trên cùng.

   | Máy | Tên đăng nhập | Chức năng |
   | --- | --- | --- |
   | Máy thu ngân | `may.thungan` | Sơ đồ bàn, đặt bàn, chuyển/gộp/tách bàn, hóa đơn, thanh toán, hoàn tiền, cọc decor, chốt ca |
   | Máy phục vụ | `may.phucvu` | Bàn trong khu vực, order của bàn, thực hiện việc decor (máy tính bảng) |
   | Máy bếp | `may.bep` | Màn hình chế biến, tình trạng bán, định mức món, đề nghị nhập, nhận hàng, hủy hàng tươi cuối ngày, thời gian ra món |
   | Máy quầy bar | `may.bar` | Màn hình chế biến quầy bar, đề nghị nhập, nhận hàng, kiểm kê, lô cận hạn |
   | Máy kho | `may.kho` | Danh mục, phiếu kho, kiểm kê, tồn kho, thẻ kho, báo cáo tồn |

   Ô "dùng thử" dưới form cho vào thẳng từng tài khoản. Mật khẩu nhập gì cũng được, vì bản giao diện chỉ mô phỏng phân quyền.

3. Trong hệ thống, bấm **☰** để mở menu theo nhóm nghiệp vụ, có ô tìm chức năng. Góc phải có thông báo và menu tài khoản:
   - tài khoản cá nhân: trang cá nhân, đổi mật khẩu, đăng xuất;
   - máy của quán: đổi người trực, khóa máy.
4. **Máy chấm công** tại quầy mở từ trang đăng nhập; nhân viên chấm bằng tài khoản cá nhân.
## Cấu trúc

| Đường dẫn | Nội dung |
| --- | --- |
| `index.html` | Trang chủ của quán. |
| `thuc-don.html` | Thực đơn công khai. |
| `kiem-tra-bfd.html` | Bảng đối chiếu BFD (nội bộ nhóm). |
| `man-hinh/F1-x-y.html` | Một màn cho mỗi lá BFD. |
| `assets/tokens.css` | Token thiết kế: màu, chữ, khoảng cách, bo góc. |
| `assets/components.css` | Thư viện thành phần và các khung trang: hệ thống nội bộ, trang khách, gọi món QR, máy chấm công. |
| `assets/bfd.js` | Danh mục 78 lá, các chức vụ và quyền vào từng màn. |
| `assets/shell.js` | Dựng khung trang: thanh trên cùng, menu ☰, đầu trang và chân trang của website. |

Quyền của từng chức vụ nằm ở `window.ROLES` trong `assets/bfd.js`, lấy theo cột "Người dùng" của BFD. Muốn đổi ai được dùng màn nào thì sửa danh sách `leaves` của chức vụ đó; menu ☰ và bảng đối chiếu tự cập nhật theo.

## Kiểm tra chức năng theo BFD

1. Mở [kiem-tra-bfd.html](kiem-tra-bfd.html). Bảng liệt kê từng lá, loại form, người dùng, tài khoản mở được và quy tắc liên quan.
2. Bấm tên màn để mở. Hệ thống tự dùng một tài khoản có quyền với màn đó.
3. Đối chiếu nội dung màn với cột "Nội dung chính trên form" của lá trong BFD.
4. Để kiểm tra phân quyền, đăng nhập từng chức vụ và xem menu ☰ có đúng các chức năng của chức vụ đó không.

## Số liệu mẫu

Các màn dùng chung kịch bản của [mẫu 01–05](../../survey/forms/): ngày kinh doanh thứ Bảy 14/11/2026, bàn B05. Một số số liệu giữ khớp:

- **Hóa đơn B05:** tạm tính 1.050.000, giảm 32.000, phải trả 1.018.000 = 500.000 tiền mặt + 518.000 chuyển khoản.
- **Doanh thu ngày:** thuần 48.650.000 = 19.200.000 tiền mặt + 26.950.000 chuyển khoản + 2.500.000 thẻ. Ca B thiếu 20.000 khi chốt.
- **Bia Hà Nội chai:** tồn đầu 240, nhập 120, bán 186, vỡ 2, còn 172. Mực hết tồn lúc 20:31.

Các màn phòng VIP và decor dùng kịch bản [mẫu 06](../../survey/forms/mau-06-dat-phong-vip-decor.md). Địa chỉ, hotline và tên nhân viên trên giao diện là dữ liệu mô phỏng.
