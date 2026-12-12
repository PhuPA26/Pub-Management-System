-- =====================================================================
-- Thiết lập cho MỌI kết nối tới quan_nhau.db (KT-57)
--
-- SQLite bật, tắt khóa ngoại theo từng kết nối và mặc định là tắt. Lệnh
-- PRAGMA trong schema.sql chỉ có hiệu lực trong phiên chạy schema. Vì vậy
-- mã mở kết nối của ứng dụng (và mọi phiên sqlite3, DB Browser dùng để
-- sửa dữ liệu) phải chạy tệp này trước lệnh ghi đầu tiên:
--   sqlite3 quan_nhau.db -cmd ".read db/ket-noi.sql"
--
-- Không kiểm được bằng trigger: trigger đọc pragma_foreign_keys bị SQLite
-- từ chối khi trusted_schema = OFF (mặc định của sqlite3 CLI bản mới), và
-- khi đó mọi lệnh ghi sẽ lỗi.
-- =====================================================================

PRAGMA foreign_keys = ON;
PRAGMA trusted_schema = OFF;      -- schema không cần hàm, bảng ảo không an toàn
PRAGMA busy_timeout = 5000;       -- chờ khóa ghi (BEGIN IMMEDIATE) tối đa 5 giây

-- Dừng nếu khóa ngoại chưa bật (ví dụ đang trong một giao dịch: PRAGMA bị bỏ qua).
-- Lệnh lỗi "foreign_keys chua bat" làm sqlite3 -bail và mã ứng dụng dừng.
SELECT CASE WHEN foreign_keys = 1 THEN 'foreign_keys = 1'
            ELSE json('foreign_keys chua bat') END
  FROM pragma_foreign_keys;
