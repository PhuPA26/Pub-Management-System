# Giao diện React – quán nhậu Sông Quê

Giao diện của hệ thống, dựng bằng Vite, React 19, React Router và `lucide-react`. Ứng dụng được chuyển từ bản HTML tĩnh `docs/ui/giao-dien`; bản đó đã bỏ, chỉ còn trong lịch sử git.

## Chạy

Giao diện lấy dữ liệu từ backend, nên chạy backend trước (cổng 8080, theo [backend/README.md](../backend/README.md)), rồi ở cửa sổ lệnh khác:

```powershell
cd frontend
npm install
npm run dev
```

- <http://localhost:5173/> là trang chủ của quán.
- <http://localhost:5173/kiem-tra-bfd> là bảng đối chiếu 78 lá BFD với màn hình.
- Mỗi màn có đường dẫn `/man-hinh/F1-x-y`, ví dụ `/man-hinh/F1-1-1`. Đường dẫn cũ `F1-x-y.html` tự chuyển sang đường dẫn mới.

`npm run build` tạo bản chạy thật trong `dist/`. Máy chủ web cần trả `index.html` cho mọi đường dẫn không phải file, vì ứng dụng tự định tuyến phía trình duyệt.

## Tài khoản dùng thử

Mọi tài khoản mẫu của backend dùng chung mật khẩu và PIN ghi ở [backend/README.md](../backend/README.md#đăng-nhập). Muốn trang đăng nhập (`/man-hinh/F1-0-1`) có nút vào nhanh từng tài khoản khi chạy `npm run dev` thì sao `.env.example` thành `.env.local` và điền hai giá trị đó vào `VITE_DEMO_MAT_KHAU`, `VITE_DEMO_PIN`.

**Tài khoản cá nhân:** mỗi người một tài khoản.

| Tài khoản | Tên đăng nhập | Dùng để |
| --- | --- | --- |
| Chủ quán | `nv001` | Danh mục, duyệt, báo cáo, khách hàng thành viên, quản trị hệ thống |
| Quản lý ca | `nv002` (ca B), `nv003` (ca A) | Điều hành ca: xếp phòng VIP, duyệt hủy món và giảm giá, kho trong ca, lịch ca, chốt báo cáo |
| Bếp trưởng | `nv011` | Món, định mức, tình trạng bán, đề nghị nhập, hủy hàng tươi cuối ngày, thời gian ra món; lịch và công của mình |
| Nhân viên | `nv007`… | Trang cá nhân: lịch làm, công và lỗi; xin đổi ca, đăng ký ca |

**Máy của quán:** nhân viên trong ca dùng chung. Mở máy bằng mật khẩu và mã thiết bị, rồi người trực nhận máy bằng tên đăng nhập và PIN; đổi người trực ở góc phải thanh trên cùng.

| Máy | Tên, mã thiết bị | Người trực ca B 14/11 | Chức năng |
| --- | --- | --- | --- |
| Máy thu ngân | `may-thu-ngan`, `DEV-POS-01` | `nv005` phụ trách bàn, `nv006` thanh toán | Sơ đồ bàn, đặt bàn, chuyển/gộp/tách bàn, hóa đơn, thanh toán, hoàn tiền, cọc decor, chốt ca |
| Máy phục vụ | `may-phuc-vu`, `DEV-TAB-T1` | `nv007` | Bàn trong khu vực, order của bàn, thực hiện việc decor (máy tính bảng) |
| Máy bếp | `may-bep`, `DEV-KDS-BEP` | `nv011` | Màn hình chế biến, đề nghị nhập, nhận hàng |
| Máy quầy bar | `may-quay-bar`, `DEV-KDS-BAR` | `nv012` | Màn hình chế biến, đề nghị nhập, nhận hàng, kiểm kê, lô cận hạn |
| Máy kho | `may-kho`, `DEV-PC-KHO` | `nv013` | Danh mục, phiếu kho, kiểm kê, tồn kho, thẻ kho, báo cáo tồn |
| Máy chấm công | `may-cham-cong`, `DEV-CHAMCONG` | không cần | Chấm công tại quầy; mở từ trang đăng nhập, mỗi người chấm bằng tên đăng nhập và PIN |

Màn nào thuộc tài khoản nào nằm ở `ROLES` trong `src/data/bfd.js`; quyền thật do backend kiểm.

Khách xem thực đơn và đặt bàn từ trang chủ không cần tài khoản; muốn tích điểm thì đăng ký thành viên bằng số điện thoại.

## Cấu trúc

| Đường dẫn | Nội dung |
| --- | --- |
| `src/screens/F1-x-y.jsx` | Một màn cho mỗi lá BFD. `export const meta` chọn khung, ngày giờ và người dùng mẫu. |
| `src/screens/F1-x-y.css` | Kiểu riêng của màn (nếu có), giới hạn trong class `.pg-F1-x-y`. |
| `src/pages/` | Trang chủ, thực đơn, bảng đối chiếu BFD, trang 404. |
| `src/shell/` | Khung trang: `AppFrame` (hệ thống nội bộ, menu ☰ theo quyền), `SiteFrame` và `QrFrame` (trang khách), `KioskFrame` (máy chấm công), `Icon`, phiên đăng nhập. |
| `src/data/bfd.js` | Danh mục 78 lá, chức vụ và quyền vào từng màn. |
| `src/styles/` | `tokens.css` (màu, chữ, khoảng cách) và `components.css` (thành phần dùng chung), theo [đề xuất thiết kế giao diện](../docs/ui/de-xuat-thiet-ke-giao-dien.md). |
| `src/api/` | Lớp gọi API: `client.js`, `services.js`, `useApi.js`, dữ liệu giả lập trong `mock/`. |

`meta.frame` của màn chọn khung: `app` (mặc định), `site`, `qr`, `kiosk`, `bare`.

## Kết nối API và cơ sở dữ liệu

Mọi màn đọc, ghi qua backend thật. Vite chuyển `/api/*` tới `http://localhost:8080`; backend ở chỗ khác thì đặt `VITE_API_PROXY` trong `.env.local`.

Màn hình không gọi `fetch` trực tiếp mà dùng `src/api/client.js`:

```jsx
import { http } from "../api/client";
import { useApi } from "../api/useApi";

const { data, loading, error, reload } = useApi(() => http.get("/kho/ton-kho", { nhom }), [nhom]);
```

- `http`: nhân viên, kèm token đăng nhập. `khach`: trang của khách (F1.8.1–F1.8.5), token riêng nên khách và nhân viên dùng cùng lúc trên một máy được.
- `src/api/services.js` giữ các hàm của luồng đăng nhập, gọi món, hóa đơn, nơi cần đổi dạng dữ liệu cho màn.
- Thành phần dùng chung (bảng, danh sách, trường nhập, hộp thoại, thông báo kết quả) ở `src/shell/bo.jsx`; trang khách thêm `src/shell/khach.jsx`.

**Giờ hệ thống** do backend trả. Đặt `GIO_GIA_LAP=2026-11-14 20:00:00` trong `backend/.env` trước khi tạo CSDL để các tài khoản ca B đang trong ca; người không có ca vào giờ đó bị từ chối (403). Bật lại backend thì giờ chạy tiếp, không quay lại 20:00. Muốn bắt đầu lại từ đầu: tắt backend, chạy `python tao_csdl.py`, bật lại.

**Dữ liệu mẫu ngày 14/11 đã chốt ca và chốt báo cáo**, nên trong ngày này hóa đơn mới vẫn lập được nhưng không hoàn tiền mặt, không chốt ca lần nữa, và số doanh thu đã chốt của ngày không đổi.

**Không có backend:** đặt `VITE_USE_MOCK=true` để dùng máy chủ giả lập `src/api/mock/`. Chỉ có sơ đồ bàn và luồng gọi món, thanh toán rút gọn; các màn khác báo lỗi vì không có dữ liệu.

Thêm một màn: tìm đường dẫn trong [thiết kế backend](../docs/design/thiet-ke-backend.md) hoặc <http://localhost:8080/docs>, gọi bằng `http`, đặt `api: true` trong `meta` của màn.

## Biểu tượng

Biểu tượng dùng `<Icon name="calendar-check" />` theo tên của [Lucide](https://lucide.dev/icons/). Dùng biểu tượng mới thì thêm vào `src/shell/icons.js`; tên chưa khai báo sẽ báo trong console khi chạy `npm run dev`.
