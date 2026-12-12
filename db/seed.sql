-- =====================================================================
-- Dữ liệu mẫu: Quán nhậu Sông Quê (SQLite)
-- Chạy SAU schema.sql:  sqlite3 quan_nhau.db < db/seed.sql
--
-- Nguồn số liệu: docs/survey/forms/mau-01 … mau-06 (kịch bản mô phỏng).
-- Giá trị biểu mẫu không có được ghi "(giả định)" ngay tại chỗ.
--
-- Phần 1 là danh mục. Phần 2 là kịch bản: các chứng từ được ghi theo đúng
-- trình tự thời gian của nghiệp vụ (mở bàn → gửi món giữ tồn → hủy món →
-- trả bia → hóa đơn → thanh toán → xuất kho…), để thấy mỗi giao dịch ở
-- mục 7 của bản thiết kế ghi vào những bảng nào.
--
-- LƯU Ý VỀ SỐ LIỆU: ngày 14/11 có 62 hóa đơn, nhưng seed chỉ ghi chi tiết
-- hóa đơn của bàn B05. Vì vậy:
--   * tồn kho và doanh thu tính từ cơ sở dữ liệu chỉ phản ánh các chứng từ
--     có trong seed (ví dụ tồn mực vẫn là 2,1 kg vì 7 đĩa mực bán ở các bàn
--     khác không được ghi);
--   * phiếu chốt ca, biên bản kiểm kê, báo cáo ngày mang số tổng chụp theo
--     biểu mẫu (đó là các cột "chụp số liệu", không tính lại từ hóa đơn).
-- =====================================================================

PRAGMA foreign_keys = ON;
BEGIN;

-- =====================================================================
-- PHẦN 1. DANH MỤC
-- =====================================================================

INSERT INTO tham_so (ma, gia_tri, kieu, mo_ta) VALUES
('GIO_MO_CUA',                 '10:00',  'gio',   'Giờ mở cửa'),
('GIO_DONG_CUA',               '24:00',  'gio',   'Giờ đóng cửa'),
('GIO_DONG_BEP',               '23:30',  'gio',   'Giờ đóng bếp'),
('MOC_NGAY_KD',                '06:00',  'gio',   'Mốc bắt đầu ngày kinh doanh'),
('PHUT_GIU_DAT_BAN',           '15',     'so',    'QT-BG-02'),
('PHUT_GIU_PHONG_VIP_CO_COC',  '60',     'so',    'QT-BG-02 (giả định)'),
('GIO_KHUNG_DAT_TRUNG',        '2',      'so',    'QT-BG-02'),
('PHUT_CANH_BAO_DAT_TRUOC',    '60',     'so',    'QT-BG-02'),
('NGUONG_GIAM_GIA_QLC',        '20',     'so',    'QT-HD-02, % tạm tính (giả định)'),
('NGUONG_KK_TY_LE',            '2',      'so',    'QT-KH-04, % tồn sổ sách (giả định)'),
('NGUONG_KK_GIA_TRI',          '200000', 'so',    'QT-KH-04, đồng giá vốn (giả định)'),
('NGUONG_CHOT_CA',             '50000',  'so',    'QT-HD-07'),
('GIO_KHOA_DONG_QUAN',         '02:00',  'gio',   'QT-NV-04'),
('PHUT_DI_MUON',               '10',     'so',    'QT-NV-03 (giả định)'),
('TY_LE_CANH_BAO_VANG',        '80',     'so',    'QT-BG-09'),
('PHUT_CHO_XAC_NHAN_QR',       '5',      'so',    'QT-KQ-08 (giả định)'),
('PHUT_DAT_ONLINE_TOI_THIEU',  '60',     'so',    'QT-KQ-07 (giả định)'),
('TY_LE_COC_DECOR',            '50',     'so',    'QT-BG-11'),
('GIO_HUY_HOAN_COC',           '24',     'so',    'QT-BG-11'),
('PHUT_DECOR_XONG_TRUOC',      '30',     'so',    'QT-BG-12'),
('DON_VI_LAM_TRON',            '1000',   'so',    'QT-HD-08 (giả định)');

INSERT INTO vi_tri (id, ma, ten) VALUES
(1, 'CHU_QUAN', 'Chủ quán'), (2, 'QUAN_LY_CA', 'Quản lý ca'), (3, 'THU_NGAN', 'Thu ngân'),
(4, 'PHUC_VU', 'Phục vụ'), (5, 'BEP_TRUONG', 'Bếp trưởng'), (6, 'PHU_BEP', 'Phụ bếp'),
(7, 'PHA_CHE', 'Pha chế'), (8, 'THU_KHO', 'Thủ kho kiêm mua hàng'), (9, 'BAO_VE', 'Bảo vệ kiêm giữ xe');

INSERT INTO ca_lam_viec (id, ma, ten, gio_bat_dau, gio_ket_thuc, vi_tri_id) VALUES
(1, 'A',          'Ca A',          '10:00', '16:00', NULL),
(2, 'B',          'Ca B',          '16:00', '00:00', NULL),     -- kết thúc ≤ bắt đầu: qua nửa đêm
(3, 'KHO',        'Ca kho',        '07:00', '15:00', 8),
(4, 'BEP_TRUONG', 'Ca bếp trưởng', '14:00', '23:30', 5);

-- Định biên tối thiểu (QT-NV-02, giả định); phụ bếp theo Tổng quan §4
INSERT INTO dinh_bien (ca_lam_viec_id, vi_tri_id, loai_ngay, so_toi_thieu) VALUES
(1, 2, 'Thường', 1), (1, 2, 'Cuối tuần', 1), (2, 2, 'Thường', 1), (2, 2, 'Cuối tuần', 1),
(1, 3, 'Thường', 1), (1, 3, 'Cuối tuần', 1), (2, 3, 'Thường', 2), (2, 3, 'Cuối tuần', 2),
(1, 4, 'Thường', 3), (1, 4, 'Cuối tuần', 3), (2, 4, 'Thường', 5), (2, 4, 'Cuối tuần', 7),
(1, 7, 'Thường', 1), (1, 7, 'Cuối tuần', 1), (2, 7, 'Thường', 1), (2, 7, 'Cuối tuần', 1),
(1, 6, 'Thường', 1), (1, 6, 'Cuối tuần', 1), (2, 6, 'Thường', 2), (2, 6, 'Cuối tuần', 2);

INSERT INTO phuong_thuc_tt (id, ma, ten, la_tien_mat, bat_buoc_ma_gd) VALUES
(1, 'TM', 'Tiền mặt', 1, 0), (2, 'CK', 'Chuyển khoản', 0, 1),
(3, 'THE', 'Thẻ', 0, 1), (4, 'VI', 'Ví điện tử', 0, 1);
-- Tài khoản nhận chuyển khoản để sinh QR theo số hóa đơn (F1.0.5). Số liệu giả định.
UPDATE phuong_thuc_tt SET ngan_hang = 'Ngân hàng A (giả định)', so_tai_khoan = '0123456789',
       chu_tai_khoan = 'TRINH VAN QUE' WHERE ma = 'CK';

INSERT INTO khu_vuc (id, ma, ten, loai_xep, la_phong_rieng) VALUES
(1, 'T1',  'Tầng 1',               'Thường', 0),
(2, 'SAN', 'Sân trước',            'Thường', 0),
(3, 'T2',  'Tầng 2 (phòng riêng)', 'VIP',    1);

-- 30 bàn, khoảng 150 chỗ. B05 6 chỗ, P02 12 chỗ theo biểu mẫu; số chỗ các bàn khác (giả định).
-- id 1–16: B01–B16, id 17–26: S01–S10, id 27–30: P01–P04.
INSERT INTO ban (id, ma, khu_vuc_id, so_cho, ma_qr) VALUES
(1, 'B01', 1, 4, 'QR-' || hex(randomblob(6))), (2, 'B02', 1, 4, 'QR-' || hex(randomblob(6))),
(3, 'B03', 1, 4, 'QR-' || hex(randomblob(6))), (4, 'B04', 1, 4, 'QR-' || hex(randomblob(6))),
(5, 'B05', 1, 6, 'QR-' || hex(randomblob(6))), (6, 'B06', 1, 6, 'QR-' || hex(randomblob(6))),
(7, 'B07', 1, 4, 'QR-' || hex(randomblob(6))), (8, 'B08', 1, 4, 'QR-' || hex(randomblob(6))),
(9, 'B09', 1, 6, 'QR-' || hex(randomblob(6))), (10, 'B10', 1, 4, 'QR-' || hex(randomblob(6))),
(11, 'B11', 1, 4, 'QR-' || hex(randomblob(6))), (12, 'B12', 1, 6, 'QR-' || hex(randomblob(6))),
(13, 'B13', 1, 4, 'QR-' || hex(randomblob(6))), (14, 'B14', 1, 6, 'QR-' || hex(randomblob(6))),
(15, 'B15', 1, 4, 'QR-' || hex(randomblob(6))), (16, 'B16', 1, 6, 'QR-' || hex(randomblob(6))),
(17, 'S01', 2, 4, 'QR-' || hex(randomblob(6))), (18, 'S02', 2, 4, 'QR-' || hex(randomblob(6))),
(19, 'S03', 2, 4, 'QR-' || hex(randomblob(6))), (20, 'S04', 2, 4, 'QR-' || hex(randomblob(6))),
(21, 'S05', 2, 4, 'QR-' || hex(randomblob(6))), (22, 'S06', 2, 4, 'QR-' || hex(randomblob(6))),
(23, 'S07', 2, 4, 'QR-' || hex(randomblob(6))), (24, 'S08', 2, 4, 'QR-' || hex(randomblob(6))),
(25, 'S09', 2, 4, 'QR-' || hex(randomblob(6))), (26, 'S10', 2, 4, 'QR-' || hex(randomblob(6))),
(27, 'P01', 3, 10, 'QR-' || hex(randomblob(6))), (28, 'P02', 3, 12, 'QR-' || hex(randomblob(6))),
(29, 'P03', 3, 10, 'QR-' || hex(randomblob(6))), (30, 'P04', 3, 8, 'QR-' || hex(randomblob(6)));

-- Bàn ghép được (giả định), lưu một chiều (bàn id nhỏ trước); v_ban_lien_ke cho đủ hai chiều
INSERT INTO ban_lien_ke (ban_id, ban_lien_ke_id) VALUES
(5, 6), (13, 14), (17, 18);

-- Nhân viên có tên trong biểu mẫu (13 trong 23 người). Chủ quán và bếp trưởng
-- không có tên trong biểu mẫu nên dùng tên giả định.
INSERT INTO nhan_vien (id, ma, ho_ten, vi_tri_id, hinh_thuc, ngay_vao_lam) VALUES
(1,  'NV001', 'Trịnh Văn Quế (giả định)',  1, 'Chính thức', '2020-03-01'),
(2,  'NV002', 'Đỗ Minh Tuấn',              2, 'Chính thức', '2021-05-10'),
(3,  'NV003', 'Bùi Thanh Sơn',             2, 'Chính thức', '2022-01-15'),
(4,  'NV004', 'Vũ Thị Ngân',               3, 'Chính thức', '2023-02-01'),
(5,  'NV005', 'Đặng Thu Hằng',             3, 'Chính thức', '2023-08-01'),
(6,  'NV006', 'Lê Thị Hoa',                3, 'Chính thức', '2022-11-01'),
(7,  'NV007', 'Trần Văn Nam',              4, 'Chính thức', '2023-04-01'),
(8,  'NV008', 'Phạm Thu Trang',            4, 'Chính thức', '2024-01-10'),
(9,  'NV009', 'Hoàng Đức Long',            4, 'Chính thức', '2024-03-01'),
(10, 'NV010', 'Nguyễn Thị Mai',            4, 'Chính thức', '2024-06-01'),
(11, 'NV011', 'Lương Văn Bình (giả định)', 5, 'Chính thức', '2020-03-01'),
(12, 'NV012', 'Ngô Thị Lan',               7, 'Chính thức', '2023-09-01'),
(13, 'NV013', 'Vũ Văn Hải',                8, 'Chính thức', '2021-07-01');

-- Tài khoản cá nhân (QT-NV-01). Mật khẩu và mã PIN: chỗ giữ chỗ, KHÔNG phải giá trị thật.
-- Ứng dụng phải đặt giá trị băm thật (bcrypt/argon2) trước khi dùng.
INSERT INTO tai_khoan (id, loai, nhan_vien_id, ten_dang_nhap, mat_khau_bam, ma_pin_bam)
SELECT id, 'Cá nhân', id, lower(ma), 'CHUA_DAT_MAT_KHAU', 'CHUA_DAT_PIN' FROM nhan_vien;

INSERT INTO vai_tro (id, ma, ten, he_thong_con, gioi_han_ca) VALUES
(1, 'CHU_QUAN',   'Chủ quán',   'Quản lý',         0),
(2, 'QUAN_LY_CA', 'Quản lý ca', 'Quản lý',         1),
(3, 'THU_NGAN',   'Thu ngân',   'Thu ngân',        1),
(4, 'PHUC_VU',    'Phục vụ',    'Phục vụ',         1),
(5, 'BEP_BAR',    'Bếp và bar', 'Bếp và quầy bar', 1),
(6, 'KHO',        'Kho',        'Kho',             1);

INSERT INTO phan_quyen (tai_khoan_id, vai_tro_id, quyen_bep_truong, ngay_cap, nguoi_cap_id) VALUES
(1, 1, 0, '2020-03-01', 1),
(2, 2, 0, '2021-05-10', 1), (3, 2, 0, '2022-01-15', 1),
(4, 3, 0, '2023-02-01', 1), (5, 3, 0, '2023-08-01', 1), (6, 3, 0, '2022-11-01', 1),
(7, 4, 0, '2023-04-01', 1), (8, 4, 0, '2024-01-10', 1), (9, 4, 0, '2024-03-01', 1), (10, 4, 0, '2024-06-01', 1),
(11, 5, 1, '2020-03-01', 1),          -- bếp trưởng: vai trò Bếp và bar + quyền bếp trưởng
(12, 5, 0, '2023-09-01', 1),
(13, 6, 0, '2021-07-01', 1);

-- Tài khoản máy của quán (QT-NV-07): mỗi máy một vai trò, gắn thiết bị, khai báo vị trí được nhận máy
INSERT INTO tai_khoan (id, loai, ten_dang_nhap, mat_khau_bam, loai_may, vai_tro_id, phut_tu_khoa) VALUES
(101, 'Máy', 'may-thu-ngan',  'CHUA_DAT_MAT_KHAU', 'Thu ngân',  3,    15),
(102, 'Máy', 'may-phuc-vu',   'CHUA_DAT_MAT_KHAU', 'Phục vụ',   4,    15),
(103, 'Máy', 'may-bep',       'CHUA_DAT_MAT_KHAU', 'Bếp',       5,    NULL),   -- màn hình bếp không tự khóa
(104, 'Máy', 'may-quay-bar',  'CHUA_DAT_MAT_KHAU', 'Quầy bar',  5,    NULL),
(105, 'Máy', 'may-kho',       'CHUA_DAT_MAT_KHAU', 'Kho',       6,    15),
(106, 'Máy', 'may-cham-cong', 'CHUA_DAT_MAT_KHAU', 'Chấm công', NULL, NULL);

-- Thiết bị (mã định danh là giả định)
INSERT INTO thiet_bi (id, ma, ten, ma_dinh_danh, tai_khoan_id) VALUES
(1, 'TB01', 'Máy POS quầy thu ngân',         'DEV-POS-01',   101),
(2, 'TB02', 'Máy tính bảng phục vụ tầng 1',  'DEV-TAB-T1',   102),
(3, 'TB03', 'Máy tính bảng phục vụ sân',     'DEV-TAB-SAN',  102),
(4, 'TB04', 'Máy tính bảng phục vụ tầng 2',  'DEV-TAB-T2',   102),
(5, 'TB05', 'Màn hình bếp',                  'DEV-KDS-BEP',  103),
(6, 'TB06', 'Màn hình quầy bar',             'DEV-KDS-BAR',  104),
(7, 'TB07', 'Máy tính kho',                  'DEV-PC-KHO',   105),
(8, 'TB08', 'Máy chấm công tại quầy',        'DEV-CHAMCONG', 106);

INSERT INTO vi_tri_nhan_may (tai_khoan_id, vi_tri_id) VALUES
(101, 3),            -- máy thu ngân: thu ngân
(102, 4),            -- máy phục vụ: phục vụ
(103, 5), (103, 6),  -- máy bếp: bếp trưởng, phụ bếp
(104, 7),            -- máy quầy bar: pha chế
(105, 8);            -- máy kho: thủ kho

-- Thực đơn. Mã M012, M015, M021, M034, M041, D001, D030, D031 lấy từ mẫu 01;
-- các mã còn lại và giá lạc rang tỏi là giả định. Giá lấy từ mẫu 01, 05.
INSERT INTO nhom_mon (id, ma, ten, loai, thu_tu) VALUES
(1, 'NHAM',   'Món nhắm',  'Món ăn',  1),
(2, 'CHINH',  'Món chính', 'Món ăn',  2),
(3, 'NUONG',  'Món nướng', 'Món ăn',  3),
(4, 'LAU',    'Lẩu',       'Món ăn',  4),
(5, 'BIA',    'Bia',       'Đồ uống', 5),
(6, 'NUOC',   'Nước ngọt', 'Đồ uống', 6),
(7, 'KHAC',   'Khác',      'Khác',    7);

-- co_dinh_muc = 0 với món chưa có số liệu định mức trong biểu mẫu (nem, gà, bia hơi)
-- và món không định mức (khăn lạnh, đá). Khi có số liệu thì thêm dinh_muc và đổi về 1.
INSERT INTO mon (id, ma, ten, nhom_mon_id, don_vi_ban, noi_che_bien, thoi_gian_chuan_phut, co_dinh_muc) VALUES
(1,  'M005', 'Lạc rang tỏi',            1, 'đĩa', 'Bếp',       5,  1),   -- thời gian chuẩn (giả định)
(2,  'M012', 'Nem chua rán',            1, 'đĩa', 'Bếp',       10, 0),
(3,  'M015', 'Ngô chiên bơ',            1, 'đĩa', 'Bếp',       8,  1),
(4,  'M021', 'Gà rang muối (nửa con)',  2, 'đĩa', 'Bếp',       20, 0),
(5,  'M034', 'Mực nướng sa tế',         3, 'đĩa', 'Bếp nướng', 15, 1),   -- (giả định 15 phút)
(6,  'M036', 'Ba chỉ nướng',            3, 'đĩa', 'Bếp nướng', 15, 1),   -- (giả định)
(7,  'M041', 'Lẩu thái hải sản',        4, 'nồi', 'Bếp',       12, 1),
(8,  'D001', 'Bia Hà Nội chai 450 ml',  5, 'chai','Bar',       3,  1),
(9,  'D002', 'Bia hơi',                 5, 'cốc', 'Bar',       3,  0),
(10, 'D010', 'Coca-Cola lon',           6, 'lon', 'Bar',       3,  1),
(11, 'D030', 'Đá viên',                 7, 'xô',  'Bar',       3,  0),
(12, 'D031', 'Khăn lạnh',               7, 'cái', 'Bar',       3,  0);

-- Lập phiếu nháp, ghi giá, rồi chủ quán ban hành (phiếu đã ban hành không thêm, sửa dòng giá)
INSERT INTO phieu_ban_hanh_gia (id, so_phieu, hieu_luc_tu, nguoi_lap_id, trang_thai, ghi_chu) VALUES
(1, 'BHG-20261101-01', '2026-11-01 00:00:00', 1, 'Nháp', 'Bảng giá tháng 11/2026');

INSERT INTO gia_ban (phieu_ban_hanh_gia_id, mon_id, gia)
SELECT 1, id, gia FROM (
    SELECT 1 AS id, 35000 AS gia      -- (giả định)
    UNION ALL SELECT 2, 65000  UNION ALL SELECT 3, 50000  UNION ALL SELECT 4, 180000
    UNION ALL SELECT 5, 150000 UNION ALL SELECT 6, 120000 UNION ALL SELECT 7, 280000
    UNION ALL SELECT 8, 18000  UNION ALL SELECT 9, 15000  UNION ALL SELECT 10, 20000
    UNION ALL SELECT 11, 10000 UNION ALL SELECT 12, 3000);

UPDATE phieu_ban_hanh_gia SET trang_thai = 'Đã ban hành' WHERE id = 1;   -- chủ quán ban hành

-- Kho. Ngưỡng cận hạn theo QT-KH-09; mức tối thiểu và giá vốn chưa có trong biểu mẫu là giả định.
INSERT INTO nguyen_lieu (id, ma, ten, loai, dvt_kho, ton_toi_thieu, kiem_ke_hang_ngay, nguong_can_han_ngay) VALUES
(1,  'NL001', 'Bia Hà Nội chai 450 ml',   'Có hạn sử dụng',  'chai', 120, 1, 30),
(2,  'NL002', 'Coca-Cola lon',            'Có hạn sử dụng',  'lon',  48,  1, 30),
(3,  'NL003', 'Tôm sú đông lạnh',         'Có hạn sử dụng',  'kg',   1,   1, 7),
(4,  'NL004', 'Ngô ngọt hạt đông lạnh',   'Có hạn sử dụng',  'kg',   2,   0, 7),
(5,  'NL005', 'Đậu phộng rang túi 500 g', 'Có hạn sử dụng',  'túi',  5,   0, 15),
(6,  'NL006', 'Sa tế',                    'Có hạn sử dụng',  'kg',   0.5, 0, 15),
(7,  'NL007', 'Mực ống tươi',             'Tươi trong ngày', 'kg',   NULL, 1, NULL),
(8,  'NL008', 'Thịt ba chỉ',              'Tươi trong ngày', 'kg',   NULL, 1, NULL),
(9,  'VT001', 'Bóng bay xanh dương',      'Vật tư',          'cái',  50,  0, NULL),
(10, 'VT002', 'Bóng bay trắng',           'Vật tư',          'cái',  50,  0, NULL),
(11, 'VT003', 'Bóng số cỡ lớn',           'Vật tư',          'cái',  5,   0, NULL),
(12, 'VT004', 'Nến bàn',                  'Vật tư',          'cái',  20,  0, NULL),
(13, 'VT005', 'Băng dính hai mặt',        'Vật tư',          'cuộn', 3,   0, NULL);

INSERT INTO quy_doi_dvt (nguyen_lieu_id, dvt_nhap, he_so) VALUES (1, 'két', 24), (2, 'thùng', 24);

INSERT INTO nha_cung_cap (id, ma, ten) VALUES
(1, 'NCC01', 'Mối hàng tươi chợ Long Biên (giả định)'),
(2, 'NCC02', 'Đại lý bia Minh Phát (giả định)'),
(3, 'NCC03', 'Kho đông lạnh Hải Hà (giả định)'),
(4, 'NCC04', 'Cửa hàng đồ trang trí tiệc (giả định)');

INSERT INTO ncc_nguyen_lieu (nha_cung_cap_id, nguyen_lieu_id) VALUES
(1, 7), (1, 8), (2, 1), (2, 2), (3, 3), (3, 4), (3, 5), (4, 9), (4, 10), (4, 11), (4, 12), (4, 13);

-- Định mức (QT-TD-02): bếp trưởng lập, chủ quán duyệt.
-- Mực 0,3 kg và sa tế 20 g theo QT-TD-02; tôm, ngô, thịt, đậu phộng theo ghi chú mẫu 02.
INSERT INTO dinh_muc (mon_id, nguyen_lieu_id, luong_dung, hieu_luc_tu, nguoi_lap_id, nguoi_duyet_id, thoi_diem_duyet) VALUES
(1,  5, 0.5,  '2026-11-01 00:00:00', 11, 1, '2026-10-30 09:00:00'),   -- lạc rang tỏi: 0,5 túi
(3,  4, 0.1,  '2026-11-01 00:00:00', 11, 1, '2026-10-30 09:00:00'),   -- ngô chiên bơ: 100 g
(5,  7, 0.3,  '2026-11-01 00:00:00', 11, 1, '2026-10-30 09:00:00'),   -- mực nướng: 300 g mực
(5,  6, 0.02, '2026-11-01 00:00:00', 11, 1, '2026-10-30 09:00:00'),   --            20 g sa tế
(6,  8, 0.2,  '2026-11-01 00:00:00', 11, 1, '2026-10-30 09:00:00'),   -- ba chỉ nướng: 200 g
(7,  3, 0.1,  '2026-11-01 00:00:00', 11, 1, '2026-10-30 09:00:00'),   -- lẩu thái: 100 g tôm
(8,  1, 1,    '2026-11-01 00:00:00', 11, 1, '2026-10-30 09:00:00'),   -- bia chai 1:1
(10, 2, 1,    '2026-11-01 00:00:00', 11, 1, '2026-10-30 09:00:00');   -- coca lon 1:1

-- Decor (mẫu 06, QT-BG-10). Thời gian chuẩn bị gói Sự kiện chưa có số liệu: 120 phút (giả định).
INSERT INTO goi_decor (id, ma, ten, noi_dung, gia, dat_truoc_toi_thieu_gio, thoi_gian_chuan_bi_phut) VALUES
(1, 'GD01', 'Cơ bản',   'Khăn trải bàn, nến bàn, bóng bay theo bàn',                     300000,  4,  60),
(2, 'GD02', 'Sinh nhật','Khăn trải bàn, nến bàn, bóng bay theo bàn, cổng bóng, bộ chữ',  800000,  24, 60),
(3, 'GD03', 'Sự kiện',  'Như gói Sinh nhật, thêm phông nền và bàn đón khách',            1500000, 48, 120);

-- Danh mục vật tư tiêu hao của gói. Gói Sinh nhật theo phiếu XD-20261115-01; hai gói còn lại (giả định).
INSERT INTO vat_tu_goi (goi_decor_id, nguyen_lieu_id, so_luong_moi_lan) VALUES
(1, 9, 10), (1, 10, 10), (1, 12, 6), (1, 13, 1),
(2, 9, 30), (2, 10, 20), (2, 12, 6), (2, 13, 1),
(3, 9, 60), (3, 10, 40), (3, 12, 12), (3, 13, 2);

-- Hạng mục mẫu để hệ thống tự tạo việc decor. Gói Sinh nhật theo mẫu 06 §4; hai gói còn lại (giả định).
INSERT INTO hang_muc_goi_decor (goi_decor_id, thu_tu, noi_dung) VALUES
(1, 1, 'Khăn trải bàn, nến bàn'),
(1, 2, 'Bóng bay {mau} theo bàn'),
(2, 1, 'Khăn trải bàn màu trắng, nến bàn'),
(2, 2, 'Bóng bay {mau} theo bàn'),
(2, 3, 'Cổng bóng ở cửa phòng'),
(2, 4, 'Bộ chữ dán {chu} trên tường'),
(3, 1, 'Khăn trải bàn màu trắng, nến bàn'),
(3, 2, 'Bóng bay {mau} theo bàn'),
(3, 3, 'Cổng bóng ở cửa phòng'),
(3, 4, 'Bộ chữ dán {chu} trên tường'),
(3, 5, 'Phông nền và bàn đón khách');

INSERT INTO phu_kien_decor (id, ma, ten, gia, nguyen_lieu_id, so_luong_vat_tu) VALUES
(1, 'PK01', 'Bóng số cỡ lớn', 100000, 11, 1);

-- Hóa đơn: chương trình KM-11 và phụ thu (QT-HD-02, 03)
INSERT INTO chuong_trinh_giam_gia (id, ma, ten, loai_giam, muc_giam, hoa_don_toi_thieu, pham_vi, hieu_luc_tu, nguoi_ban_hanh_id) VALUES
(1, 'KM-11', 'Giảm 5% món ăn cho hóa đơn từ 1.000.000 đồng', '%', 5, 1000000, 'Theo nhóm món', '2026-11-01 00:00:00', 1);

INSERT INTO ctgg_nhom_mon (chuong_trinh_giam_gia_id, nhom_mon_id)
SELECT 1, id FROM nhom_mon WHERE loai = 'Món ăn';

-- Chương trình theo từng món (F1.5.10), áp từ 01/12 nên không ảnh hưởng kịch bản 14/11 (giả định)
INSERT INTO chuong_trinh_giam_gia (id, ma, ten, loai_giam, muc_giam, hoa_don_toi_thieu, pham_vi, gio_tu, gio_den, thu_ap_dung, hieu_luc_tu, nguoi_ban_hanh_id) VALUES
(2, 'KM-12', 'Giảm 10% lẩu thái và gà rang muối 14:00–17:00 ngày thường', '%', 10, 0, 'Theo món', '14:00', '17:00', '23456', '2026-12-01 00:00:00', 1);
INSERT INTO ctgg_mon (chuong_trinh_giam_gia_id, mon_id)
SELECT 2, id FROM mon WHERE ma IN ('M041', 'M021');

INSERT INTO phu_thu (id, ma, ten, loai, cach_tinh, gia_tri) VALUES
(1, 'PT01', 'Phụ thu phòng riêng', 'Phòng riêng', '%', 10),   -- (giả định)
(2, 'PT02', 'Phụ thu ngày lễ',     'Ngày lễ',     '%', 10);   -- (giả định)

INSERT INTO ngay_le (ngay, ten, phu_thu_id) VALUES
('2026-09-02', 'Quốc khánh',      2),
('2027-01-01', 'Tết Dương lịch',  2);

-- Khách hàng thân thiết (QT-KQ-03..05; các mức là giả định)
INSERT INTO chinh_sach_diem (id, so_tien_moi_diem, han_diem_thang, so_thang_xet_hang, ngay_xet_hang, hieu_luc_tu, nguoi_ban_hanh_id) VALUES
(1, 10000, 12, 12, 1, '2026-11-01', 1);

INSERT INTO mau_voucher (id, ma, ten, loai_giam, muc_giam, giam_toi_da, hoa_don_toi_thieu, pham_vi, so_ngay_hieu_luc, nguon, so_diem_doi, nguoi_ban_hanh_id) VALUES
(1, 'MV01', 'Đổi 100 điểm lấy voucher 50.000',      'Số tiền', 50000,  NULL,   300000, 'Tất cả', 30, 'Đổi điểm', 100,  1),
(2, 'MV02', 'Voucher sinh nhật giảm 10%',           '%',       10,     100000, 0,      'Tất cả', 30, 'Sinh nhật', NULL, 1),
(3, 'MV03', 'Voucher lên hạng Bạc 50.000',          'Số tiền', 50000,  NULL,   300000, 'Tất cả', 30, 'Lên hạng', NULL, 1),
(4, 'MV04', 'Voucher lên hạng Vàng 100.000',        'Số tiền', 100000, NULL,   500000, 'Tất cả', 30, 'Lên hạng', NULL, 1),
(5, 'MV05', 'Khách quen lâu chưa quay lại 50.000',  'Số tiền', 50000,  NULL,   300000, 'Tất cả', 14, 'Đợt phát', NULL, 1);

INSERT INTO hang_thanh_vien (id, ma, ten, la_khach_quen, thu_tu) VALUES
(1, 'TV',   'Thành viên', 0, 1),
(2, 'BAC',  'Bạc',        1, 2),
(3, 'VANG', 'Vàng',       1, 3);

-- Ngưỡng hạng của chính sách 01/11/2026 (F1.8.7)
INSERT INTO nguong_hang (chinh_sach_diem_id, hang_thanh_vien_id, chi_tieu_toi_thieu, mau_voucher_len_hang_id) VALUES
(1, 1, 0,        NULL),
(1, 2, 5000000,  3),
(1, 3, 20000000, 4);

-- Một tài khoản khách mẫu để thử chức năng (không có trong biểu mẫu)
INSERT INTO tai_khoan_khach (id, ma_thanh_vien, sdt, ho_ten, mat_khau_bam, dong_y_dieu_khoan_luc, kenh_tao, ngay_dang_ky, trang_thai, hang_thanh_vien_id) VALUES
(1, 'TV-000001', '0900000001', 'Khách mẫu', 'CHUA_DAT_MAT_KHAU', '2026-11-01 12:00:00', 'Tự đăng ký', '2026-11-01 12:00:00', 'Hoạt động', 1);

-- =====================================================================
-- PHẦN 2. KỊCH BẢN (theo trình tự thời gian)
-- =====================================================================

-- ---------------------------------------------------------------------
-- 2.1. Lịch ca tuần 09/11–15/11/2026 (mẫu 04), trích các dòng có trong biểu mẫu
-- ---------------------------------------------------------------------
INSERT INTO lich_ca_tuan (id, tuan_bat_dau, nguoi_lap_id, thoi_diem_lap, trang_thai, nguoi_duyet_id, thoi_diem_duyet) VALUES
(1, '2026-11-09', 2, '2026-11-06 15:00:00', 'Đã duyệt', 1, '2026-11-06 18:30:00');

INSERT INTO phan_ca (id, nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id, vai_thu_ngan, khu_vuc_id) VALUES
-- 10/11 và 12/11: người tiếp nhận đặt phòng P02, thu cọc, sửa yêu cầu decor
(1,  4,  '2026-11-10', 1, 3, 'Cả hai',        NULL),   -- Vũ Thị Ngân, ca A
(2,  3,  '2026-11-10', 1, 2, NULL,            NULL),   -- Bùi Thanh Sơn, ca A
(3,  3,  '2026-11-12', 1, 2, NULL,            NULL),
-- 14/11: lịch gốc của Long (B) và Trang (A) trước khi đổi ca
(4,  9,  '2026-11-14', 2, 4, NULL,            1),      -- Hoàng Đức Long, ca B
(5,  8,  '2026-11-14', 1, 4, NULL,            1);      -- Phạm Thu Trang, ca A

-- Đổi ca DOICA-20261114-01 (QT-NV-05): Long nhận ca A, Trang nhận ca B
INSERT INTO phieu_doi_ca (id, so_phieu, phan_ca_xin_id, nguoi_nhan_id, phan_ca_nhan_id, ly_do, trang_thai, thoi_diem_lap, nguoi_duyet_id, thoi_diem_duyet) VALUES
(1, 'DOICA-20261114-01', 4, NULL, 5, 'Long có việc gia đình buổi tối', 'Đã duyệt', '2026-11-12 09:00:00', 2, '2026-11-12 10:00:00');
UPDATE phan_ca SET trang_thai = 'Đã đổi' WHERE id IN (4, 5);

INSERT INTO phan_ca (id, nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id, vai_thu_ngan, khu_vuc_id) VALUES
(6,  9,  '2026-11-14', 1, 4, NULL,            1),      -- Long, ca A, tầng 1 (sau đổi ca)
(7,  8,  '2026-11-14', 2, 4, NULL,            1),      -- Trang, ca B, tầng 1 (sau đổi ca)
(8,  7,  '2026-11-14', 2, 4, NULL,            1),      -- Trần Văn Nam, ca B, tầng 1
(9,  10, '2026-11-14', 2, 4, NULL,            2),      -- Nguyễn Thị Mai, ca B, sân
(10, 4,  '2026-11-14', 1, 3, 'Cả hai',        NULL),   -- Vũ Thị Ngân, ca A
(11, 5,  '2026-11-14', 2, 3, 'Phụ trách bàn', NULL),   -- Đặng Thu Hằng, ca B
(12, 6,  '2026-11-14', 2, 3, 'Thanh toán',    NULL),   -- Lê Thị Hoa, ca B
(13, 3,  '2026-11-14', 1, 2, NULL,            NULL),   -- Bùi Thanh Sơn, quản lý ca A
(14, 2,  '2026-11-14', 2, 2, NULL,            NULL),   -- Đỗ Minh Tuấn, quản lý ca B
(15, 12, '2026-11-14', 2, 7, NULL,            NULL),   -- Ngô Thị Lan, pha chế ca B
(16, 11, '2026-11-14', 4, 5, NULL,            NULL),   -- bếp trưởng, ca bếp trưởng
(17, 13, '2026-11-14', 3, 8, NULL,            NULL),   -- Vũ Văn Hải, ca kho
-- 15/11: tiệc phòng P02
(18, 6,  '2026-11-15', 2, 3, 'Thanh toán',    NULL),
(19, 2,  '2026-11-15', 2, 2, NULL,            NULL),
(20, 10, '2026-11-15', 2, 4, NULL,            2),
(21, 8,  '2026-11-15', 2, 4, NULL,            1),
(22, 7,  '2026-11-15', 2, 4, NULL,            1);

-- Lượt trực máy (QT-NV-07). Biểu mẫu không ghi cách giao máy nên giờ nhận, giao là giả định;
-- chỉ giữ đúng người đã lập chứng từ: Hằng xếp B05 lúc 18:40, Hoa lập hóa đơn 21:46 và chốt ca 00:40.
INSERT INTO luot_truc_may (thiet_bi_id, nhan_vien_id, can_cu, gio_nhan, gio_giao) VALUES
(1, 4,  'Lịch ca', '2026-11-14 10:00:00', '2026-11-14 16:00:00'),   -- máy thu ngân: Vũ Thị Ngân, ca A
(1, 5,  'Lịch ca', '2026-11-14 16:00:00', '2026-11-14 21:45:00'),   -- Đặng Thu Hằng, phụ trách bàn
(1, 6,  'Lịch ca', '2026-11-14 21:45:00', '2026-11-15 00:45:00'),   -- Lê Thị Hoa, thanh toán
(2, 9,  'Lịch ca', '2026-11-14 10:00:00', '2026-11-14 16:00:00'),   -- máy tính bảng tầng 1: Hoàng Đức Long
(2, 7,  'Lịch ca', '2026-11-14 16:00:00', '2026-11-15 00:14:00'),   -- Trần Văn Nam
(3, 10, 'Lịch ca', '2026-11-14 16:00:00', '2026-11-15 00:02:00'),   -- máy tính bảng sân: Nguyễn Thị Mai
(5, 11, 'Lịch ca', '2026-11-14 14:00:00', '2026-11-14 23:45:00'),   -- màn hình bếp: bếp trưởng
(6, 12, 'Lịch ca', '2026-11-14 16:00:00', '2026-11-15 00:50:00'),   -- màn hình quầy bar: Ngô Thị Lan
(7, 13, 'Lịch ca', '2026-11-14 07:00:00', '2026-11-14 15:00:00'),   -- máy kho: Vũ Văn Hải
(1, 6,  'Lịch ca', '2026-11-15 16:00:00', '2026-11-15 22:45:00'),   -- 15/11 máy thu ngân: Lê Thị Hoa
(2, 8,  'Lịch ca', '2026-11-15 16:00:00', '2026-11-15 23:00:00');   -- 15/11 máy tính bảng tầng 1: Phạm Thu Trang

-- Chấm công 14/11 (mẫu 04 §4). gio_cong_phut theo QT-NV-03.
INSERT INTO cham_cong (phan_ca_id, gio_vao_he_thong, gio_ra_he_thong, gio_vao, gio_ra, la_bo_sung,
                       nguoi_bo_sung_id, ly_do_bo_sung, thoi_diem_bo_sung,
                       di_muon_phut, lam_them_phut, lam_them_da_xac_nhan, gio_cong_phut) VALUES
(8,  '2026-11-14 16:12:00', '2026-11-15 00:14:00', '2026-11-14 16:12:00', '2026-11-15 00:14:00', 0, NULL, NULL, NULL, 12, 14, 0, 468),
(7,  '2026-11-14 15:55:00', '2026-11-15 00:05:00', '2026-11-14 15:55:00', '2026-11-15 00:05:00', 0, NULL, NULL, NULL, 0,  5,  0, 480),
(6,  '2026-11-14 09:58:00', '2026-11-14 16:03:00', '2026-11-14 09:58:00', '2026-11-14 16:03:00', 0, NULL, NULL, NULL, 0,  3,  0, 360),
-- Lê Thị Hoa có tên trong danh sách đóng quán: làm thêm tính đến 00:40 khi chốt ca xong
(12, '2026-11-14 15:50:00', '2026-11-15 00:45:00', '2026-11-14 15:50:00', '2026-11-15 00:45:00', 0, NULL, NULL, NULL, 0,  40, 1, 520),
-- Nguyễn Thị Mai quên chấm vào, quản lý ca bổ sung
(9,  NULL,                  '2026-11-15 00:02:00', '2026-11-14 16:00:00', '2026-11-15 00:02:00', 1, 2, 'Có mặt từ đầu ca, có camera', '2026-11-14 20:00:00', 0, 2, 0, 480);

-- ---------------------------------------------------------------------
-- 2.2. Tồn đầu kỳ (khởi tạo hệ thống, sáng 14/11) theo mẫu 02 §2
-- ---------------------------------------------------------------------
INSERT INTO lo_hang (nguyen_lieu_id, ma_lo, dong_nhap_id, han_su_dung, so_luong_nhap, trang_thai) VALUES
(1, 'BHN-260926', NULL, '2027-03-20', 240, 'Bình thường'),
(2, 'COC-261020', NULL, '2026-12-05', 60,  'Cận hạn'),      -- còn 21 ngày ≤ 30
(3, 'TOM-261110', NULL, '2026-12-10', 0.6, 'Bình thường'),
(4, 'NGO-261030', NULL, '2026-11-30', 4.0, 'Bình thường'),
(5, 'DP-260813',  NULL, '2026-11-13', 2,   'Hết hạn'),      -- khóa từ đầu ngày 14/11
(5, 'DP-261101',  NULL, '2027-02-10', 10,  'Bình thường'),
(6, 'ST-261001',  NULL, '2027-04-01', 2,   'Bình thường');  -- sa tế (giả định)

-- Giá vốn: bia 290.000/két = 12.083,33/chai; coca 220.000/thùng; tôm 380.000/kg (mẫu 02);
-- ngô, đậu phộng (70.000/2 túi), sa tế và vật tư là giả định.
INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von) VALUES
('2026-11-14 06:00:00', '2026-11-14', 1,  'BHN-260926', 'Tồn đầu kỳ', 240, 12083.33),
('2026-11-14 06:00:00', '2026-11-14', 2,  'COC-261020', 'Tồn đầu kỳ', 60,  9166.67),
('2026-11-14 06:00:00', '2026-11-14', 3,  'TOM-261110', 'Tồn đầu kỳ', 0.6, 380000),
('2026-11-14 06:00:00', '2026-11-14', 4,  'NGO-261030', 'Tồn đầu kỳ', 4.0, 40000),
('2026-11-14 06:00:00', '2026-11-14', 5,  'DP-260813', 'Tồn đầu kỳ', 2,   35000),
('2026-11-14 06:00:00', '2026-11-14', 5,  'DP-261101', 'Tồn đầu kỳ', 10,  35000),
('2026-11-14 06:00:00', '2026-11-14', 6,  'ST-261001', 'Tồn đầu kỳ', 2,   120000),
('2026-11-14 06:00:00', '2026-11-14', 9,  NULL, 'Tồn đầu kỳ', 200, 2000),
('2026-11-14 06:00:00', '2026-11-14', 10, NULL, 'Tồn đầu kỳ', 200, 2000),
('2026-11-14 06:00:00', '2026-11-14', 11, NULL, 'Tồn đầu kỳ', 10,  30000),
('2026-11-14 06:00:00', '2026-11-14', 12, NULL, 'Tồn đầu kỳ', 50,  5000),
('2026-11-14 06:00:00', '2026-11-14', 13, NULL, 'Tồn đầu kỳ', 10,  15000);

-- ---------------------------------------------------------------------
-- 2.3. Hủy lô đậu phộng hết hạn HH-20261114-01 (mẫu 02 §4, QT-KH-10)
-- ---------------------------------------------------------------------
INSERT INTO phieu_xuat (id, so_phieu, loai, ngay_kd, thoi_diem_lap, nguoi_lap_id, ly_do) VALUES
(1, 'HH-20261114-01', 'Hủy hết hạn', '2026-11-14', '2026-11-14 07:20:00', 13, 'Lô DP-260813 hết hạn 13/11/2026');
INSERT INTO dong_xuat (id, phieu_xuat_id, nguyen_lieu_id, ma_lo, so_luong, gia_von) VALUES
(1, 1, 5, 'DP-260813', 2, 35000);                                           -- 70.000 đồng
-- Quản lý ca A xác nhận lúc 10:05 khi vào ca; lúc đó mới ghi sổ cái
UPDATE phieu_xuat SET trang_thai = 'Đã xác nhận', nguoi_xac_nhan_id = 3, thoi_diem_xac_nhan = '2026-11-14 10:05:00' WHERE id = 1;
INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von, dong_xuat_id, nhan_vien_id) VALUES
('2026-11-14 10:05:00', '2026-11-14', 5, 'DP-260813', 'Xuất hủy', -2, 35000, 1, 3);

-- ---------------------------------------------------------------------
-- 2.4. Nhập kho sáng 14/11 (mẫu 02 §1). Sau mỗi dòng nhập: tạo lô (hàng có hạn
-- sử dụng) và ghi giao dịch Nhập; trigger tự tính giá vốn bình quân.
-- ---------------------------------------------------------------------
INSERT INTO phieu_nhap (id, so_phieu, ngay_kd, thoi_diem, nha_cung_cap_id, nguoi_lap_id) VALUES
(1, 'PN-20261114-01', '2026-11-14', '2026-11-14 07:35:00', 1, 13),
(2, 'PN-20261114-02', '2026-11-14', '2026-11-14 08:10:00', 2, 13),
(3, 'PN-20261114-03', '2026-11-14', '2026-11-14 08:30:00', 3, 13);

INSERT INTO dong_nhap (id, phieu_nhap_id, nguyen_lieu_id, dvt_nhap, so_luong_giao, so_luong_tra_lai, he_so_quy_doi, don_gia, ghi_chu) VALUES
(1, 1, 7, 'kg',    2.5, 0.4, 1,  280000, '0,4 kg không đạt, trả ngay (QT-KH-02)'),
(2, 1, 8, 'kg',    5.0, 0,   1,  140000, NULL),
(3, 2, 1, 'két',   5,   0,   24, 300000, NULL),
(4, 2, 2, 'thùng', 2,   0,   24, 220000, NULL),
(5, 3, 3, 'kg',    3.0, 0,   1,  380000, NULL);

-- Bếp và bar xác nhận đã nhận hàng của trạm mình khi vào ca (F1.4.4). Giờ xác nhận giả định:
-- bếp trưởng vào ca 14:00, pha chế vào ca B 16:00.
UPDATE dong_nhap SET nguoi_nhan_id = 11, thoi_diem_nhan = '2026-11-14 14:05:00' WHERE id IN (1, 2, 5);
UPDATE dong_nhap SET nguoi_nhan_id = 12, thoi_diem_nhan = '2026-11-14 16:10:00' WHERE id IN (3, 4);

INSERT INTO lo_hang (nguyen_lieu_id, ma_lo, dong_nhap_id, han_su_dung, so_luong_nhap) VALUES
(1, 'BHN-261114', 3, '2027-10-05', 120),
(2, 'COC-261114', 4, '2027-06-20', 48),
(3, 'TOM-261114', 5, '2027-02-14', 3.0);

-- gia_von theo ĐVT kho = đơn giá nhập ÷ hệ số quy đổi
INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von, dong_nhap_id, nhan_vien_id) VALUES
('2026-11-14 07:35:00', '2026-11-14', 7, NULL, 'Nhập', 2.1, 280000,               1, 13),
('2026-11-14 07:35:00', '2026-11-14', 8, NULL, 'Nhập', 5.0, 140000,               2, 13),
('2026-11-14 08:10:00', '2026-11-14', 1, 'BHN-261114', 'Nhập', 120, 12500,                3, 13),
('2026-11-14 08:10:00', '2026-11-14', 2, 'COC-261114', 'Nhập', 48,  round(220000.0 / 24, 2), 4, 13),
('2026-11-14 08:30:00', '2026-11-14', 3, 'TOM-261114', 'Nhập', 3.0, 380000,               5, 13);

UPDATE ncc_nguyen_lieu SET gia_gan_nhat = 280000 WHERE nha_cung_cap_id = 1 AND nguyen_lieu_id = 7;
UPDATE ncc_nguyen_lieu SET gia_gan_nhat = 140000 WHERE nha_cung_cap_id = 1 AND nguyen_lieu_id = 8;
UPDATE ncc_nguyen_lieu SET gia_gan_nhat = 300000 WHERE nha_cung_cap_id = 2 AND nguyen_lieu_id = 1;
UPDATE ncc_nguyen_lieu SET gia_gan_nhat = 220000 WHERE nha_cung_cap_id = 2 AND nguyen_lieu_id = 2;
UPDATE ncc_nguyen_lieu SET gia_gan_nhat = 380000 WHERE nha_cung_cap_id = 3 AND nguyen_lieu_id = 3;

-- ---------------------------------------------------------------------
-- 2.5. Bàn B05 (mẫu 01, 03)
-- ---------------------------------------------------------------------

-- 18:40 Thu ngân phụ trách bàn xếp B05, mở order (giao dịch 7.1)
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1, 'OD-20261114-031', '2026-11-14', 5, 4, '2026-11-14 18:40:00', 5);
INSERT INTO lich_su_ban_order (don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id) VALUES
(1, 'Mở bàn', 5, '2026-11-14 18:40:00', 5);
UPDATE ban SET trang_thai = 'Đang phục vụ' WHERE id = 5;
INSERT INTO thong_bao (nhan_vien_id, loai, noi_dung, bang_lien_quan, ban_ghi_lien_quan_id, thoi_diem, da_doc) VALUES
(7, 'Bàn mới', 'Bàn B05, 4 khách', 'don_goi_mon', 1, '2026-11-14 18:41:00', 1);

-- 18:44 và 18:45 Phục vụ gửi món (giao dịch 7.2): dòng order + giữ tồn
INSERT INTO dong_order (id, don_goi_mon_id, mon_id, so_luong_goi, gia_luc_goi, ghi_chu, nguoi_goi_id, thoi_diem_goi, han_ra_mon, trang_thai) VALUES
(1, 1, 8,  24, 18000,  '1 két, lấy lạnh', 7, '2026-11-14 18:44:00', '2026-11-14 18:47:00', 'Chờ làm'),
(2, 1, 12, 4,  3000,   NULL,              7, '2026-11-14 18:44:00', '2026-11-14 18:47:00', 'Chờ làm'),
(3, 1, 11, 2,  10000,  NULL,              7, '2026-11-14 18:44:00', '2026-11-14 18:47:00', 'Chờ làm'),
(4, 1, 7,  1,  280000, 'Ít cay',          7, '2026-11-14 18:45:00', '2026-11-14 18:57:00', 'Chờ làm'),
(5, 1, 4,  1,  180000, NULL,              7, '2026-11-14 18:45:00', '2026-11-14 19:05:00', 'Chờ làm'),
(6, 1, 2,  2,  65000,  NULL,              7, '2026-11-14 18:45:00', '2026-11-14 18:55:00', 'Chờ làm');
INSERT INTO giu_ton (dong_order_id, nguyen_lieu_id, luong_moi_don_vi, luong_giu, thoi_diem_giu) VALUES
(1, 1, 1,   24,  '2026-11-14 18:44:00'),
(4, 3, 0.1, 0.1, '2026-11-14 18:45:00');

-- Bếp, bar cập nhật trạng thái (giờ phục vụ = giờ xong + 1 phút, giả định)
UPDATE dong_order SET trang_thai = 'Đã phục vụ', thoi_diem_bat_dau = '2026-11-14 18:44:00',
       thoi_diem_xong = '2026-11-14 18:46:00', thoi_diem_phuc_vu = '2026-11-14 18:47:00', nguoi_phuc_vu_id = 7 WHERE id IN (1, 2, 3);
UPDATE dong_order SET trang_thai = 'Đã phục vụ', thoi_diem_bat_dau = '2026-11-14 18:47:00',
       thoi_diem_xong = '2026-11-14 18:56:00', thoi_diem_phuc_vu = '2026-11-14 18:57:00', nguoi_phuc_vu_id = 7 WHERE id = 4;
UPDATE dong_order SET trang_thai = 'Đã phục vụ', thoi_diem_bat_dau = '2026-11-14 18:46:00',
       thoi_diem_xong = '2026-11-14 18:55:00', thoi_diem_phuc_vu = '2026-11-14 18:56:00', nguoi_phuc_vu_id = 7 WHERE id = 6;
-- Gà rang muối trễ 1 phút: đỏ lúc 19:05, quản lý ca được báo
INSERT INTO thong_bao (nhan_vien_id, loai, noi_dung, bang_lien_quan, ban_ghi_lien_quan_id, thoi_diem, da_doc) VALUES
(2, 'Món trễ hạn', 'B05 · Gà rang muối quá hạn ra món 19:05', 'dong_order', 5, '2026-11-14 19:05:00', 1);
UPDATE dong_order SET trang_thai = 'Đã phục vụ', thoi_diem_bat_dau = '2026-11-14 18:48:00',
       thoi_diem_xong = '2026-11-14 19:06:00', thoi_diem_phuc_vu = '2026-11-14 19:07:00', nguoi_phuc_vu_id = 7 WHERE id = 5;

-- 19:55 và 20:10 gọi thêm ngô chiên bơ (lần 2 là khách gọi trùng)
INSERT INTO dong_order (id, don_goi_mon_id, mon_id, so_luong_goi, gia_luc_goi, ghi_chu, nguoi_goi_id, thoi_diem_goi, han_ra_mon, trang_thai) VALUES
(7, 1, 3, 1, 50000, NULL,              7, '2026-11-14 19:55:00', '2026-11-14 20:03:00', 'Chờ làm'),
(8, 1, 3, 1, 50000, 'Khách gọi trùng', 7, '2026-11-14 20:10:00', '2026-11-14 20:18:00', 'Chờ làm');
INSERT INTO giu_ton (dong_order_id, nguyen_lieu_id, luong_moi_don_vi, luong_giu, thoi_diem_giu) VALUES
(7, 4, 0.1, 0.1, '2026-11-14 19:55:00'),
(8, 4, 0.1, 0.1, '2026-11-14 20:10:00');
UPDATE dong_order SET trang_thai = 'Đã phục vụ', thoi_diem_bat_dau = '2026-11-14 19:57:00',
       thoi_diem_xong = '2026-11-14 20:03:00', thoi_diem_phuc_vu = '2026-11-14 20:04:00', nguoi_phuc_vu_id = 7 WHERE id = 7;
UPDATE dong_order SET trang_thai = 'Đã xong', thoi_diem_bat_dau = '2026-11-14 20:12:00',
       thoi_diem_xong = '2026-11-14 20:17:00' WHERE id = 8;

-- 20:22 Hủy sau chế biến dòng 8, quản lý ca duyệt (giao dịch 7.3)
INSERT INTO huy_mon (id, dong_order_id, so_luong, giai_doan, ly_do, nguoi_de_nghi_id, thoi_diem_de_nghi, trang_thai) VALUES
(1, 8, 1, 'Sau chế biến', 'Khách gọi trùng, món đã làm xong khi phát hiện', 7, '2026-11-14 20:22:00', 'Chờ duyệt');
UPDATE huy_mon SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-14 20:22:00' WHERE id = 1;
-- Trigger đã cộng dong_order.so_luong_huy = 1 theo huy_mon; dòng chuyển Hủy sau chế biến
UPDATE dong_order SET trang_thai = 'Hủy sau chế biến' WHERE id = 8;
-- Lượng giữ chuyển thành xuất hao hụt: cập nhật giữ tồn TRƯỚC, rồi mới ghi sổ cái
UPDATE giu_ton SET luong_da_xuat = 0.1 WHERE dong_order_id = 8 AND nguyen_lieu_id = 4;
INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von, huy_mon_id, nhan_vien_id)
SELECT '2026-11-14 20:22:00', '2026-11-14', 4, 'NGO-261030', 'Xuất hao hụt', -0.1, gia_von_binh_quan, 1, 2
  FROM nguyen_lieu WHERE id = 4;
UPDATE huy_mon SET gia_tri_hao_hut = (SELECT CAST(round(0.1 * gia_von_binh_quan) AS INTEGER) FROM nguyen_lieu WHERE id = 4)
 WHERE id = 1;

-- 20:31 Mực hết tồn khả dụng do bàn S02 giữ đĩa cuối (bàn S02 không có trong seed)
INSERT INTO nhat_ky_het_ton (nguyen_lieu_id, ngay_kd, thoi_diem_het) VALUES (7, '2026-11-14', '2026-11-14 20:31:00');
UPDATE mon SET trang_thai = 'Tạm ngưng', ly_do_tam_ngung = 'Hết tồn' WHERE id = 5;
INSERT INTO nhat_ky_trang_thai_mon (mon_id, trang_thai_cu, trang_thai_moi, nguyen_nhan, thoi_diem) VALUES
(5, 'Đang bán', 'Tạm ngưng', 'Hết tồn', '2026-11-14 20:31:00');

-- 20:38 B05 gọi mực nướng sa tế: bị chặn
INSERT INTO nhat_ky_goi_bi_chan (ngay_kd, thoi_diem, don_goi_mon_id, mon_id, so_luong_goi, so_phan_con_lai, nguon, nhan_vien_id) VALUES
('2026-11-14', '2026-11-14 20:38:00', 1, 5, 1, 0, 'Phục vụ', 7);

-- 21:44 Khách trả 3 chai bia chưa mở (giao dịch 7.4)
-- Trigger cộng dong_order.so_luong_tra_lai = 3 theo tra_lai_do_uong
INSERT INTO tra_lai_do_uong (dong_order_id, so_luong, thoi_diem, nguoi_ghi_id) VALUES (1, 3, '2026-11-14 21:44:00', 7);
UPDATE giu_ton SET luong_da_tra = 3 WHERE dong_order_id = 1 AND nguyen_lieu_id = 1;

-- 21:45 Phục vụ yêu cầu thanh toán; 21:46 thu ngân lập hóa đơn tạm (giao dịch 7.6)
UPDATE ban SET trang_thai = 'Chờ thanh toán' WHERE id = 5;
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, thu_tu_tach, ngay_kd, so_khach,
                     phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1, 'HD-20261114-0047', 1, 1, '2026-11-14', 4, 7, 6, '2026-11-14 21:46:00');
-- KM-11 giảm 5% món ăn = 32.000, phân bổ theo tỷ lệ giá trị cho 4 dòng món ăn
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo) VALUES
(1, 1, 4, 1,  1, 14000),                -- đơn giá = giá lúc gọi 280.000
(2, 1, 5, 1,  1, 9000),                 -- 180.000
(3, 1, 6, 2,  1, 6500),                 -- 65.000
(4, 1, 7, 1,  1, 2500),                 -- 50.000
(5, 1, 1, 21, 0, 0),                    -- 18.000
(6, 1, 2, 4,  0, 0),                    -- 3.000
(7, 1, 3, 2,  0, 0);                    -- 10.000
UPDATE hoa_don SET chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 32000,
       so_lan_in = 1 WHERE id = 1;

-- 21:50 Thanh toán (giao dịch 7.7): ghi các khoản trước, rồi mới chuyển Đã thanh toán
INSERT INTO khoan_thanh_toan (hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(1, 1, 500000, 500000, NULL,           '2026-11-14 21:50:00', 6),
(1, 2, 518000, NULL,   'FT26318-0047', '2026-11-14 21:50:00', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 21:50:00', phan_ca_id = 12
 WHERE id = 1 AND trang_thai = 'Tạm';
-- Xuất bán theo định mức, lô hết hạn trước xuất trước (QT-KH-03, 08)
UPDATE giu_ton SET luong_da_xuat = 21  WHERE dong_order_id = 1 AND nguyen_lieu_id = 1;
UPDATE giu_ton SET luong_da_xuat = 0.1 WHERE dong_order_id = 4 AND nguyen_lieu_id = 3;
UPDATE giu_ton SET luong_da_xuat = 0.1 WHERE dong_order_id = 7 AND nguyen_lieu_id = 4;
INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von, dong_hoa_don_id, nhan_vien_id)
SELECT '2026-11-14 21:50:00', '2026-11-14', 1, 'BHN-260926', 'Xuất bán', -21,  gia_von_binh_quan, 5, 6 FROM nguyen_lieu WHERE id = 1
UNION ALL
SELECT '2026-11-14 21:50:00', '2026-11-14', 3, 'TOM-261110', 'Xuất bán', -0.1, gia_von_binh_quan, 1, 6 FROM nguyen_lieu WHERE id = 3
UNION ALL
SELECT '2026-11-14 21:50:00', '2026-11-14', 4, 'NGO-261030', 'Xuất bán', -0.1, gia_von_binh_quan, 4, 6 FROM nguyen_lieu WHERE id = 4;
-- Đóng order, bàn chờ dọn; 21:56 phục vụ báo dọn xong
UPDATE don_goi_mon SET trang_thai = 'Đã đóng', ly_do_dong = 'Thanh toán', thoi_diem_dong = '2026-11-14 21:50:00',
       phien_ban = phien_ban + 1 WHERE id = 1;
UPDATE ban SET trang_thai = 'Chờ dọn' WHERE id = 5;
UPDATE ban SET trang_thai = 'Trống'   WHERE id = 5;

-- ---------------------------------------------------------------------
-- 2.6. Đóng quán ngày 14/11 (mẫu 02, 03, 04, 05)
-- ---------------------------------------------------------------------

-- 23:30 Danh sách đóng quán (QT-NV-04)
INSERT INTO danh_sach_dong_quan (id, ngay_kd, nguoi_lap_id, thoi_diem_lap) VALUES
(1, '2026-11-14', 2, '2026-11-14 23:30:00');
INSERT INTO dong_dong_quan (danh_sach_dong_quan_id, nhan_vien_id, viec_duoc_giao, gio_xong) VALUES
(1, 2,  'Kiểm kê',                 '2026-11-15 00:55:00'),
(1, 2,  'Duyệt và chốt báo cáo',   '2026-11-15 00:55:00'),
(1, 6,  'Thanh toán bàn cuối',     '2026-11-15 00:40:00'),
(1, 6,  'Chốt ca',                 '2026-11-15 00:40:00'),
(1, 12, 'Kiểm kê',                 '2026-11-15 00:50:00'),
(1, 11, 'Hủy hàng tươi cuối ngày', '2026-11-14 23:45:00');

-- 23:45 Hủy hàng tươi cuối ngày HC-20261114-01: thịt ba chỉ 0,4 kg (QT-KH-11)
INSERT INTO phieu_xuat (id, so_phieu, loai, ngay_kd, thoi_diem_lap, nguoi_lap_id, ly_do) VALUES
(2, 'HC-20261114-01', 'Hủy hàng tươi cuối ngày', '2026-11-14', '2026-11-14 23:45:00', 11, 'Hàng tươi còn lại sau khi đóng bếp');
INSERT INTO dong_xuat (id, phieu_xuat_id, nguyen_lieu_id, ma_lo, so_luong, gia_von) VALUES
(2, 2, 8, NULL, 0.4, 140000);                                     -- 56.000 đồng
UPDATE phieu_xuat SET trang_thai = 'Đã xác nhận', nguoi_xac_nhan_id = 2, thoi_diem_xac_nhan = '2026-11-14 23:50:00' WHERE id = 2;
INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von, dong_xuat_id, nhan_vien_id) VALUES
('2026-11-14 23:50:00', '2026-11-14', 8, NULL, 'Xuất hủy', -0.4, 140000, 2, 2);

-- Chốt ca thu ngân (QT-HD-07). Số liệu là tổng cả ca, chụp theo mẫu 03.
-- Ca A: tiền đầu ca 2.000.000 và giờ chốt là giả định.
-- Số hệ thống, tiền mặt hệ thống và chênh lệch đọc qua v_dong_chot_ca, v_phieu_chot_ca:
-- ca A tiền mặt 3.500.000, ca B tiền mặt hệ thống 19.700.000, thực tế 19.680.000 (thiếu 20.000).
-- Phiếu lập ở Chờ nhận, ghi các dòng, rồi quản lý ca nhận (phiếu đã nhận không sửa).
INSERT INTO phieu_chot_ca (id, so_phieu, phan_ca_id, ngay_kd, tien_dau_ca, so_hoa_don,
                           ly_do_chenh_lech, da_bao_chu_quan, thoi_diem_chot) VALUES
(1, 'CC-20261114-01', 10, '2026-11-14', 2000000, 14, NULL, 0, '2026-11-14 16:05:00'),
(2, 'CC-20261114-02', 12, '2026-11-14', 2000000, 48, 'Thiếu 20.000 đồng, nghi trả thừa tiền lẻ giờ cao điểm', 0,
    '2026-11-15 00:40:00');
INSERT INTO dong_chot_ca (phieu_chot_ca_id, phuong_thuc_tt_id, thu_hoa_don, hoan_tien, thu_coc, hoan_coc, so_thuc_te) VALUES
(1, 1, 1500000,  0,      0, 0, 3500000),
(1, 2, 5550000,  0,      0, 0, 5550000),
(1, 3, 600000,   0,      0, 0, 600000),
(2, 1, 17850000, 150000, 0, 0, 19680000),
(2, 2, 21400000, 0,      0, 0, 21400000),
(2, 3, 1900000,  0,      0, 0, 1900000);
UPDATE phieu_chot_ca SET trang_thai = 'Đã nhận', nguoi_nhan_id = 3, thoi_diem_nhan = '2026-11-14 16:10:00' WHERE id = 1;
UPDATE phieu_chot_ca SET trang_thai = 'Đã nhận', nguoi_nhan_id = 2, thoi_diem_nhan = '2026-11-15 00:40:00' WHERE id = 2;

-- Kiểm kê cuối ngày lúc 00:50 ngày 15/11, thuộc ngày kinh doanh 14/11 (mẫu 02 §3).
-- ton_so_sach là số chụp theo biểu mẫu (cả ngày), không phải số trong seed.
INSERT INTO bien_ban_kiem_ke (id, so_bien_ban, ngay_kd, loai, thoi_diem_bat_dau, nguoi_lap_id, nguoi_ra_soat_id, thoi_diem_ra_soat) VALUES
(1, 'KK-20261114-01', '2026-11-14', 'Cuối ngày', '2026-11-15 00:50:00', 2, 13, '2026-11-15 07:10:00');
INSERT INTO dong_kiem_ke (id, bien_ban_kiem_ke_id, nguyen_lieu_id, ton_so_sach, so_thuc_te, gia_tri_chenh_lech, vuot_nguong,
                          ly_do, nguoi_dem_id, thoi_diem_dem, trang_thai) VALUES
(1, 1, 1, 174, 172, -24444,  0, 'Vỡ 2 chai khi bê két lúc 21:10, chưa lập phiếu hủy', 12, '2026-11-15 00:50:00', 'Chờ duyệt'),
(2, 1, 2, 67,  67,  0,       0, NULL,                                                 12, '2026-11-15 00:50:00', NULL),
(3, 1, 3, 1.4, 0.8, -228000, 1, 'Chưa rõ, nghi ghi thiếu định mức tôm trong lẩu thái', 2,  '2026-11-15 00:50:00', 'Chờ duyệt'),
(4, 1, 4, 0.8, 0.8, 0,       0, NULL,                                                 2,  '2026-11-15 00:50:00', NULL),
(5, 1, 5, 6,   6,   0,       0, NULL,                                                 2,  '2026-11-15 00:50:00', NULL),
(6, 1, 7, 0,   0,   0,       0, NULL,                                                 2,  '2026-11-15 00:50:00', NULL),
(7, 1, 8, 0,   0,   0,       0, NULL,                                                 2,  '2026-11-15 00:50:00', NULL);

-- Quản lý ca duyệt dòng bia (trong ngưỡng, người duyệt khác người đếm), lập phiếu điều chỉnh
UPDATE dong_kiem_ke SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-15 00:55:00' WHERE id = 1;
INSERT INTO phieu_dieu_chinh (id, so_phieu, loai, dong_kiem_ke_id, ly_do, nguoi_lap_id, nguoi_duyet_id, thoi_diem, ngay_kd) VALUES
(1, 'ĐC-20261114-01', 'Kiểm kê', 1, 'Vỡ 2 chai khi bê két lúc 21:10', 2, 2, '2026-11-15 00:55:00', '2026-11-14');
-- Dòng kiểm kê bia đếm cả nguyên liệu, nên dòng điều chỉnh ghi lô được trừ (lô cũ trước, FEFO)
INSERT INTO dong_dieu_chinh (id, phieu_dieu_chinh_id, ma_lo, so_luong_truoc, so_luong_sau) VALUES
(1, 1, 'BHN-260926', 174, 172);
INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von, dong_dieu_chinh_id, nhan_vien_id)
SELECT '2026-11-15 00:55:00', '2026-11-14', 1, 'BHN-260926', 'Điều chỉnh', -2, gia_von_binh_quan, 1, 2 FROM nguyen_lieu WHERE id = 1;
-- Dòng tôm sú (−0,6 kg, vượt ngưỡng, quản lý ca tự đếm) để Chờ duyệt: chủ quán xử lý sáng 15/11

-- 00:55 Chốt báo cáo ngày 14/11 (mẫu 05). Số liệu chụp theo biểu mẫu.
-- gia_tri_huy_mon theo giá bán như mẫu 05; các khoản hủy kho, kiểm kê theo giá vốn.
-- Báo cáo lập ở Chưa chốt, ghi số liệu theo phương thức, rồi mới chốt (báo cáo đã chốt không sửa).
INSERT INTO bao_cao_ngay (ngay_kd, trang_thai, so_hoa_don, luot_khach, tam_tinh, giam_gia, phu_thu, phi_decor, hoan_tien,
                          coc_bi_giu, gia_tri_huy_mon, gia_tri_huy_kho, gia_tri_chenh_kiem_ke,
                          chenh_lech_chot_ca) VALUES
('2026-11-14', 'Chưa chốt', 62, 218, 49060000, 1240000, 980000, 0, 150000, 0,
 410000, 126000, -252444, -20000);
INSERT INTO bao_cao_ngay_pttt (ngay_kd, phuong_thuc_tt_id, so_tien) VALUES
('2026-11-14', 1, 19200000), ('2026-11-14', 2, 26950000), ('2026-11-14', 3, 2500000);
UPDATE bao_cao_ngay SET trang_thai = 'Đã chốt', thoi_diem_chot = '2026-11-15 00:55:00', nguoi_chot_id = 2
 WHERE ngay_kd = '2026-11-14';
UPDATE danh_sach_dong_quan SET thoi_diem_khoa = '2026-11-15 00:55:00' WHERE id = 1;

-- ---------------------------------------------------------------------
-- 2.7. Phòng VIP P02 (mẫu 06)
-- ---------------------------------------------------------------------

-- 10/11 14:20 Đặt phòng qua điện thoại; thu ngân ca A tiếp nhận, quản lý ca xác nhận (giao dịch 7.12)
INSERT INTO dat_ban (id, so_phieu, loai, kenh, ten_khach, sdt_khach, so_khach, khu_vuc_mong_muon_id, gio_hen,
                     ban_id, chan_tu, chan_den, trang_thai, thoi_diem_gui, nguoi_tiep_nhan_id, nguoi_xac_nhan_id,
                     thoi_diem_xac_nhan, ghi_chu) VALUES
(1, 'DP-20261110-07', 'Đặt trước', 'Điện thoại', 'Anh Huy (giả định)', '0912000512', 12, 3, '2026-11-15 19:00:00',
    28, '2026-11-15 17:30:00', '2026-11-15 21:00:00', 'Chờ đến', '2026-11-10 14:20:00', 4, 3,
    '2026-11-10 14:20:00', 'Khách mang bánh kem tới lúc 18:45, bảo quản tủ mát, mang ra lúc 20:00 kèm nến');
INSERT INTO yeu_cau_decor (id, so_phieu, dat_ban_id, goi_decor_id, dip, chu_the_hien, mau_chu_dao, gio_phai_xong,
                           gio_bat_dau_chuan_bi, phi_decor, tien_coc, han_coc, nguoi_tao_id, thoi_diem_tao) VALUES
(1, 'YCD-20261110-07', 1, 2, 'Sinh nhật 30 tuổi', 'HAPPY BIRTHDAY MINH ANH', 'Hồng', '2026-11-15 18:30:00',
    '2026-11-15 17:30:00', 900000, 450000, '2026-11-11 14:20:00', 3, '2026-11-10 14:20:00');
INSERT INTO yc_decor_phu_kien (yeu_cau_decor_id, phu_kien_decor_id, so_luong, gia_luc_dat) VALUES (1, 1, 1, 100000);

-- 15:05 Thu cọc 450.000 chuyển khoản; đủ cọc thì yêu cầu decor được xác nhận
INSERT INTO phieu_thu_coc (id, so_phieu, yeu_cau_decor_id, so_tien, phuong_thuc_tt_id, ma_giao_dich, thoi_diem, ngay_kd,
                           thu_ngan_id, phan_ca_id) VALUES
(1, 'TC-20261110-01', 1, 450000, 2, 'DP20261110-07', '2026-11-10 15:05:00', '2026-11-10', 4, 1);
UPDATE yeu_cau_decor SET trang_thai = 'Đã xác nhận' WHERE id = 1;
-- Hệ thống tạo việc decor và hạng mục từ hạng mục mẫu của gói (điền chữ, màu) và phụ kiện đã chọn
INSERT INTO viec_decor (id, yeu_cau_decor_id) VALUES (1, 1);
INSERT INTO hang_muc_decor (id, viec_decor_id, thu_tu, noi_dung)
SELECT h.thu_tu, 1, h.thu_tu, replace(replace(h.noi_dung, '{chu}', y.chu_the_hien), '{mau}', lower(y.mau_chu_dao))
  FROM hang_muc_goi_decor h JOIN yeu_cau_decor y ON y.goi_decor_id = h.goi_decor_id
 WHERE y.id = 1;
INSERT INTO hang_muc_decor (id, viec_decor_id, thu_tu, noi_dung) VALUES (5, 1, 5, 'Bóng số "30"');   -- từ phụ kiện PK01

-- 12/11 10:15 Khách đổi màu chủ đạo (trước giờ bắt đầu chuẩn bị)
INSERT INTO lich_su_doi_decor (yeu_cau_decor_id, thoi_diem, noi_dung_doi, phi_truoc, phi_sau, nguoi_sua_id) VALUES
(1, '2026-11-12 10:15:00', 'Màu chủ đạo: hồng → xanh dương và trắng', 900000, 900000, 3);
UPDATE yeu_cau_decor SET mau_chu_dao = 'Xanh dương và trắng' WHERE id = 1;
UPDATE hang_muc_decor SET noi_dung = 'Bóng bay xanh dương và trắng theo bàn' WHERE id = 2;   -- cập nhật theo yêu cầu mới

-- 15/11 17:30 Bắt đầu decor: phòng chuyển Đã đặt, hệ thống lập phiếu xuất vật tư chờ xác nhận
UPDATE ban SET trang_thai = 'Đã đặt' WHERE id = 28;
UPDATE viec_decor SET thoi_diem_bat_dau = '2026-11-15 17:30:00' WHERE id = 1;
UPDATE yeu_cau_decor SET trang_thai = 'Đang làm' WHERE id = 1;
INSERT INTO phan_cong_decor (viec_decor_id, nhan_vien_id) VALUES (1, 10), (1, 8);
INSERT INTO phieu_xuat (id, so_phieu, loai, ngay_kd, thoi_diem_lap, nguoi_lap_id, viec_decor_id, ly_do) VALUES
(3, 'XD-20261115-01', 'Xuất vật tư decor', '2026-11-15', '2026-11-15 17:30:00', NULL, 1, 'Gói Sinh nhật và phụ kiện bóng số');
INSERT INTO dong_xuat (id, phieu_xuat_id, nguyen_lieu_id, ma_lo, so_luong_de_xuat, so_luong, gia_von)
SELECT 3, 3, 9,  NULL, 30, 30, gia_von_binh_quan FROM nguyen_lieu WHERE id = 9  UNION ALL
SELECT 4, 3, 10, NULL, 20, 20, gia_von_binh_quan FROM nguyen_lieu WHERE id = 10 UNION ALL
SELECT 5, 3, 11, NULL, 1,  1,  gia_von_binh_quan FROM nguyen_lieu WHERE id = 11 UNION ALL
SELECT 6, 3, 12, NULL, 6,  6,  gia_von_binh_quan FROM nguyen_lieu WHERE id = 12 UNION ALL
SELECT 7, 3, 13, NULL, 1,  1,  gia_von_binh_quan FROM nguyen_lieu WHERE id = 13;
UPDATE phieu_xuat SET trang_thai = 'Đã xác nhận', nguoi_xac_nhan_id = 2, thoi_diem_xac_nhan = '2026-11-15 17:35:00' WHERE id = 3;
INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von, dong_xuat_id, nhan_vien_id)
SELECT '2026-11-15 17:35:00', '2026-11-15', nguyen_lieu_id, NULL, 'Xuất decor', -so_luong, gia_von, id, 2
  FROM dong_xuat WHERE phieu_xuat_id = 3;

UPDATE hang_muc_decor SET da_xong = 1, gio_xong = '2026-11-15 17:45:00', nguoi_danh_dau_id = 10 WHERE id = 1;
UPDATE hang_muc_decor SET da_xong = 1, gio_xong = '2026-11-15 17:55:00', nguoi_danh_dau_id = 8  WHERE id = 2;
UPDATE hang_muc_decor SET da_xong = 1, gio_xong = '2026-11-15 18:10:00', nguoi_danh_dau_id = 10 WHERE id = 3;
UPDATE hang_muc_decor SET da_xong = 1, gio_xong = '2026-11-15 18:15:00', nguoi_danh_dau_id = 8  WHERE id = 4;
UPDATE hang_muc_decor SET da_xong = 1, gio_xong = '2026-11-15 18:18:00', nguoi_danh_dau_id = 10 WHERE id = 5;
INSERT INTO anh_xac_nhan_decor (viec_decor_id, duong_dan, thoi_diem_tai, nguoi_tai_id) VALUES
(1, 'uploads/decor/YCD-20261110-07-1.jpg', '2026-11-15 18:22:00', 2),
(1, 'uploads/decor/YCD-20261110-07-2.jpg', '2026-11-15 18:22:00', 2);
-- 18:22 Quản lý ca xác nhận hoàn tất, trước hạn 18:30
UPDATE viec_decor SET thoi_diem_hoan_tat = '2026-11-15 18:22:00', nguoi_xac_nhan_id = 2 WHERE id = 1;
UPDATE yeu_cau_decor SET trang_thai = 'Hoàn tất' WHERE id = 1;

-- 19:00 Khách đến, quản lý ca xếp phòng P02 (số order và chi tiết món là giả định;
-- mẫu 06 chỉ cho tổng món ăn 2.600.000 và đồ uống 1.600.000)
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, dat_ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(2, 'OD-20261115-041', '2026-11-15', 28, 1, 12, '2026-11-15 19:00:00', 2);
INSERT INTO lich_su_ban_order (don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id) VALUES
(2, 'Mở bàn', 28, '2026-11-15 19:00:00', 2);
UPDATE dat_ban SET trang_thai = 'Đã nhận bàn' WHERE id = 1;
UPDATE ban SET trang_thai = 'Đang phục vụ' WHERE id = 28;

INSERT INTO dong_order (id, don_goi_mon_id, mon_id, so_luong_goi, gia_luc_goi, nguoi_goi_id, thoi_diem_goi, han_ra_mon, trang_thai) VALUES
(9,  2, 7,  4,  280000, 8, '2026-11-15 19:08:00', '2026-11-15 19:20:00', 'Chờ làm'),   -- lẩu thái   1.120.000
(10, 2, 4,  4,  180000, 8, '2026-11-15 19:08:00', '2026-11-15 19:28:00', 'Chờ làm'),   -- gà rang      720.000
(11, 2, 2,  4,  65000,  8, '2026-11-15 19:08:00', '2026-11-15 19:18:00', 'Chờ làm'),   -- nem          260.000
(12, 2, 3,  10, 50000,  8, '2026-11-15 19:08:00', '2026-11-15 19:16:00', 'Chờ làm'),   -- ngô chiên    500.000
(13, 2, 8,  85, 18000,  8, '2026-11-15 19:05:00', '2026-11-15 19:08:00', 'Chờ làm'),   -- bia        1.530.000
(14, 2, 12, 10, 3000,   8, '2026-11-15 19:05:00', '2026-11-15 19:08:00', 'Chờ làm'),   -- khăn lạnh     30.000
(15, 2, 11, 4,  10000,  8, '2026-11-15 19:05:00', '2026-11-15 19:08:00', 'Chờ làm');   -- đá viên       40.000
INSERT INTO giu_ton (dong_order_id, nguyen_lieu_id, luong_moi_don_vi, luong_giu, thoi_diem_giu) VALUES
(9,  3, 0.1, 0.4, '2026-11-15 19:08:00'),
(12, 4, 0.1, 1.0, '2026-11-15 19:08:00'),
(13, 1, 1,   85,  '2026-11-15 19:05:00');
UPDATE dong_order SET trang_thai = 'Đã phục vụ', thoi_diem_bat_dau = datetime(thoi_diem_goi, '+1 minute'),
       thoi_diem_xong = datetime(han_ra_mon, '-1 minute'), thoi_diem_phuc_vu = han_ra_mon, nguoi_phuc_vu_id = 8
 WHERE don_goi_mon_id = 2;                                         -- các mốc chế biến (giả định)

-- 22:40 Hóa đơn phòng: KM-11, phụ thu phòng riêng 10%, phí decor, trừ cọc (QT-HD-03, 09)
UPDATE ban SET trang_thai = 'Chờ thanh toán' WHERE id = 28;
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, thu_tu_tach, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(2, 'HD-20261115-0052', 2, 1, '2026-11-15', 12, 8, 6, '2026-11-15 22:35:00');
-- Giảm 5% món ăn = 130.000; phụ thu 10% × (thành tiền − giảm) từng dòng, cộng 407.000
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(8,  2, 9,  4,  1, 56000, 106400),
(9,  2, 10, 4,  1, 36000, 68400),
(10, 2, 11, 4,  1, 13000, 24700),
(11, 2, 12, 10, 1, 25000, 47500),
(12, 2, 13, 85, 0, 0,     153000),
(13, 2, 14, 10, 0, 0,     3000),
(14, 2, 15, 4,  0, 0,     4000);
UPDATE hoa_don SET chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 130000,
       phu_thu_phong_rieng = 407000, yeu_cau_decor_id = 1, phi_decor = 900000, tru_coc = 450000, so_lan_in = 1
 WHERE id = 2;

-- Thanh toán 4.927.000 (phương thức là giả định: chuyển khoản)
INSERT INTO khoan_thanh_toan (hoa_don_id, phuong_thuc_tt_id, so_tien, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(2, 2, 4927000, 'FT26319-0052', '2026-11-15 22:40:00', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-15 22:40:00', phan_ca_id = 18
 WHERE id = 2 AND trang_thai = 'Tạm';
UPDATE phieu_thu_coc SET trang_thai = 'Đã trừ vào hóa đơn', hoa_don_id = 2 WHERE id = 1;
UPDATE giu_ton SET luong_da_xuat = luong_giu WHERE dong_order_id IN (9, 12, 13);
INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von, dong_hoa_don_id, nhan_vien_id)
SELECT '2026-11-15 22:40:00', '2026-11-15', 3, 'TOM-261110', 'Xuất bán', -0.4, gia_von_binh_quan, 8,  6 FROM nguyen_lieu WHERE id = 3 UNION ALL
SELECT '2026-11-15 22:40:00', '2026-11-15', 4, 'NGO-261030', 'Xuất bán', -1.0, gia_von_binh_quan, 11, 6 FROM nguyen_lieu WHERE id = 4 UNION ALL
SELECT '2026-11-15 22:40:00', '2026-11-15', 1, 'BHN-260926', 'Xuất bán', -85,  gia_von_binh_quan, 12, 6 FROM nguyen_lieu WHERE id = 1;
UPDATE don_goi_mon SET trang_thai = 'Đã đóng', ly_do_dong = 'Thanh toán', thoi_diem_dong = '2026-11-15 22:40:00',
       phien_ban = phien_ban + 1 WHERE id = 2;
UPDATE ban SET trang_thai = 'Chờ dọn' WHERE id = 28;
UPDATE ban SET trang_thai = 'Trống'   WHERE id = 28;

-- ---------------------------------------------------------------------
-- 2.8. Đặt bàn online không cần tài khoản (ví dụ QT-KQ-07)
-- Khách đặt sân 6 người ngày 21/11, thu ngân phụ trách bàn xếp S04 và báo khách qua số điện thoại.
-- Giờ hẹn, giờ gửi, số điện thoại và người xác nhận là giả định.
-- ---------------------------------------------------------------------
INSERT INTO dat_ban (id, so_phieu, loai, kenh, ten_khach, sdt_khach, so_khach, khu_vuc_mong_muon_id, gio_hen,
                     trang_thai, thoi_diem_gui) VALUES
(2, 'DB-20261120-01', 'Đặt trước', 'Web', 'Anh Dũng (giả định)', '0933000021', 6, 2, '2026-11-21 19:00:00',
    'Chờ xác nhận', '2026-11-20 10:00:00');
UPDATE dat_ban SET trang_thai = 'Chờ đến', ban_id = 20, chan_tu = '2026-11-21 19:00:00', chan_den = '2026-11-21 21:00:00',
       nguoi_xac_nhan_id = 4, thoi_diem_xac_nhan = '2026-11-20 10:20:00'
 WHERE id = 2;

-- Yêu cầu đặt phòng VIP từ web kèm gói decor khách chọn (F1.8.4), chờ quản lý ca xác nhận trên
-- F1.1.5. Khi xác nhận, quản lý ca chọn phòng và lập yeu_cau_decor với gói lấy từ goi_decor_mong_muon_id.
-- Toàn bộ số liệu là giả định.
INSERT INTO dat_ban (id, so_phieu, loai, kenh, ten_khach, sdt_khach, so_khach, khu_vuc_mong_muon_id,
                     goi_decor_mong_muon_id, gio_hen, trang_thai, thoi_diem_gui, ghi_chu) VALUES
(3, 'DP-20261120-01', 'Đặt trước', 'Web', 'Chị Thảo (giả định)', '0944000022', 10, 3,
    2, '2026-11-22 19:00:00', 'Chờ xác nhận', '2026-11-20 11:00:00', 'Sinh nhật mẹ, chữ HAPPY BIRTHDAY MẸ');

-- ---------------------------------------------------------------------
-- 2.9. Bếp trưởng đề xuất thời gian chuẩn (F1.3.2), chờ chủ quán duyệt.
-- Gà rang muối trễ hạn giờ cao điểm 14/11 (B05 là một lần); số lần trễ là giả định.
-- ---------------------------------------------------------------------
INSERT INTO de_xuat_thoi_gian_chuan (id, mon_id, phut_hien_tai, phut_de_xuat, ly_do, nguoi_de_xuat_id, thoi_diem_de_xuat) VALUES
(1, 4, 20, 22, 'Giờ cao điểm 14/11 trễ 6 lần (19:30–20:30); rang mẻ đầy chảo cần thêm 2 phút', 11, '2026-11-14 23:10:00');

COMMIT;
