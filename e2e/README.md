# Kiểm thử E2E

Test giao diện chạy trên trình duyệt thật, viết bằng pytest-playwright theo Page Object Model. Kết quả và danh sách lỗi: [bao-cao-kiem-thu-e2e.md](../docs/kiem-tra/bao-cao-kiem-thu-e2e.md).

## Cài đặt (một lần)

Cần có sẵn: Google Chrome, Node, `frontend/node_modules` (`npm install`) và môi trường Python của backend.

```powershell
python -m venv e2e\.venv
```

```powershell
e2e\.venv\Scripts\python.exe -m pip install -r e2e\requirements.txt
```

## Chạy

Đứng trong thư mục `e2e`.

```powershell
.venv\Scripts\python.exe -m pytest -n 8
```

Chỉ một mức ưu tiên (`p0`, `p1`, `p2`, `p3`), hoặc thêm `--headed` để xem trình duyệt:

```powershell
.venv\Scripts\python.exe -m pytest -n 8 -m p0
```

- Ảnh và trace của ca fail nằm ở `ket-qua/anh-va-trace/<tên ca>/`. Lần chạy sau xóa kết quả lần trước.
- Xem lại từng bước của một ca: `.venv\Scripts\playwright.exe show-trace <đường dẫn trace.zip>`.
- Không chạy hai lệnh pytest cùng lúc: cả hai dùng chung thư mục `.tam/`.

## Dữ liệu

Test không dùng `backend/quan_nhau.db`. Mỗi tiến trình tự dựng CSDL mẫu trong `.tam/`, tự bật backend và giao diện ở cổng riêng, và đưa CSDL về mẫu trước mỗi ca. Đồng hồ hệ thống đặt ở 20:00 ngày 14/11/2026; một số ca dùng ngày 15/11. Trình duyệt bị chặn mọi địa chỉ ngoài máy.

## Cấu trúc

| Thư mục, tệp | Nội dung |
|---|---|
| `tests/test_p0_*` | Đăng nhập, quyền mở 78 màn, bán hàng, hóa đơn, thanh toán, chốt ca |
| `tests/test_p1_*` | Đặt bàn, phòng VIP và decor, kho, khách hàng thân thiết và QR |
| `tests/test_p2_*` | Nhân viên, thực đơn, quản trị |
| `tests/test_p3_*` | Báo cáo và Excel, trang chủ, thông báo, mất kết nối, màn hình nhỏ, độ đọc được |
| `pages/` | Page object: mỗi lớp giữ cách tìm nút, ô nhập của một màn |
| `ho_tro/may_chu.py` | Bật, tắt máy chủ, đưa CSDL về mẫu, đặt giờ |
| `ho_tro/nghiep_vu.py` | Dựng nhanh tình huống ban đầu qua API (mở bàn, gọi món, đặt phòng) |
| `ho_tro/quyen_bfd.py` | Bảng vai trò và màn được mở, lấy từ BFD |

## Quy ước khi thêm test

- Kết quả mong đợi lấy từ `docs/`, không lấy từ kết quả mã đang chạy.
- Không dùng `sleep`; chờ bằng `expect(...)`.
- Kiểm cả màn hình và CSDL với thao tác ghi.
- Ca bắt được lỗi thật thì để fail, không `xfail`, không nới điều kiện.
