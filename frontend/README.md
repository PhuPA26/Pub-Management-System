# Giao diện React – quán nhậu Sông Quê

Bản React của giao diện tĩnh trong [`docs/ui/giao-dien`](../docs/ui/giao-dien). Nội dung, bố cục và CSS giữ nguyên; phần khung trang (`shell.js`) và các script trên trang được viết lại thành component React. Ứng dụng dựng bằng Vite, React 19, React Router và `lucide-react`.

## Chạy

```powershell
cd frontend
npm install
npm run dev
```

- <http://localhost:5173/> là trang chủ của quán.
- <http://localhost:5173/kiem-tra-bfd> là bảng đối chiếu 78 lá BFD với màn hình.
- Mỗi màn có đường dẫn `/man-hinh/F1-x-y`, ví dụ `/man-hinh/F1-1-1`. Đường dẫn cũ `F1-x-y.html` tự chuyển sang đường dẫn mới.

`npm run build` tạo bản chạy thật trong `dist/`. Máy chủ web cần trả `index.html` cho mọi đường dẫn không phải file, vì ứng dụng tự định tuyến phía trình duyệt.

Tài khoản dùng thử và luồng sử dụng giống bản HTML; xem [README của bản HTML](../docs/ui/giao-dien/README.md).

## Cấu trúc

| Đường dẫn | Nội dung |
| --- | --- |
| `src/screens/F1-x-y.jsx` | Một màn cho mỗi lá BFD. `export const meta` chọn khung, ngày giờ và người dùng mẫu (thay cho thuộc tính `data-*` của `<body>`). |
| `src/screens/F1-x-y.css` | Kiểu riêng của màn (nếu có), giới hạn trong class `.pg-F1-x-y`. |
| `src/pages/` | Trang chủ, thực đơn, bảng đối chiếu BFD, trang 404. |
| `src/shell/` | Khung trang: `AppFrame` (hệ thống nội bộ, menu ☰ theo quyền), `SiteFrame` và `QrFrame` (trang khách), `KioskFrame` (máy chấm công), `Icon`, phiên đăng nhập. |
| `src/data/bfd.js` | Danh mục 78 lá, chức vụ và quyền vào từng màn (trước đây là `assets/bfd.js`). |
| `src/styles/` | `tokens.css` và `components.css`, chép từ bản HTML. |
| `src/api/` | Lớp gọi API: `client.js`, `services.js`, `useApi.js`, dữ liệu giả lập trong `mock/`. |

`meta.frame` của màn chọn khung: `app` (mặc định), `site`, `qr`, `kiosk`, `bare`.

## Kết nối API và cơ sở dữ liệu

Màn hình không gọi `fetch` trực tiếp mà gọi các hàm trong `src/api/services.js`:

```jsx
import { banApi } from "../api/services";
import { useApi } from "../api/useApi";

const { data, loading, error, reload } = useApi(() => banApi.danhSach(khu), [khu]);
```

- **Chưa có backend (mặc định):** `client.js` chuyển yêu cầu sang máy chủ giả lập `src/api/mock/index.js`, dữ liệu nằm trong `src/api/mock/db.js` và đổi được trong phiên (ví dụ xếp khách vào bàn).
- **Có backend:** tạo `frontend/.env.local`:

  ```
  VITE_USE_MOCK=false
  VITE_API_URL=/api
  VITE_API_PROXY=http://localhost:8080
  ```

  Khi chạy `npm run dev`, mọi yêu cầu `/api/*` được chuyển tới `VITE_API_PROXY`. Token đăng nhập trả về từ `POST /auth/dang-nhap` được gửi kèm ở header `Authorization: Bearer …`.

Mỗi route trong `mock/index.js` là một endpoint backend cần làm, cùng đường dẫn và hình dạng dữ liệu:

| Endpoint | Màn | Dữ liệu |
| --- | --- | --- |
| `POST /auth/dang-nhap` | F1.0.1 | `{ tenDangNhap, matKhau }` → `{ token, taiKhoan }` |
| `POST /auth/may` | F1.0.1 | `{ may, nguoiTruc, matKhau }` → `{ token, taiKhoan, nguoiTruc }` |
| `POST /auth/doi-mat-khau` | F1.0.1 | `{ matKhauCu, matKhauMoi }` |
| `GET /khu-vuc` | F1.1.1 | `[{ ma, ten, loai, soBan, soBanTrong }]` |
| `GET /ban?khuVuc=T1` | F1.1.1 | `[{ ma, khuVuc, soCho, trangThai, gioVao, soKhach, gioHen, lienKe, phucVu }]` |
| `POST /ban/:ma/xep` | F1.1.1 | `{ soKhach }` → bàn sau khi xếp |

Hiện màn **Đăng nhập (F1.0.1)** và **Sơ đồ bàn (F1.1.1)** đã lấy dữ liệu qua API. Các màn còn lại vẫn hiển thị số liệu mẫu viết thẳng trong JSX như bản HTML. Muốn nối một màn vào cơ sở dữ liệu:

1. Thêm hàm vào `src/api/services.js` và route cùng đường dẫn trong `src/api/mock/index.js` (kèm dữ liệu mẫu trong `mock/db.js`).
2. Trong màn, thay khối JSX lặp lại (dòng bảng, thẻ bàn…) bằng `data.map(...)`, xem `src/screens/F1-1-1.jsx`.

## Biểu tượng

Biểu tượng dùng `<Icon name="calendar-check" />` theo tên của [Lucide](https://lucide.dev/icons/). Dùng biểu tượng mới thì thêm vào `src/shell/icons.js`; tên chưa khai báo sẽ báo trong console khi chạy `npm run dev`.
