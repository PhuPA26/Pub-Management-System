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
-- SỐ LIỆU NGÀY 14/11: seed ghi đủ 62 hóa đơn của ngày (KT-59). Doanh thu, số
-- khách, giảm giá, phụ thu, hoàn tiền, tiền theo phương thức, số món bán, số món
-- và số lần trễ theo nơi làm, tồn kho theo lô tính từ chứng từ đều khớp mẫu
-- 02, 03, 05. Phiếu chốt ca, biên bản kiểm kê và báo cáo ngày vẫn là số chụp,
-- nay đối chiếu được với chứng từ.
--   * Biểu mẫu chỉ ghi chi tiết bàn B05 và phiếu hoàn bàn S07. Bàn, giờ, số
--     khách, món của 61 hóa đơn còn lại là (giả định), chia sao cho khớp số
--     tổng của biểu mẫu. Các dòng này có id từ 1001 (hóa đơn 1001 là
--     HD-20261114-0001, order 1001 là OD-20261114-001).
--   * Mẫu 05 ghi doanh thu món theo giá gộp; v_mon_ban_chay trừ cả giảm giá
--     phân bổ, nên số lượng khớp còn doanh thu từng món thấp hơn phần giảm.
--   * ds_ban_chay và dong_ds_ban_chay để trống đúng quy tắc: cần đủ 7 ngày đã
--     chốt báo cáo (QT-BC-06), dữ liệu mẫu chỉ có ngày 14/11.
--   * order_ban_ghep và dong_order_tach cũng trống: kịch bản không có lượt
--     khách nào ghép bàn hay tách bàn.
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

INSERT INTO ca_lam_viec (id, ma, ten, gio_bat_dau, gio_ket_thuc, vi_tri_id, co_ds_dong_quan) VALUES
(1, 'A',          'Ca A',          '10:00', '16:00', NULL, 0),
(2, 'B',          'Ca B',          '16:00', '00:00', NULL, 1),  -- qua nửa đêm; ca có danh sách đóng quán
(3, 'KHO',        'Ca kho',        '07:00', '15:00', 8,    0),
(4, 'BEP_TRUONG', 'Ca bếp trưởng', '14:00', '23:30', 5,    0);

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

INSERT INTO khu_vuc (id, ma, ten, loai_xep, la_phong_rieng, tien_to_ma_ban) VALUES
(1, 'T1',  'Tầng 1',               'Thường', 0, 'B'),
(2, 'SAN', 'Sân trước',            'Thường', 0, 'S'),
(3, 'T2',  'Tầng 2 (phòng riêng)', 'VIP',    1, 'P');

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
INSERT INTO tai_khoan (id, loai, ten_dang_nhap, mat_khau_bam, loai_may, vai_tro_id, phut_tu_khoa, cach_doi_nguoi_truc) VALUES
(101, 'Máy', 'may-thu-ngan',  'CHUA_DAT_MAT_KHAU', 'Thu ngân',  3,    15,   'PIN cá nhân'),
(102, 'Máy', 'may-phuc-vu',   'CHUA_DAT_MAT_KHAU', 'Phục vụ',   4,    15,   'PIN cá nhân'),
(103, 'Máy', 'may-bep',       'CHUA_DAT_MAT_KHAU', 'Bếp',       5,    NULL, 'PIN cá nhân'),   -- màn hình bếp không tự khóa
(104, 'Máy', 'may-quay-bar',  'CHUA_DAT_MAT_KHAU', 'Quầy bar',  5,    NULL, 'PIN cá nhân'),
(105, 'Máy', 'may-kho',       'CHUA_DAT_MAT_KHAU', 'Kho',       6,    15,   'PIN cá nhân'),
(106, 'Máy', 'may-cham-cong', 'CHUA_DAT_MAT_KHAU', 'Chấm công', NULL, NULL, NULL);

-- Thiết bị (mã định danh là giả định)
INSERT INTO thiet_bi (id, ma, ten, ma_dinh_danh, tai_khoan_id) VALUES
(1, 'TB01', 'Máy POS quầy thu ngân',         'DEV-POS-01',   101),
(2, 'TB02', 'Máy tính bảng phục vụ tầng 1',  'DEV-TAB-T1',   102),
(3, 'TB03', 'Máy tính bảng phục vụ sân',     'DEV-TAB-SAN',  102),
(4, 'TB04', 'Máy tính bảng phục vụ tầng 2',  'DEV-TAB-T2',   102),
(5, 'TB05', 'Màn hình bếp',                  'DEV-KDS-BEP',  103),
(6, 'TB06', 'Màn hình quầy bar',             'DEV-KDS-BAR',  104),
(7, 'TB07', 'Máy tính kho',                  'DEV-PC-KHO',   105),
(8, 'TB08', 'Máy chấm công tại quầy',        'DEV-CHAMCONG', 106),
(9, 'TB09', 'Máy POS quầy thanh toán',       'DEV-POS-02',   101);   -- ca B có hai thu ngân (QT-BG-01)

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
(7, 'KHAC',   'Khác',      'Khác',    7),
(8, 'RUOU',   'Rượu',      'Đồ uống', 8),
(9, 'RAUCOM', 'Rau và cơm','Món ăn',  9);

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
-- Trích thêm 35 món của thực đơn (NV02 §3.1: khoảng 80 món ăn, 30 đồ uống), để đủ doanh thu ngày 14/11.
-- Mã, tên, giá, thời gian chuẩn là (giả định); chưa có số liệu định mức nên co_dinh_muc = 0.
INSERT INTO mon (id, ma, ten, nhom_mon_id, don_vi_ban, noi_che_bien, thoi_gian_chuan_phut, co_dinh_muc) VALUES
(13, 'M040', 'Chân gà nướng muối ớt', 3, 'đĩa', 'Bếp nướng', 15, 0),
(14, 'M037', 'Sườn nướng mật ong', 3, 'đĩa', 'Bếp nướng', 15, 0),
(15, 'M038', 'Bò nướng lá lốt', 3, 'đĩa', 'Bếp nướng', 15, 0),
(16, 'M039', 'Nầm dê nướng', 3, 'đĩa', 'Bếp nướng', 15, 0),
(17, 'M042', 'Cá trứng nướng', 3, 'đĩa', 'Bếp nướng', 15, 0),
(18, 'M043', 'Ếch nướng muối ớt', 3, 'đĩa', 'Bếp nướng', 15, 0),
(19, 'M044', 'Bạch tuộc nướng sa tế', 3, 'đĩa', 'Bếp nướng', 15, 0),
(20, 'M045', 'Gà nướng mật ong (nửa con)', 3, 'đĩa', 'Bếp nướng', 20, 0),
(21, 'M046', 'Sụn gà nướng', 3, 'đĩa', 'Bếp nướng', 15, 0),
(22, 'M047', 'Đậu bắp nướng', 3, 'đĩa', 'Bếp nướng', 10, 0),
(23, 'M001', 'Đậu phụ chiên giòn', 1, 'đĩa', 'Bếp', 10, 0),
(24, 'M002', 'Khoai tây chiên', 1, 'đĩa', 'Bếp', 10, 0),
(25, 'M003', 'Củ quả luộc chấm kho quẹt', 1, 'đĩa', 'Bếp', 15, 0),
(26, 'M004', 'Nộm bò khô', 1, 'đĩa', 'Bếp', 10, 0),
(27, 'M006', 'Nộm sứa', 1, 'đĩa', 'Bếp', 10, 0),
(28, 'M007', 'Cánh gà chiên mắm', 1, 'đĩa', 'Bếp', 15, 0),
(29, 'M008', 'Trứng chiên ngải cứu', 1, 'đĩa', 'Bếp', 10, 0),
(30, 'M009', 'Ngao hấp sả', 1, 'đĩa', 'Bếp', 15, 0),
(31, 'M022', 'Bò xào cần tỏi', 2, 'đĩa', 'Bếp', 15, 0),
(32, 'M023', 'Bò lúc lắc', 2, 'đĩa', 'Bếp', 15, 0),
(33, 'M024', 'Lòng xào dưa', 2, 'đĩa', 'Bếp', 15, 0),
(34, 'M025', 'Cá chép om dưa', 2, 'nồi', 'Bếp', 25, 0),
(35, 'M026', 'Ốc móng tay xào rau muống', 2, 'đĩa', 'Bếp', 15, 0),
(36, 'M027', 'Ếch xào măng', 2, 'đĩa', 'Bếp', 15, 0),
(37, 'M028', 'Sườn xào chua ngọt', 2, 'đĩa', 'Bếp', 20, 0),
(38, 'M050', 'Lẩu gà lá é', 4, 'nồi', 'Bếp', 20, 0),
(39, 'M060', 'Rau muống xào tỏi', 9, 'đĩa', 'Bếp', 10, 0),
(40, 'M061', 'Cơm rang dưa bò', 9, 'đĩa', 'Bếp', 12, 0),
(41, 'M062', 'Mì xào bò', 9, 'đĩa', 'Bếp', 12, 0),
(42, 'M063', 'Canh ngao nấu chua', 9, 'bát', 'Bếp', 12, 0),
(43, 'D003', 'Bia lon 330 ml', 5, 'lon', 'Bar', 3, 0),
(44, 'D021', 'Nước suối chai', 6, 'chai', 'Bar', 3, 0),
(45, 'D022', 'Trà chanh', 6, 'cốc', 'Bar', 3, 0),
(46, 'D040', 'Rượu nếp chai 500 ml', 8, 'chai', 'Bar', 3, 0),
(47, 'D041', 'Rượu táo mèo chai 500 ml', 8, 'chai', 'Bar', 3, 0);

-- Lập phiếu nháp, ghi giá, rồi chủ quán ban hành (phiếu đã ban hành không thêm, sửa dòng giá)
INSERT INTO phieu_ban_hanh_gia (id, so_phieu, hieu_luc_tu, nguoi_lap_id, trang_thai, ly_do, ghi_chu) VALUES
(1, 'BHG-20261101-01', '2026-11-01 00:00:00', 1, 'Nháp', 'Bảng giá đầu kỳ khi đưa hệ thống vào dùng', 'Bảng giá tháng 11/2026');

INSERT INTO gia_ban (phieu_ban_hanh_gia_id, mon_id, gia)
SELECT 1, id, gia FROM (
    SELECT 1 AS id, 35000 AS gia      -- (giả định)
    UNION ALL SELECT 2, 65000  UNION ALL SELECT 3, 50000  UNION ALL SELECT 4, 180000
    UNION ALL SELECT 5, 150000 UNION ALL SELECT 6, 120000 UNION ALL SELECT 7, 280000
    UNION ALL SELECT 8, 18000  UNION ALL SELECT 9, 15000  UNION ALL SELECT 10, 20000
    UNION ALL SELECT 11, 10000 UNION ALL SELECT 12, 3000);
INSERT INTO gia_ban (phieu_ban_hanh_gia_id, mon_id, gia) VALUES
(1, 13, 90000), (1, 14, 150000), (1, 15, 120000), (1, 16, 160000), (1, 17, 110000), (1, 18, 130000),
(1, 19, 140000), (1, 20, 190000), (1, 21, 100000), (1, 22, 45000), (1, 23, 40000), (1, 24, 45000),
(1, 25, 60000), (1, 26, 65000), (1, 27, 75000), (1, 28, 110000), (1, 29, 45000), (1, 30, 70000),
(1, 31, 130000), (1, 32, 160000), (1, 33, 110000), (1, 34, 260000), (1, 35, 120000), (1, 36, 125000),
(1, 37, 130000), (1, 38, 320000), (1, 39, 45000), (1, 40, 75000), (1, 41, 80000), (1, 42, 70000),
(1, 43, 25000), (1, 44, 12000), (1, 45, 20000), (1, 46, 80000), (1, 47, 100000);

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
INSERT INTO dinh_muc (mon_id, nguyen_lieu_id, luong_dung, hieu_luc_tu, nguoi_lap_id, trang_thai) VALUES
(1,  5, 0.5,  '2026-11-01 00:00:00', 11, 'Chờ duyệt'),   -- lạc rang tỏi: 0,5 túi
(3,  4, 0.1,  '2026-11-01 00:00:00', 11, 'Chờ duyệt'),   -- ngô chiên bơ: 100 g
(5,  7, 0.3,  '2026-11-01 00:00:00', 11, 'Chờ duyệt'),   -- mực nướng: 300 g mực
(5,  6, 0.02, '2026-11-01 00:00:00', 11, 'Chờ duyệt'),   --            20 g sa tế
(6,  8, 0.2,  '2026-11-01 00:00:00', 11, 'Chờ duyệt'),   -- ba chỉ nướng: 200 g
(7,  3, 0.1,  '2026-11-01 00:00:00', 11, 'Chờ duyệt'),   -- lẩu thái: 100 g tôm
(8,  1, 1,    '2026-11-01 00:00:00', 11, 'Chờ duyệt'),   -- bia chai 1:1
(10, 2, 1,    '2026-11-01 00:00:00', 11, 'Chờ duyệt');   -- coca lon 1:1
UPDATE dinh_muc SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 1, thoi_diem_duyet = '2026-10-30 09:00:00';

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
INSERT INTO phu_thu_khu_vuc (phu_thu_id, khu_vuc_id) VALUES (1, 3);   -- phòng VIP P01–P04

INSERT INTO ngay_le (ngay, ten, phu_thu_id) VALUES
('2026-09-02', 'Quốc khánh',      2),
('2027-01-01', 'Tết Dương lịch',  2);

-- Khách hàng thân thiết (QT-KQ-03..05; các mức là giả định)
-- Chính sách lập ở Nháp, ghi ngưỡng hạng, rồi chủ quán ban hành (F1.8.7)
INSERT INTO chinh_sach_diem (id, so_tien_moi_diem, han_diem_thang, so_thang_xet_hang, ngay_xet_hang, hieu_luc_tu, nguoi_lap_id) VALUES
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
UPDATE chinh_sach_diem SET trang_thai = 'Đã ban hành', nguoi_ban_hanh_id = 1, thoi_diem_ban_hanh = '2026-10-30 09:00:00'
 WHERE id = 1;

-- Một tài khoản khách mẫu để thử chức năng (không có trong biểu mẫu)
INSERT INTO tai_khoan_khach (id, ma_thanh_vien, sdt, ho_ten, mat_khau_bam, dong_y_dieu_khoan_luc, kenh_tao, ngay_dang_ky, trang_thai, hang_thanh_vien_id) VALUES
(1, 'TV-000001', '0900000001', 'Khách mẫu', 'CHUA_DAT_MAT_KHAU', '2026-11-01 12:00:00', 'Tự đăng ký', '2026-11-01 12:00:00', 'Hoạt động', 1);

-- =====================================================================
-- PHẦN 2. KỊCH BẢN (theo trình tự thời gian)
-- =====================================================================

-- ---------------------------------------------------------------------
-- 2.1. Lịch ca tuần 09/11–15/11/2026 (mẫu 04), trích các dòng có trong biểu mẫu
-- ---------------------------------------------------------------------
-- Lập ở Nháp, xếp ca, gửi duyệt, rồi chủ quán duyệt lúc 18:30 ngày 06/11 (F1.6.2)
INSERT INTO lich_ca_tuan (id, tuan_bat_dau, nguoi_lap_id, thoi_diem_lap) VALUES
(1, '2026-11-09', 2, '2026-11-06 15:00:00');

INSERT INTO phan_ca (id, nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id, vai_thu_ngan, khu_vuc_id) VALUES
-- 10/11 và 12/11: người tiếp nhận đặt phòng P02, thu cọc, sửa yêu cầu decor
(1,  4,  '2026-11-10', 1, 3, 'Cả hai',        NULL),   -- Vũ Thị Ngân, ca A
(2,  3,  '2026-11-10', 1, 2, NULL,            NULL),   -- Bùi Thanh Sơn, ca A
(3,  3,  '2026-11-12', 1, 2, NULL,            NULL),
-- 14/11: lịch gốc của Long (B) và Trang (A) trước khi đổi ca
(4,  9,  '2026-11-14', 2, 4, NULL,            1),      -- Hoàng Đức Long, ca B
(5,  8,  '2026-11-14', 1, 4, NULL,            1),      -- Phạm Thu Trang, ca A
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
(22, 7,  '2026-11-15', 2, 4, NULL,            1),
-- (giả định) thu ngân 12/11 chi hoàn cọc ở mục 2.10; 15/11 thủ kho nhập ngô ở mục 2.7, Hằng phụ trách bàn ca B
(101, 4,  '2026-11-12', 1, 3, 'Cả hai', NULL),
(102, 13, '2026-11-15', 3, 8, NULL,     NULL),
(103, 5,  '2026-11-15', 2, 3, 'Phụ trách bàn', NULL);
UPDATE lich_ca_tuan SET trang_thai = 'Chờ duyệt' WHERE id = 1;
UPDATE lich_ca_tuan SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 1, thoi_diem_duyet = '2026-11-06 18:30:00' WHERE id = 1;

-- Đổi ca DOICA-20261114-01 (QT-NV-05): Long nhận ca A, Trang nhận ca B
-- Gửi cho người nhận (giờ đồng ý trên app là giả định), rồi quản lý ca duyệt (F1.6.5)
INSERT INTO phieu_doi_ca (id, so_phieu, phan_ca_xin_id, nguoi_nhan_id, phan_ca_nhan_id, ly_do, trang_thai, thoi_diem_lap) VALUES
(1, 'DOICA-20261114-01', 4, NULL, 5, 'Long có việc gia đình buổi tối', 'Chờ người nhận', '2026-11-12 09:00:00');
UPDATE phieu_doi_ca SET trang_thai = 'Chờ duyệt', thoi_diem_dong_y = '2026-11-12 09:20:00' WHERE id = 1;
UPDATE phieu_doi_ca SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-12 10:00:00' WHERE id = 1;
UPDATE phan_ca SET trang_thai = 'Đã đổi' WHERE id IN (4, 5);

INSERT INTO phan_ca (id, nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id, vai_thu_ngan, khu_vuc_id) VALUES
(6,  9,  '2026-11-14', 1, 4, NULL,            1),      -- Long, ca A, tầng 1 (sau đổi ca)
(7,  8,  '2026-11-14', 2, 4, NULL,            1);      -- Trang, ca B, tầng 1 (sau đổi ca)

-- Đăng ký ca mong muốn của tuần này (F1.6.10), gửi trước hạn (giả định)
INSERT INTO phieu_dang_ky_ca (id, nhan_vien_id, tuan_bat_dau, ghi_chu) VALUES
(1, 7, '2026-11-09', 'Xin ca B cuối tuần');
INSERT INTO dong_dang_ky_ca (phieu_dang_ky_ca_id, ngay, ca_lam_viec_id, ghi_chu) VALUES
(1, '2026-11-14', 2, NULL), (1, '2026-11-15', 2, NULL);
UPDATE phieu_dang_ky_ca SET trang_thai = 'Đã gửi', thoi_diem_gui = '2026-11-04 20:00:00' WHERE id = 1;

-- Lượt trực máy (QT-NV-07). Biểu mẫu không ghi cách giao máy nên giờ nhận, giao là giả định;
-- chỉ giữ đúng người đã lập chứng từ: ca B Hằng xếp bàn, Hoa lập hóa đơn và chốt ca 00:40, mỗi người một máy.
INSERT INTO luot_truc_may (thiet_bi_id, nhan_vien_id, can_cu, gio_nhan, gio_giao) VALUES
(1, 4,  'Lịch ca', '2026-11-14 10:00:00', '2026-11-14 16:00:00'),   -- máy thu ngân: Vũ Thị Ngân, ca A
(1, 5,  'Lịch ca', '2026-11-14 16:00:00', '2026-11-15 00:00:00'),   -- Đặng Thu Hằng, phụ trách bàn
(9, 6,  'Lịch ca', '2026-11-14 16:00:00', '2026-11-15 00:45:00'),   -- Lê Thị Hoa, thanh toán
(2, 9,  'Lịch ca', '2026-11-14 10:00:00', '2026-11-14 16:00:00'),   -- máy tính bảng tầng 1: Hoàng Đức Long
(2, 7,  'Lịch ca', '2026-11-14 16:00:00', '2026-11-15 00:14:00'),   -- Trần Văn Nam
(3, 10, 'Lịch ca', '2026-11-14 16:00:00', '2026-11-15 00:02:00'),   -- máy tính bảng sân: Nguyễn Thị Mai
(5, 11, 'Lịch ca', '2026-11-14 14:00:00', '2026-11-14 23:45:00'),   -- màn hình bếp: bếp trưởng
(6, 12, 'Lịch ca', '2026-11-14 16:00:00', '2026-11-15 00:50:00'),   -- màn hình quầy bar: Ngô Thị Lan
(7, 13, 'Lịch ca', '2026-11-14 07:00:00', '2026-11-14 15:00:00'),   -- máy kho: Vũ Văn Hải
(1, 6,  'Lịch ca', '2026-11-15 16:00:00', '2026-11-15 22:45:00'),   -- 15/11 máy thu ngân: Lê Thị Hoa
(2, 8,  'Lịch ca', '2026-11-15 16:00:00', '2026-11-15 23:00:00');   -- 15/11 máy tính bảng tầng 1: Phạm Thu Trang
INSERT INTO luot_truc_may (thiet_bi_id, nhan_vien_id, can_cu, gio_nhan, gio_giao) VALUES
(4, 8,  'Lịch ca', '2026-11-14 16:00:00', '2026-11-15 00:05:00');   -- 14/11 máy tính bảng tầng 2: Phạm Thu Trang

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

-- Thủ kho lưu phiếu: Nháp → Đã nhập kho, rồi ghi sổ cái từng dòng (F1.4.4)
UPDATE phieu_nhap SET trang_thai = 'Đã nhập kho' WHERE id IN (1, 2, 3);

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
-- 2.5a. Các bàn khác của ngày 14/11 (giả định chi tiết, khớp số tổng của biểu mẫu)
--
-- Các khối "Các bàn khác" xen quanh bàn B05 theo đúng thứ tự thời gian. Mỗi khối gồm mở order, gửi
-- món, rồi lập hóa đơn và thanh toán từng bàn như giao dịch 7.1, 7.2, 7.6, 7.7.
-- Để gọn, dòng gọi món ghi vào bảng tạm nhap_goi (id, order, món, số lượng, giờ gọi, giờ xong); trigger
-- tạm ghi ra dong_order (giá theo phiếu BHG-20261101-01, hạn = giờ gọi + thời gian chuẩn, phục vụ sau khi
-- xong 1 phút) và giu_ton (theo định mức). Phục vụ: ca A là Long; ca B là Nam ở tầng 1, Mai ở sân, Trang ở
-- tầng 2.
-- ---------------------------------------------------------------------
CREATE TEMP TABLE nhap_goi (id INTEGER PRIMARY KEY, don_goi_mon_id, mon_id, so_luong, goi, xong, phuc_vu DEFAULT 1);
CREATE TEMP TABLE gui_mon (tu_id, den_id);
CREATE TEMP TRIGGER trg_gui_mon AFTER INSERT ON gui_mon
BEGIN
    INSERT INTO dong_order (id, don_goi_mon_id, mon_id, so_luong_goi, gia_luc_goi, nguoi_goi_id, thoi_diem_goi,
                            han_ra_mon, thoi_diem_bat_dau, thoi_diem_xong, thoi_diem_phuc_vu, nguoi_phuc_vu_id, trang_thai)
    SELECT n.id, n.don_goi_mon_id, n.mon_id, n.so_luong, g.gia, o.nv, n.goi,
           datetime(n.goi, '+' || m.thoi_gian_chuan_phut || ' minutes'),
           datetime(n.goi, CASE m.noi_che_bien WHEN 'Bar' THEN '+20 seconds' ELSE '+1 minute' END), n.xong,
           CASE WHEN n.phuc_vu THEN datetime(n.xong, '+1 minute') END, CASE WHEN n.phuc_vu THEN o.nv END,
           CASE WHEN n.phuc_vu THEN 'Đã phục vụ' ELSE 'Đã xong' END
      FROM nhap_goi n
      JOIN mon m ON m.id = n.mon_id
      JOIN gia_ban g ON g.mon_id = n.mon_id AND g.phieu_ban_hanh_gia_id = 1
      JOIN (SELECT id, CASE WHEN thoi_diem_mo < '2026-11-14 16:00:00' THEN 9 WHEN ban_id >= 27 THEN 8
                            WHEN ban_id >= 17 THEN 10 ELSE 7 END AS nv
              FROM don_goi_mon) o ON o.id = n.don_goi_mon_id
     WHERE n.id BETWEEN NEW.tu_id AND NEW.den_id ORDER BY n.id;
    INSERT INTO giu_ton (dong_order_id, nguyen_lieu_id, luong_moi_don_vi, luong_giu, thoi_diem_giu)
    SELECT d.id, dm.nguyen_lieu_id, dm.luong_dung, round(d.so_luong_goi * dm.luong_dung, 3), d.thoi_diem_goi
      FROM dong_order d JOIN dinh_muc dm ON dm.mon_id = d.mon_id
     WHERE d.id BETWEEN NEW.tu_id AND NEW.den_id;
END;

-- 16:00 Ba phòng riêng cùng có khách mà tầng 2 chỉ có một phục vụ: quản lý ca chuyển Trang từ tầng 1 lên
-- (F1.6.3, giả định). Trigger tự đổi khu vực hiện hành ở phan_ca
INSERT INTO dieu_chuyen_trong_ca (id, phan_ca_id, khu_vuc_cu_id, khu_vuc_moi_id, thoi_diem, ly_do, nguoi_dieu_chuyen_id) VALUES
(1, 7, 1, 3, '2026-11-14 16:00:00', 'Ba phòng riêng cùng có khách buổi tối, tầng 2 chỉ có một phục vụ', 2);

-- ===== Các bàn khác, 10:25–18:40 (order 001–030: 14 bàn ca A, 16 bàn ca B) =====
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1001, 'OD-20261114-001', '2026-11-14', 5, 4, '2026-11-14 10:25:00', 4),
(1002, 'OD-20261114-002', '2026-11-14', 18, 2, '2026-11-14 10:47:00', 4),
(1003, 'OD-20261114-003', '2026-11-14', 3, 3, '2026-11-14 11:06:00', 4),
(1004, 'OD-20261114-004', '2026-11-14', 9, 3, '2026-11-14 11:23:00', 4),
(1005, 'OD-20261114-005', '2026-11-14', 20, 2, '2026-11-14 11:35:00', 4),
(1006, 'OD-20261114-006', '2026-11-14', 1, 3, '2026-11-14 11:44:00', 4),
(1007, 'OD-20261114-007', '2026-11-14', 7, 4, '2026-11-14 11:53:00', 4);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1001 AND 1007;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1001, 1001, 8, 6, '2026-11-14 10:29:00', '2026-11-14 10:31:09'), (1002, 1001, 9, 2, '2026-11-14 10:29:00', '2026-11-14 10:31:34'),
(1003, 1001, 10, 1, '2026-11-14 10:29:00', '2026-11-14 10:31:40'), (1004, 1001, 12, 4, '2026-11-14 10:29:00', '2026-11-14 10:30:46'),
(1005, 1001, 46, 1, '2026-11-14 10:29:00', '2026-11-14 10:31:55'), (1006, 1001, 4, 1, '2026-11-14 10:31:00', '2026-11-14 10:44:17'),
(1007, 1001, 6, 2, '2026-11-14 10:31:00', '2026-11-14 10:43:14'), (1008, 1001, 8, 1, '2026-11-14 10:31:00', '2026-11-14 10:32:55'),
(1009, 1001, 9, 1, '2026-11-14 10:31:00', '2026-11-14 10:33:40'), (1010, 1002, 12, 2, '2026-11-14 10:51:00', '2026-11-14 10:53:03'),
(1011, 1001, 9, 2, '2026-11-14 10:52:00', '2026-11-14 10:53:18'), (1012, 1001, 46, 1, '2026-11-14 10:52:00', '2026-11-14 10:53:52'),
(1013, 1001, 47, 1, '2026-11-14 10:52:00', '2026-11-14 10:53:26'), (1014, 1002, 27, 1, '2026-11-14 10:54:00', '2026-11-14 11:03:55'),
(1015, 1002, 31, 1, '2026-11-14 10:54:00', '2026-11-14 11:03:54'), (1016, 1003, 12, 3, '2026-11-14 11:09:00', '2026-11-14 11:11:55'),
(1017, 1003, 7, 1, '2026-11-14 11:11:00', '2026-11-14 11:22:55'), (1018, 1003, 36, 1, '2026-11-14 11:11:00', '2026-11-14 11:25:53'),
(1019, 1001, 5, 1, '2026-11-14 11:14:00', '2026-11-14 11:31:57'), (1020, 1001, 8, 1, '2026-11-14 11:14:00', '2026-11-14 11:16:55'),
(1021, 1001, 11, 1, '2026-11-14 11:14:00', '2026-11-14 11:14:56'), (1022, 1001, 45, 1, '2026-11-14 11:14:00', '2026-11-14 11:16:05'),
(1023, 1002, 3, 1, '2026-11-14 11:18:00', '2026-11-14 11:25:55'), (1024, 1002, 11, 1, '2026-11-14 11:18:00', '2026-11-14 11:19:34'),
(1025, 1002, 29, 1, '2026-11-14 11:18:00', '2026-11-14 11:27:49'), (1026, 1004, 8, 1, '2026-11-14 11:27:00', '2026-11-14 11:29:55'),
(1027, 1004, 12, 3, '2026-11-14 11:27:00', '2026-11-14 11:28:19'), (1028, 1004, 26, 1, '2026-11-14 11:28:00', '2026-11-14 11:37:55'),
(1029, 1004, 33, 1, '2026-11-14 11:28:00', '2026-11-14 11:42:55'), (1030, 1004, 40, 1, '2026-11-14 11:28:00', '2026-11-14 11:37:37'),
(1031, 1004, 43, 1, '2026-11-14 11:28:00', '2026-11-14 11:29:24'), (1032, 1003, 8, 1, '2026-11-14 11:30:00', '2026-11-14 11:32:54'),
(1033, 1005, 8, 1, '2026-11-14 11:39:00', '2026-11-14 11:41:24'), (1034, 1005, 11, 1, '2026-11-14 11:39:00', '2026-11-14 11:41:14'),
(1035, 1005, 12, 2, '2026-11-14 11:39:00', '2026-11-14 11:41:33'), (1036, 1005, 8, 1, '2026-11-14 11:41:00', '2026-11-14 11:42:07'),
(1037, 1005, 18, 1, '2026-11-14 11:41:00', '2026-11-14 11:52:11'), (1038, 1005, 29, 1, '2026-11-14 11:41:00', '2026-11-14 11:47:58'),
(1039, 1003, 11, 1, '2026-11-14 11:46:00', '2026-11-14 11:48:33'), (1040, 1006, 8, 1, '2026-11-14 11:48:00', '2026-11-14 11:50:17'),
(1041, 1006, 9, 1, '2026-11-14 11:48:00', '2026-11-14 11:50:39'), (1042, 1006, 11, 1, '2026-11-14 11:48:00', '2026-11-14 11:49:45'),
(1043, 1006, 12, 3, '2026-11-14 11:48:00', '2026-11-14 11:49:59'), (1044, 1006, 2, 1, '2026-11-14 11:49:00', '2026-11-14 11:58:55'),
(1045, 1006, 4, 1, '2026-11-14 11:49:00', '2026-11-14 12:06:36'), (1046, 1006, 9, 1, '2026-11-14 11:49:00', '2026-11-14 11:51:40'),
(1047, 1006, 41, 1, '2026-11-14 11:49:00', '2026-11-14 11:57:22'), (1048, 1007, 2, 1, '2026-11-14 11:57:00', '2026-11-14 12:06:55'),
(1049, 1007, 8, 2, '2026-11-14 11:57:00', '2026-11-14 11:59:34'), (1050, 1007, 12, 4, '2026-11-14 11:57:00', '2026-11-14 11:59:36'),
(1051, 1007, 46, 2, '2026-11-14 11:57:00', '2026-11-14 11:59:04');
INSERT INTO gui_mon VALUES (1001, 1051);
-- 11:57 S02: HD-20261114-0001, 316.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1001, 'HD-20261114-0001', 1002, '2026-11-14', 2, 9, 4, '2026-11-14 11:53:52');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1001, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1002 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1001;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10010, 1001, 2, 316000, NULL, 'FT26318-0001', '2026-11-14 11:57:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 11:57:00', phan_ca_id = 10 WHERE id = 1001;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 18;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1052, 1007, 3, 1, '2026-11-14 11:59:00', '2026-11-14 12:06:55'), (1053, 1007, 7, 1, '2026-11-14 11:59:00', '2026-11-14 12:10:55'),
(1054, 1007, 8, 1, '2026-11-14 11:59:00', '2026-11-14 12:00:01'), (1055, 1007, 9, 1, '2026-11-14 11:59:00', '2026-11-14 12:01:55'),
(1056, 1007, 21, 1, '2026-11-14 11:59:00', '2026-11-14 12:13:55'), (1057, 1007, 27, 1, '2026-11-14 11:59:00', '2026-11-14 12:08:55');
INSERT INTO gui_mon VALUES (1052, 1057);
-- 12:00 B05: HD-20261114-0002, 1.082.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1002, 'HD-20261114-0002', 1001, '2026-11-14', 4, 9, 4, '2026-11-14 11:56:01');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1001, 1002, 1001, 6, 0, 0, 0), (1002, 1002, 1002, 2, 0, 0, 0), (1003, 1002, 1003, 1, 0, 0, 0), (1004, 1002, 1004, 4, 0, 0, 0),
(1005, 1002, 1005, 1, 0, 0, 0), (1006, 1002, 1006, 1, 1, 9158, 0), (1007, 1002, 1007, 2, 1, 12210, 0), (1008, 1002, 1008, 1, 0, 0, 0),
(1009, 1002, 1009, 1, 0, 0, 0), (1011, 1002, 1011, 2, 0, 0, 0), (1012, 1002, 1012, 1, 0, 0, 0), (1013, 1002, 1013, 1, 0, 0, 0),
(1019, 1002, 1019, 1, 1, 7632, 0), (1020, 1002, 1020, 1, 0, 0, 0), (1021, 1002, 1021, 1, 0, 0, 0), (1022, 1002, 1022, 1, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 29000 WHERE id = 1002;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10020, 1002, 2, 1082000, NULL, 'FT26318-0002', '2026-11-14 12:00:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 12:00:00', phan_ca_id = 10 WHERE id = 1002;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 5;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1008, 'OD-20261114-008', '2026-11-14', 24, 3, '2026-11-14 12:06:00', 4),
(1009, 'OD-20261114-009', '2026-11-14', 12, 3, '2026-11-14 12:18:00', 4);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1008 AND 1009;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1058, 1004, 11, 1, '2026-11-14 12:04:00', '2026-11-14 12:05:42'), (1059, 1004, 26, 1, '2026-11-14 12:04:00', '2026-11-14 12:13:16'),
(1060, 1005, 9, 1, '2026-11-14 12:06:00', '2026-11-14 12:07:33'), (1061, 1005, 11, 1, '2026-11-14 12:06:00', '2026-11-14 12:07:50'),
(1062, 1006, 9, 1, '2026-11-14 12:06:00', '2026-11-14 12:07:53'), (1063, 1008, 8, 2, '2026-11-14 12:10:00', '2026-11-14 12:12:55'),
(1064, 1008, 12, 3, '2026-11-14 12:10:00', '2026-11-14 12:11:54'), (1065, 1008, 15, 1, '2026-11-14 12:12:00', '2026-11-14 12:26:55'),
(1066, 1008, 34, 1, '2026-11-14 12:12:00', '2026-11-14 12:35:18'), (1067, 1004, 2, 1, '2026-11-14 12:20:00', '2026-11-14 12:27:34'),
(1068, 1004, 11, 1, '2026-11-14 12:20:00', '2026-11-14 12:22:53'), (1069, 1004, 45, 1, '2026-11-14 12:20:00', '2026-11-14 12:22:14'),
(1070, 1007, 2, 1, '2026-11-14 12:21:00', '2026-11-14 12:30:55'), (1071, 1007, 9, 3, '2026-11-14 12:21:00', '2026-11-14 12:23:34'),
(1072, 1007, 10, 2, '2026-11-14 12:21:00', '2026-11-14 12:23:00'), (1073, 1007, 11, 1, '2026-11-14 12:21:00', '2026-11-14 12:23:06'),
(1074, 1007, 33, 1, '2026-11-14 12:21:00', '2026-11-14 12:35:55'), (1075, 1007, 43, 2, '2026-11-14 12:21:00', '2026-11-14 12:23:48'),
(1076, 1009, 12, 3, '2026-11-14 12:21:00', '2026-11-14 12:23:55'), (1077, 1009, 44, 1, '2026-11-14 12:21:00', '2026-11-14 12:23:51'),
(1078, 1009, 3, 1, '2026-11-14 12:24:00', '2026-11-14 12:31:55'), (1079, 1009, 4, 1, '2026-11-14 12:24:00', '2026-11-14 12:38:32'),
(1080, 1009, 11, 1, '2026-11-14 12:24:00', '2026-11-14 12:26:55'), (1081, 1009, 20, 1, '2026-11-14 12:24:00', '2026-11-14 12:40:22');
INSERT INTO gui_mon VALUES (1058, 1081);
-- 12:26 B03: HD-20261114-0003, 442.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1003, 'HD-20261114-0003', 1003, '2026-11-14', 3, 9, 4, '2026-11-14 12:23:12');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1003, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1003 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1003;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10030, 1003, 3, 442000, NULL, 'POS26318-0003', '2026-11-14 12:26:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 12:26:00', phan_ca_id = 10 WHERE id = 1003;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 3;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1010, 'OD-20261114-010', '2026-11-14', 6, 4, '2026-11-14 12:31:00', 4);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1010 AND 1010;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1082, 1008, 11, 2, '2026-11-14 12:28:00', '2026-11-14 12:30:45'), (1083, 1006, 8, 1, '2026-11-14 12:30:00', '2026-11-14 12:32:49'),
(1084, 1006, 43, 1, '2026-11-14 12:30:00', '2026-11-14 12:32:55'), (1085, 1010, 8, 2, '2026-11-14 12:35:00', '2026-11-14 12:36:48'),
(1086, 1010, 9, 2, '2026-11-14 12:35:00', '2026-11-14 12:37:31'), (1087, 1010, 12, 4, '2026-11-14 12:35:00', '2026-11-14 12:35:40'),
(1088, 1010, 28, 1, '2026-11-14 12:35:00', '2026-11-14 12:47:54');
INSERT INTO gui_mon VALUES (1082, 1088);
-- 12:35 S04: HD-20261114-0004, 252.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1004, 'HD-20261114-0004', 1005, '2026-11-14', 2, 9, 4, '2026-11-14 12:31:01');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1004, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1005 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1004;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10040, 1004, 1, 252000, 300000, NULL, '2026-11-14 12:35:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 12:35:00', phan_ca_id = 10 WHERE id = 1004;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 20;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1011, 'OD-20261114-011', '2026-11-14', 22, 2, '2026-11-14 12:44:00', 4);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1011 AND 1011;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1089, 1010, 1, 1, '2026-11-14 12:36:00', '2026-11-14 12:39:44'), (1090, 1010, 2, 1, '2026-11-14 12:36:00', '2026-11-14 12:43:36'),
(1091, 1010, 7, 2, '2026-11-14 12:36:00', '2026-11-14 12:47:55'), (1092, 1010, 11, 3, '2026-11-14 12:36:00', '2026-11-14 12:38:34'),
(1093, 1010, 28, 1, '2026-11-14 12:36:00', '2026-11-14 12:50:55'), (1094, 1009, 10, 1, '2026-11-14 12:40:00', '2026-11-14 12:42:54'),
(1095, 1007, 9, 1, '2026-11-14 12:42:00', '2026-11-14 12:44:55'), (1096, 1008, 9, 1, '2026-11-14 12:42:00', '2026-11-14 12:43:10'),
(1097, 1011, 8, 1, '2026-11-14 12:48:00', '2026-11-14 12:50:55'), (1098, 1011, 12, 2, '2026-11-14 12:48:00', '2026-11-14 12:49:11');
INSERT INTO gui_mon VALUES (1089, 1098);
-- 12:48 B09: HD-20261114-0005, 472.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1005, 'HD-20261114-0005', 1004, '2026-11-14', 3, 9, 4, '2026-11-14 12:45:02');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1005, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1004 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1005;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10050, 1005, 2, 472000, NULL, 'FT26318-0005', '2026-11-14 12:48:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 12:48:00', phan_ca_id = 10 WHERE id = 1005;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 9;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1099, 1011, 2, 1, '2026-11-14 12:49:00', '2026-11-14 12:58:55'), (1100, 1011, 6, 1, '2026-11-14 12:49:00', '2026-11-14 13:03:30'),
(1101, 1011, 8, 1, '2026-11-14 12:49:00', '2026-11-14 12:50:10');
INSERT INTO gui_mon VALUES (1099, 1101);
-- 12:59 B01: HD-20261114-0006, 450.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1006, 'HD-20261114-0006', 1006, '2026-11-14', 3, 9, 4, '2026-11-14 12:55:37');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1006, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1006 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1006;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10060, 1006, 2, 450000, NULL, 'FT26318-0006', '2026-11-14 12:59:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 12:59:00', phan_ca_id = 10 WHERE id = 1006;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 1;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1012, 'OD-20261114-012', '2026-11-14', 15, 3, '2026-11-14 13:03:00', 4);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1012 AND 1012;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1102, 1011, 11, 1, '2026-11-14 13:07:00', '2026-11-14 13:09:04'), (1103, 1011, 13, 1, '2026-11-14 13:07:00', '2026-11-14 13:17:21'),
(1104, 1011, 43, 1, '2026-11-14 13:07:00', '2026-11-14 13:08:31'), (1105, 1011, 44, 1, '2026-11-14 13:07:00', '2026-11-14 13:09:55'),
(1106, 1012, 8, 2, '2026-11-14 13:07:00', '2026-11-14 13:08:51'), (1107, 1012, 9, 2, '2026-11-14 13:07:00', '2026-11-14 13:09:55'),
(1108, 1012, 11, 2, '2026-11-14 13:07:00', '2026-11-14 13:09:53'), (1109, 1012, 12, 3, '2026-11-14 13:07:00', '2026-11-14 13:09:43'),
(1110, 1012, 3, 1, '2026-11-14 13:10:00', '2026-11-14 13:17:55'), (1111, 1012, 6, 1, '2026-11-14 13:10:00', '2026-11-14 13:24:15'),
(1112, 1012, 10, 1, '2026-11-14 13:10:00', '2026-11-14 13:11:15'), (1113, 1012, 23, 1, '2026-11-14 13:10:00', '2026-11-14 13:19:55'),
(1114, 1012, 43, 1, '2026-11-14 13:10:00', '2026-11-14 13:11:42'), (1115, 1010, 9, 1, '2026-11-14 13:12:00', '2026-11-14 13:13:18'),
(1116, 1009, 9, 1, '2026-11-14 13:15:00', '2026-11-14 13:17:55');
INSERT INTO gui_mon VALUES (1102, 1116);
-- 13:16 S08: HD-20261114-0007, 460.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1007, 'HD-20261114-0007', 1008, '2026-11-14', 3, 9, 4, '2026-11-14 13:13:20');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1007, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1008 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1007;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10070, 1007, 2, 460000, NULL, 'FT26318-0007', '2026-11-14 13:16:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 13:16:00', phan_ca_id = 10 WHERE id = 1007;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 24;
-- 13:23 B07: HD-20261114-0008, 1.109.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1008, 'HD-20261114-0008', 1007, '2026-11-14', 4, 9, 4, '2026-11-14 13:18:44');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1048, 1008, 1048, 1, 1, 3228, 0), (1049, 1008, 1049, 2, 0, 0, 0), (1050, 1008, 1050, 4, 0, 0, 0), (1051, 1008, 1051, 2, 0, 0, 0),
(1052, 1008, 1052, 1, 1, 2483, 0), (1053, 1008, 1053, 1, 1, 13906, 0), (1054, 1008, 1054, 1, 0, 0, 0), (1055, 1008, 1055, 1, 0, 0, 0),
(1056, 1008, 1056, 1, 1, 4967, 0), (1057, 1008, 1057, 1, 1, 3725, 0), (1070, 1008, 1070, 1, 1, 3228, 0), (1071, 1008, 1071, 3, 0, 0, 0),
(1072, 1008, 1072, 2, 0, 0, 0), (1073, 1008, 1073, 1, 0, 0, 0), (1074, 1008, 1074, 1, 1, 5463, 0), (1075, 1008, 1075, 2, 0, 0, 0),
(1095, 1008, 1095, 1, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 37000 WHERE id = 1008;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10080, 1008, 1, 798000, 800000, NULL, '2026-11-14 13:23:00', 4),
(10081, 1008, 2, 311000, NULL, 'FT26318-0008', '2026-11-14 13:23:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 13:23:00', phan_ca_id = 10 WHERE id = 1008;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 7;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1013, 'OD-20261114-013', '2026-11-14', 2, 3, '2026-11-14 13:26:00', 4);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1013 AND 1013;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1117, 1010, 9, 2, '2026-11-14 13:24:00', '2026-11-14 13:25:43'), (1118, 1010, 10, 1, '2026-11-14 13:24:00', '2026-11-14 13:26:35'),
(1119, 1012, 21, 1, '2026-11-14 13:28:00', '2026-11-14 13:38:17'), (1120, 1013, 12, 3, '2026-11-14 13:30:00', '2026-11-14 13:31:41'),
(1121, 1013, 9, 1, '2026-11-14 13:32:00', '2026-11-14 13:34:55'), (1122, 1013, 11, 1, '2026-11-14 13:32:00', '2026-11-14 13:33:44'),
(1123, 1013, 17, 1, '2026-11-14 13:32:00', '2026-11-14 13:43:19'), (1124, 1013, 33, 1, '2026-11-14 13:32:00', '2026-11-14 13:46:55');
INSERT INTO gui_mon VALUES (1117, 1124);
-- 13:43 B12: HD-20261114-0009, 486.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1009, 'HD-20261114-0009', 1009, '2026-11-14', 3, 9, 4, '2026-11-14 13:39:18');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1009, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1009 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1009;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10090, 1009, 2, 486000, NULL, 'FT26318-0009', '2026-11-14 13:43:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 13:43:00', phan_ca_id = 10 WHERE id = 1009;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 12;
-- 13:46 S06: HD-20261114-0010, 364.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1010, 'HD-20261114-0010', 1011, '2026-11-14', 2, 9, 4, '2026-11-14 13:42:42');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1010, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1011 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1010;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10100, 1010, 2, 364000, NULL, 'FT26318-0010', '2026-11-14 13:46:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 13:46:00', phan_ca_id = 10 WHERE id = 1010;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 22;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1014, 'OD-20261114-014', '2026-11-14', 19, 2, '2026-11-14 13:59:00', 4);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1014 AND 1014;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1125, 1013, 9, 2, '2026-11-14 13:52:00', '2026-11-14 13:54:01'), (1126, 1013, 10, 1, '2026-11-14 13:52:00', '2026-11-14 13:54:30'),
(1127, 1013, 19, 1, '2026-11-14 13:52:00', '2026-11-14 14:00:18'), (1128, 1014, 8, 1, '2026-11-14 14:03:00', '2026-11-14 14:04:03'),
(1129, 1014, 9, 1, '2026-11-14 14:03:00', '2026-11-14 14:05:18'), (1130, 1014, 10, 1, '2026-11-14 14:03:00', '2026-11-14 14:05:36'),
(1131, 1014, 11, 1, '2026-11-14 14:03:00', '2026-11-14 14:04:45'), (1132, 1014, 12, 2, '2026-11-14 14:03:00', '2026-11-14 14:05:24'),
(1133, 1014, 3, 1, '2026-11-14 14:04:00', '2026-11-14 14:11:55'), (1134, 1014, 10, 1, '2026-11-14 14:04:00', '2026-11-14 14:06:11'),
(1135, 1014, 31, 1, '2026-11-14 14:04:00', '2026-11-14 14:18:02');
INSERT INTO gui_mon VALUES (1125, 1135);
-- 14:11 B06: HD-20261114-0011, 1.009.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1011, 'HD-20261114-0011', 1010, '2026-11-14', 4, 9, 4, '2026-11-14 14:07:11');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1085, 1011, 1085, 2, 0, 0, 0), (1086, 1011, 1086, 2, 0, 0, 0), (1087, 1011, 1087, 4, 0, 0, 0), (1088, 1011, 1088, 1, 1, 5500, 0),
(1089, 1011, 1089, 1, 1, 1750, 0), (1090, 1011, 1090, 1, 1, 3250, 0), (1091, 1011, 1091, 2, 1, 28000, 0), (1092, 1011, 1092, 3, 0, 0, 0),
(1093, 1011, 1093, 1, 1, 5500, 0), (1115, 1011, 1115, 1, 0, 0, 0), (1117, 1011, 1117, 2, 0, 0, 0), (1118, 1011, 1118, 1, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 44000 WHERE id = 1011;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10110, 1011, 2, 1009000, NULL, 'FT26318-0011', '2026-11-14 14:11:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 14:11:00', phan_ca_id = 10 WHERE id = 1011;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 6;
-- 14:17 B15: HD-20261114-0012, 450.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1012, 'HD-20261114-0012', 1012, '2026-11-14', 3, 9, 4, '2026-11-14 14:14:16');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1012, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1012 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1012;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10120, 1012, 1, 450000, 450000, NULL, '2026-11-14 14:17:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 14:17:00', phan_ca_id = 10 WHERE id = 1012;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 15;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1136, 1014, 9, 3, '2026-11-14 14:21:00', '2026-11-14 14:23:55');
INSERT INTO gui_mon VALUES (1136, 1136);
-- 14:32 B02: HD-20261114-0013, 444.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1013, 'HD-20261114-0013', 1013, '2026-11-14', 3, 9, 4, '2026-11-14 14:28:44');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1013, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1013 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1013;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10130, 1013, 2, 444000, NULL, 'FT26318-0013', '2026-11-14 14:32:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 14:32:00', phan_ca_id = 10 WHERE id = 1013;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 2;
-- 14:57 S03: HD-20261114-0014, 314.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1014, 'HD-20261114-0014', 1014, '2026-11-14', 2, 9, 4, '2026-11-14 14:54:03');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1014, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1014 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1014;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10140, 1014, 3, 158000, NULL, 'POS26318-0014', '2026-11-14 14:57:00', 4),
(10141, 1014, 2, 156000, NULL, 'FT26318-0014', '2026-11-14 14:57:00', 4);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 14:57:00', phan_ca_id = 10 WHERE id = 1014;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 19;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1015, 'OD-20261114-015', '2026-11-14', 1, 2, '2026-11-14 16:08:00', 5),
(1016, 'OD-20261114-016', '2026-11-14', 6, 4, '2026-11-14 16:25:00', 5),
(1017, 'OD-20261114-017', '2026-11-14', 17, 3, '2026-11-14 16:41:00', 5),
(1018, 'OD-20261114-018', '2026-11-14', 23, 3, '2026-11-14 16:58:00', 5),
(1019, 'OD-20261114-019', '2026-11-14', 3, 2, '2026-11-14 17:09:00', 5),
(1020, 'OD-20261114-020', '2026-11-14', 27, 10, '2026-11-14 17:20:00', 2),
(1021, 'OD-20261114-021', '2026-11-14', 8, 3, '2026-11-14 17:27:00', 5),
(1022, 'OD-20261114-022', '2026-11-14', 19, 4, '2026-11-14 17:35:00', 5),
(1023, 'OD-20261114-023', '2026-11-14', 10, 2, '2026-11-14 17:44:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1015 AND 1023;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1137, 1015, 8, 5, '2026-11-14 16:11:00', '2026-11-14 16:12:53'), (1138, 1015, 11, 1, '2026-11-14 16:11:00', '2026-11-14 16:13:55'),
(1139, 1015, 12, 2, '2026-11-14 16:11:00', '2026-11-14 16:12:20'), (1140, 1015, 2, 1, '2026-11-14 16:13:00', '2026-11-14 16:22:55'),
(1141, 1015, 6, 1, '2026-11-14 16:13:00', '2026-11-14 16:27:55'), (1142, 1015, 23, 1, '2026-11-14 16:13:00', '2026-11-14 16:22:55'),
(1143, 1015, 30, 1, '2026-11-14 16:13:00', '2026-11-14 16:26:50'), (1144, 1016, 8, 15, '2026-11-14 16:28:00', '2026-11-14 16:30:54'),
(1145, 1016, 9, 2, '2026-11-14 16:28:00', '2026-11-14 16:29:02'), (1146, 1016, 12, 4, '2026-11-14 16:28:00', '2026-11-14 16:30:54'),
(1147, 1016, 7, 1, '2026-11-14 16:31:00', '2026-11-14 16:42:55'), (1148, 1017, 8, 1, '2026-11-14 16:44:00', '2026-11-14 16:46:55'),
(1149, 1017, 12, 3, '2026-11-14 16:44:00', '2026-11-14 16:44:45'), (1150, 1017, 3, 1, '2026-11-14 16:47:00', '2026-11-14 16:54:55'),
(1151, 1017, 31, 1, '2026-11-14 16:47:00', '2026-11-14 17:01:55'), (1152, 1017, 33, 1, '2026-11-14 16:47:00', '2026-11-14 16:58:56'),
(1153, 1016, 2, 1, '2026-11-14 16:55:00', '2026-11-14 17:04:55'), (1154, 1016, 9, 5, '2026-11-14 16:55:00', '2026-11-14 16:57:55'),
(1155, 1016, 10, 1, '2026-11-14 16:55:00', '2026-11-14 16:57:40'), (1156, 1016, 39, 1, '2026-11-14 16:55:00', '2026-11-14 17:04:55'),
(1157, 1018, 8, 3, '2026-11-14 17:02:00', '2026-11-14 17:04:47'), (1158, 1018, 11, 2, '2026-11-14 17:02:00', '2026-11-14 17:04:29'),
(1159, 1018, 12, 3, '2026-11-14 17:02:00', '2026-11-14 17:04:38'), (1160, 1018, 7, 1, '2026-11-14 17:05:00', '2026-11-14 17:15:20'),
(1161, 1018, 22, 1, '2026-11-14 17:05:00', '2026-11-14 17:14:55'), (1162, 1017, 9, 1, '2026-11-14 17:06:00', '2026-11-14 17:07:07'),
(1163, 1017, 19, 1, '2026-11-14 17:06:00', '2026-11-14 17:20:55'), (1164, 1017, 21, 1, '2026-11-14 17:06:00', '2026-11-14 17:20:55'),
(1165, 1016, 2, 1, '2026-11-14 17:10:00', '2026-11-14 17:19:55'), (1166, 1016, 9, 3, '2026-11-14 17:10:00', '2026-11-14 17:12:42'),
(1167, 1016, 11, 1, '2026-11-14 17:10:00', '2026-11-14 17:11:20'), (1168, 1019, 8, 2, '2026-11-14 17:12:00', '2026-11-14 17:14:05'),
(1169, 1019, 11, 2, '2026-11-14 17:12:00', '2026-11-14 17:14:01'), (1170, 1019, 12, 2, '2026-11-14 17:12:00', '2026-11-14 17:14:55'),
(1171, 1019, 2, 1, '2026-11-14 17:13:00', '2026-11-14 17:22:55'), (1172, 1019, 3, 1, '2026-11-14 17:13:00', '2026-11-14 17:20:16'),
(1173, 1019, 14, 1, '2026-11-14 17:13:00', '2026-11-14 17:27:55'), (1174, 1019, 35, 1, '2026-11-14 17:13:00', '2026-11-14 17:25:13'),
(1175, 1015, 9, 1, '2026-11-14 17:20:00', '2026-11-14 17:22:33'), (1176, 1015, 11, 1, '2026-11-14 17:20:00', '2026-11-14 17:22:34'),
(1177, 1020, 8, 4, '2026-11-14 17:24:00', '2026-11-14 17:26:37'), (1178, 1020, 12, 10, '2026-11-14 17:24:00', '2026-11-14 17:26:02'),
(1179, 1018, 5, 1, '2026-11-14 17:25:00', '2026-11-14 17:32:37'), (1180, 1018, 8, 2, '2026-11-14 17:25:00', '2026-11-14 17:26:57'),
(1181, 1020, 3, 2, '2026-11-14 17:26:00', '2026-11-14 17:33:55'), (1182, 1020, 7, 2, '2026-11-14 17:26:00', '2026-11-14 17:37:23'),
(1183, 1020, 8, 1, '2026-11-14 17:26:00', '2026-11-14 17:27:30'), (1184, 1020, 11, 2, '2026-11-14 17:26:00', '2026-11-14 17:28:02'),
(1185, 1020, 16, 1, '2026-11-14 17:26:00', '2026-11-14 17:37:45'), (1186, 1020, 43, 1, '2026-11-14 17:26:00', '2026-11-14 17:28:22'),
(1187, 1016, 8, 1, '2026-11-14 17:29:00', '2026-11-14 17:30:24'), (1188, 1021, 8, 1, '2026-11-14 17:31:00', '2026-11-14 17:33:11'),
(1189, 1021, 12, 3, '2026-11-14 17:31:00', '2026-11-14 17:33:16'), (1190, 1015, 11, 1, '2026-11-14 17:32:00', '2026-11-14 17:33:32'),
(1191, 1019, 11, 1, '2026-11-14 17:32:00', '2026-11-14 17:34:22'), (1192, 1021, 4, 1, '2026-11-14 17:32:00', '2026-11-14 17:47:33'),
(1193, 1021, 9, 2, '2026-11-14 17:32:00', '2026-11-14 17:34:43'), (1194, 1021, 19, 1, '2026-11-14 17:32:00', '2026-11-14 17:46:55'),
(1195, 1021, 40, 1, '2026-11-14 17:32:00', '2026-11-14 17:43:55'), (1196, 1022, 8, 1, '2026-11-14 17:38:00', '2026-11-14 17:40:20'),
(1197, 1022, 11, 2, '2026-11-14 17:38:00', '2026-11-14 17:40:44'), (1198, 1022, 12, 4, '2026-11-14 17:38:00', '2026-11-14 17:40:45'),
(1199, 1022, 3, 1, '2026-11-14 17:41:00', '2026-11-14 17:48:55'), (1200, 1022, 7, 1, '2026-11-14 17:41:00', '2026-11-14 17:52:25'),
(1201, 1022, 11, 1, '2026-11-14 17:41:00', '2026-11-14 17:43:31'), (1202, 1022, 23, 1, '2026-11-14 17:41:00', '2026-11-14 17:49:16'),
(1203, 1022, 29, 1, '2026-11-14 17:41:00', '2026-11-14 17:50:55'), (1204, 1017, 11, 1, '2026-11-14 17:42:00', '2026-11-14 17:44:39'),
(1205, 1016, 8, 1, '2026-11-14 17:45:00', '2026-11-14 17:45:57'), (1206, 1020, 6, 1, '2026-11-14 17:46:00', '2026-11-14 18:00:23'),
(1207, 1020, 9, 3, '2026-11-14 17:46:00', '2026-11-14 17:47:41'), (1208, 1020, 46, 1, '2026-11-14 17:46:00', '2026-11-14 17:48:41'),
(1209, 1021, 8, 1, '2026-11-14 17:48:00', '2026-11-14 17:50:09'), (1210, 1021, 11, 1, '2026-11-14 17:48:00', '2026-11-14 17:50:24'),
(1211, 1023, 8, 3, '2026-11-14 17:48:00', '2026-11-14 17:50:55'), (1212, 1023, 12, 2, '2026-11-14 17:48:00', '2026-11-14 17:50:39');
UPDATE nhap_goi SET phuc_vu = 0 WHERE id IN (1194);   -- làm xong nhưng không bưng ra, hủy ở dưới
INSERT INTO gui_mon VALUES (1137, 1212);
-- Hủy sau chế biến, quản lý ca duyệt: B08, 140.000 đồng theo giá bán
INSERT INTO huy_mon (id, dong_order_id, so_luong, giai_doan, ly_do, nguoi_de_nghi_id, thoi_diem_de_nghi, trang_thai) VALUES
(1001, 1194, 1, 'Sau chế biến', 'Khách đổi ý sau khi bếp đã nướng', 7, '2026-11-14 17:47:55', 'Chờ duyệt');
UPDATE huy_mon SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-14 17:48:55', gia_tri_hao_hut = 0 WHERE id = 1001;
UPDATE dong_order SET trang_thai = 'Hủy sau chế biến' WHERE id = 1194;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1024, 'OD-20261114-024', '2026-11-14', 21, 3, '2026-11-14 17:52:00', 5),
(1025, 'OD-20261114-025', '2026-11-14', 4, 4, '2026-11-14 17:58:00', 5),
(1026, 'OD-20261114-026', '2026-11-14', 18, 2, '2026-11-14 18:05:00', 5),
(1027, 'OD-20261114-027', '2026-11-14', 11, 3, '2026-11-14 18:11:00', 5),
(1028, 'OD-20261114-028', '2026-11-14', 7, 3, '2026-11-14 18:18:00', 5),
(1029, 'OD-20261114-029', '2026-11-14', 20, 2, '2026-11-14 18:24:00', 5),
(1030, 'OD-20261114-030', '2026-11-14', 13, 2, '2026-11-14 18:32:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1024 AND 1030;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1213, 1019, 9, 1, '2026-11-14 17:50:00', '2026-11-14 17:51:59'), (1214, 1023, 2, 1, '2026-11-14 17:50:00', '2026-11-14 17:59:47'),
(1215, 1023, 22, 1, '2026-11-14 17:50:00', '2026-11-14 17:59:55'), (1216, 1023, 45, 1, '2026-11-14 17:50:00', '2026-11-14 17:52:35'),
(1217, 1024, 8, 2, '2026-11-14 17:56:00', '2026-11-14 17:57:48'), (1218, 1024, 12, 3, '2026-11-14 17:56:00', '2026-11-14 17:56:48'),
(1219, 1016, 8, 2, '2026-11-14 17:57:00', '2026-11-14 17:59:55'), (1220, 1016, 9, 3, '2026-11-14 17:57:00', '2026-11-14 17:57:54'),
(1221, 1016, 11, 1, '2026-11-14 17:57:00', '2026-11-14 17:59:55'), (1222, 1016, 43, 1, '2026-11-14 17:57:00', '2026-11-14 17:59:54'),
(1223, 1016, 45, 1, '2026-11-14 17:57:00', '2026-11-14 17:59:25'), (1224, 1024, 1, 1, '2026-11-14 17:57:00', '2026-11-14 18:01:55'),
(1225, 1024, 2, 1, '2026-11-14 17:57:00', '2026-11-14 18:06:55'), (1226, 1024, 7, 2, '2026-11-14 17:57:00', '2026-11-14 18:05:50'),
(1227, 1020, 7, 1, '2026-11-14 18:00:00', '2026-11-14 18:10:09'), (1228, 1020, 9, 2, '2026-11-14 18:00:00', '2026-11-14 18:00:59'),
(1229, 1020, 42, 1, '2026-11-14 18:00:00', '2026-11-14 18:10:27'), (1230, 1025, 8, 1, '2026-11-14 18:01:00', '2026-11-14 18:02:41'),
(1231, 1025, 11, 1, '2026-11-14 18:01:00', '2026-11-14 18:03:55'), (1232, 1025, 12, 4, '2026-11-14 18:01:00', '2026-11-14 18:03:55'),
(1233, 1025, 3, 2, '2026-11-14 18:02:00', '2026-11-14 18:09:55'), (1234, 1025, 6, 1, '2026-11-14 18:02:00', '2026-11-14 18:15:08'),
(1235, 1025, 7, 1, '2026-11-14 18:02:00', '2026-11-14 18:13:55'), (1236, 1025, 39, 1, '2026-11-14 18:02:00', '2026-11-14 18:10:31'),
(1237, 1022, 9, 1, '2026-11-14 18:03:00', '2026-11-14 18:05:55'), (1238, 1022, 26, 1, '2026-11-14 18:03:00', '2026-11-14 18:12:55'),
(1239, 1015, 43, 1, '2026-11-14 18:04:00', '2026-11-14 18:06:26'), (1240, 1023, 6, 1, '2026-11-14 18:07:00', '2026-11-14 18:21:55'),
(1241, 1023, 9, 2, '2026-11-14 18:07:00', '2026-11-14 18:09:37'), (1242, 1023, 11, 1, '2026-11-14 18:07:00', '2026-11-14 18:09:55'),
(1243, 1026, 8, 1, '2026-11-14 18:09:00', '2026-11-14 18:10:34'), (1244, 1026, 12, 2, '2026-11-14 18:09:00', '2026-11-14 18:10:00'),
(1245, 1026, 45, 1, '2026-11-14 18:09:00', '2026-11-14 18:11:55'), (1246, 1026, 23, 1, '2026-11-14 18:11:00', '2026-11-14 18:19:40'),
(1247, 1024, 9, 2, '2026-11-14 18:13:00', '2026-11-14 18:14:06'), (1248, 1024, 11, 1, '2026-11-14 18:13:00', '2026-11-14 18:14:02'),
(1249, 1024, 44, 1, '2026-11-14 18:13:00', '2026-11-14 18:15:20'), (1250, 1027, 8, 6, '2026-11-14 18:14:00', '2026-11-14 18:15:50'),
(1251, 1027, 11, 3, '2026-11-14 18:14:00', '2026-11-14 18:16:11'), (1252, 1027, 12, 3, '2026-11-14 18:14:00', '2026-11-14 18:15:47'),
(1253, 1027, 3, 2, '2026-11-14 18:15:00', '2026-11-14 18:22:55'), (1254, 1027, 6, 1, '2026-11-14 18:15:00', '2026-11-14 18:29:15'),
(1255, 1027, 8, 1, '2026-11-14 18:15:00', '2026-11-14 18:17:02'), (1256, 1027, 11, 1, '2026-11-14 18:15:00', '2026-11-14 18:17:44'),
(1257, 1027, 23, 1, '2026-11-14 18:15:00', '2026-11-14 18:23:07'), (1258, 1021, 5, 1, '2026-11-14 18:17:00', '2026-11-14 18:31:55'),
(1259, 1021, 8, 1, '2026-11-14 18:17:00', '2026-11-14 18:19:30'), (1260, 1020, 9, 1, '2026-11-14 18:19:00', '2026-11-14 18:21:28'),
(1261, 1020, 10, 1, '2026-11-14 18:19:00', '2026-11-14 18:21:38'), (1262, 1016, 11, 1, '2026-11-14 18:21:00', '2026-11-14 18:23:55'),
(1263, 1016, 26, 1, '2026-11-14 18:21:00', '2026-11-14 18:28:33'), (1264, 1028, 8, 2, '2026-11-14 18:21:00', '2026-11-14 18:23:13'),
(1265, 1028, 9, 1, '2026-11-14 18:21:00', '2026-11-14 18:21:45'), (1266, 1028, 12, 3, '2026-11-14 18:21:00', '2026-11-14 18:21:44'),
(1267, 1019, 11, 1, '2026-11-14 18:23:00', '2026-11-14 18:25:55'), (1268, 1028, 3, 1, '2026-11-14 18:23:00', '2026-11-14 18:29:16'),
(1269, 1028, 7, 1, '2026-11-14 18:23:00', '2026-11-14 18:34:05'), (1270, 1028, 11, 1, '2026-11-14 18:23:00', '2026-11-14 18:24:37'),
(1271, 1028, 24, 1, '2026-11-14 18:23:00', '2026-11-14 18:32:14'), (1272, 1028, 30, 1, '2026-11-14 18:23:00', '2026-11-14 18:33:23'),
(1273, 1022, 22, 1, '2026-11-14 18:24:00', '2026-11-14 18:33:55'), (1274, 1017, 9, 1, '2026-11-14 18:27:00', '2026-11-14 18:29:55'),
(1275, 1029, 8, 3, '2026-11-14 18:28:00', '2026-11-14 18:29:56'), (1276, 1029, 9, 1, '2026-11-14 18:28:00', '2026-11-14 18:30:55'),
(1277, 1029, 11, 2, '2026-11-14 18:28:00', '2026-11-14 18:29:17'), (1278, 1029, 12, 2, '2026-11-14 18:28:00', '2026-11-14 18:30:55'),
(1279, 1029, 2, 1, '2026-11-14 18:29:00', '2026-11-14 18:38:55'), (1280, 1029, 15, 1, '2026-11-14 18:29:00', '2026-11-14 18:39:13'),
(1281, 1029, 39, 1, '2026-11-14 18:29:00', '2026-11-14 18:37:23'), (1282, 1024, 16, 1, '2026-11-14 18:30:00', '2026-11-14 18:43:58'),
(1283, 1026, 10, 1, '2026-11-14 18:32:00', '2026-11-14 18:34:55'), (1284, 1030, 8, 4, '2026-11-14 18:36:00', '2026-11-14 18:38:34'),
(1285, 1030, 9, 2, '2026-11-14 18:36:00', '2026-11-14 18:38:55'), (1286, 1030, 12, 2, '2026-11-14 18:36:00', '2026-11-14 18:38:39'),
(1287, 1030, 3, 1, '2026-11-14 18:39:00', '2026-11-14 18:46:55'), (1288, 1030, 10, 1, '2026-11-14 18:39:00', '2026-11-14 18:40:55'),
(1289, 1030, 11, 2, '2026-11-14 18:39:00', '2026-11-14 18:41:49'), (1290, 1030, 19, 1, '2026-11-14 18:39:00', '2026-11-14 18:52:41'),
(1291, 1030, 24, 1, '2026-11-14 18:39:00', '2026-11-14 18:48:55'), (1292, 1030, 25, 1, '2026-11-14 18:39:00', '2026-11-14 18:53:43');
INSERT INTO gui_mon VALUES (1213, 1292);

-- ---------------------------------------------------------------------
-- 2.5. Bàn B05 (mẫu 01, 03)
-- ---------------------------------------------------------------------

-- 18:40 Thu ngân phụ trách bàn xếp B05, mở order (giao dịch 7.1)
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1, 'OD-20261114-031', '2026-11-14', 5, 4, '2026-11-14 18:40:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id) VALUES
(1, 1, 'Mở bàn', 5, '2026-11-14 18:40:00', 5);
-- Trigger trg_order_mo_ban chuyển bàn B05 sang Đang phục vụ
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

-- ===== Các bàn khác, 18:40–18:45 =====
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1032, 'OD-20261114-032', '2026-11-14', 28, 8, '2026-11-14 18:44:00', 2);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1032 AND 1032;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1293, 1020, 9, 1, '2026-11-14 18:40:00', '2026-11-14 18:42:27'), (1294, 1020, 11, 1, '2026-11-14 18:40:00', '2026-11-14 18:42:34'),
(1295, 1020, 15, 1, '2026-11-14 18:40:00', '2026-11-14 18:53:36'), (1296, 1021, 2, 1, '2026-11-14 18:41:00', '2026-11-14 18:50:55'),
(1297, 1021, 23, 1, '2026-11-14 18:41:00', '2026-11-14 18:50:55'), (1298, 1023, 2, 1, '2026-11-14 18:41:00', '2026-11-14 18:50:41'),
(1299, 1027, 6, 1, '2026-11-14 18:41:00', '2026-11-14 18:51:30'), (1300, 1027, 7, 1, '2026-11-14 18:41:00', '2026-11-14 18:58:00'),
(1301, 1027, 8, 1, '2026-11-14 18:41:00', '2026-11-14 18:42:10'), (1302, 1028, 8, 1, '2026-11-14 18:42:00', '2026-11-14 18:44:55'),
(1303, 1028, 9, 1, '2026-11-14 18:42:00', '2026-11-14 18:42:45');
INSERT INTO gui_mon VALUES (1293, 1303);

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

-- ===== Các bàn khác, 18:45–19:55 =====
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1033, 'OD-20261114-033', '2026-11-14', 15, 2, '2026-11-14 18:47:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1033 AND 1033;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1304, 1032, 9, 5, '2026-11-14 18:48:00', '2026-11-14 18:48:41'), (1305, 1032, 12, 8, '2026-11-14 18:48:00', '2026-11-14 18:49:07'),
(1306, 1032, 47, 1, '2026-11-14 18:48:00', '2026-11-14 18:49:45'), (1307, 1032, 2, 2, '2026-11-14 18:49:00', '2026-11-14 18:58:55'),
(1308, 1032, 4, 1, '2026-11-14 18:49:00', '2026-11-14 19:08:55'), (1309, 1032, 5, 1, '2026-11-14 18:49:00', '2026-11-14 19:09:00'),
(1310, 1032, 9, 1, '2026-11-14 18:49:00', '2026-11-14 18:49:57'), (1311, 1032, 11, 2, '2026-11-14 18:49:00', '2026-11-14 18:51:55'),
(1312, 1032, 14, 1, '2026-11-14 18:49:00', '2026-11-14 19:03:55'), (1313, 1032, 41, 1, '2026-11-14 18:49:00', '2026-11-14 19:00:55'),
(1314, 1033, 10, 1, '2026-11-14 18:50:00', '2026-11-14 18:51:19'), (1315, 1033, 11, 1, '2026-11-14 18:50:00', '2026-11-14 18:52:55'),
(1316, 1033, 12, 2, '2026-11-14 18:50:00', '2026-11-14 18:51:23'), (1317, 1033, 9, 1, '2026-11-14 18:51:00', '2026-11-14 18:51:40'),
(1318, 1033, 41, 1, '2026-11-14 18:51:00', '2026-11-14 19:00:19'), (1319, 1033, 43, 1, '2026-11-14 18:51:00', '2026-11-14 18:52:25');
INSERT INTO gui_mon VALUES (1304, 1319);
-- 18:51 B01: HD-20261114-0015, 461.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1015, 'HD-20261114-0015', 1015, '2026-11-14', 2, 7, 6, '2026-11-14 18:47:17');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1015, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1015 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1015;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10150, 1015, 2, 461000, NULL, 'FT26318-0015', '2026-11-14 18:51:15', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 18:51:15', phan_ca_id = 12 WHERE id = 1015;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 1;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1034, 'OD-20261114-034', '2026-11-14', 29, 9, '2026-11-14 18:52:00', 2),
(1035, 'OD-20261114-035', '2026-11-14', 16, 2, '2026-11-14 18:55:00', 5),
(1036, 'OD-20261114-036', '2026-11-14', 22, 3, '2026-11-14 18:58:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1034 AND 1036;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1320, 1024, 9, 1, '2026-11-14 18:54:00', '2026-11-14 18:56:23'), (1321, 1024, 11, 1, '2026-11-14 18:54:00', '2026-11-14 18:56:55'),
(1322, 1029, 11, 1, '2026-11-14 18:55:00', '2026-11-14 18:56:27'), (1323, 1029, 27, 1, '2026-11-14 18:55:00', '2026-11-14 19:02:39'),
(1324, 1022, 8, 1, '2026-11-14 18:56:00', '2026-11-14 18:56:48'), (1325, 1022, 16, 1, '2026-11-14 18:56:00', '2026-11-14 19:14:30'),
(1326, 1034, 8, 2, '2026-11-14 18:56:00', '2026-11-14 18:58:38'), (1327, 1034, 10, 2, '2026-11-14 18:56:00', '2026-11-14 18:58:55'),
(1328, 1034, 11, 2, '2026-11-14 18:56:00', '2026-11-14 18:57:00'), (1329, 1034, 12, 9, '2026-11-14 18:56:00', '2026-11-14 18:57:22'),
(1330, 1034, 7, 1, '2026-11-14 18:57:00', '2026-11-14 19:08:55'), (1331, 1034, 9, 6, '2026-11-14 18:57:00', '2026-11-14 18:58:43'),
(1332, 1034, 10, 2, '2026-11-14 18:57:00', '2026-11-14 19:02:25'), (1333, 1034, 15, 1, '2026-11-14 18:57:00', '2026-11-14 19:09:00'),
(1334, 1034, 38, 1, '2026-11-14 18:57:00', '2026-11-14 19:13:30'), (1335, 1034, 46, 1, '2026-11-14 18:57:00', '2026-11-14 18:58:52'),
(1336, 1027, 8, 1, '2026-11-14 18:58:00', '2026-11-14 19:00:55'), (1337, 1035, 12, 2, '2026-11-14 18:58:00', '2026-11-14 18:58:43');
INSERT INTO gui_mon VALUES (1320, 1337);
-- 18:58 B06: HD-20261114-0016, 1.138.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1016, 'HD-20261114-0016', 1016, '2026-11-14', 4, 7, 6, '2026-11-14 18:54:32');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1144, 1016, 1144, 15, 0, 0, 0), (1145, 1016, 1145, 2, 0, 0, 0), (1146, 1016, 1146, 4, 0, 0, 0), (1147, 1016, 1147, 1, 1, 14000, 0),
(1153, 1016, 1153, 1, 1, 3250, 0), (1154, 1016, 1154, 5, 0, 0, 0), (1155, 1016, 1155, 1, 0, 0, 0), (1156, 1016, 1156, 1, 1, 2250, 0),
(1165, 1016, 1165, 1, 1, 3250, 0), (1166, 1016, 1166, 3, 0, 0, 0), (1167, 1016, 1167, 1, 0, 0, 0), (1187, 1016, 1187, 1, 0, 0, 0),
(1205, 1016, 1205, 1, 0, 0, 0), (1219, 1016, 1219, 2, 0, 0, 0), (1220, 1016, 1220, 3, 0, 0, 0), (1221, 1016, 1221, 1, 0, 0, 0),
(1222, 1016, 1222, 1, 0, 0, 0), (1223, 1016, 1223, 1, 0, 0, 0), (1262, 1016, 1262, 1, 0, 0, 0), (1263, 1016, 1263, 1, 1, 3250, 0);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 26000 WHERE id = 1016;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10160, 1016, 1, 1138000, 1200000, NULL, '2026-11-14 18:58:32', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 18:58:32', phan_ca_id = 12 WHERE id = 1016;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 6;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1338, 1035, 15, 1, '2026-11-14 18:59:00', '2026-11-14 19:08:53'), (1339, 1035, 24, 1, '2026-11-14 18:59:00', '2026-11-14 19:08:55'),
(1340, 1035, 38, 1, '2026-11-14 18:59:00', '2026-11-14 19:11:15'), (1341, 1036, 9, 1, '2026-11-14 19:01:00', '2026-11-14 19:02:27'),
(1342, 1036, 12, 3, '2026-11-14 19:01:00', '2026-11-14 19:02:30'), (1343, 1036, 3, 1, '2026-11-14 19:02:00', '2026-11-14 19:15:00'),
(1344, 1036, 18, 1, '2026-11-14 19:02:00', '2026-11-14 19:22:00'), (1345, 1036, 26, 1, '2026-11-14 19:02:00', '2026-11-14 19:11:55'),
(1346, 1036, 32, 1, '2026-11-14 19:02:00', '2026-11-14 19:22:00');
INSERT INTO gui_mon VALUES (1338, 1346);
-- 19:02 S01: HD-20261114-0017, 597.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1017, 'HD-20261114-0017', 1017, '2026-11-14', 3, 10, 6, '2026-11-14 18:58:11');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1017, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1017 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1017;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10170, 1017, 2, 597000, NULL, 'FT26318-0017', '2026-11-14 19:02:31', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 19:02:31', phan_ca_id = 12 WHERE id = 1017;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 17;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1037, 'OD-20261114-037', '2026-11-14', 2, 3, '2026-11-14 19:04:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1037 AND 1037;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1347, 1028, 3, 1, '2026-11-14 19:05:00', '2026-11-14 19:10:55'), (1348, 1028, 8, 1, '2026-11-14 19:05:00', '2026-11-14 19:06:42'),
(1349, 1028, 11, 1, '2026-11-14 19:05:00', '2026-11-14 19:06:53'), (1350, 1030, 11, 1, '2026-11-14 19:05:00', '2026-11-14 19:06:00'),
(1351, 1030, 39, 1, '2026-11-14 19:05:00', '2026-11-14 19:14:55'), (1352, 1032, 8, 1, '2026-11-14 19:05:00', '2026-11-14 19:06:59'),
(1353, 1025, 8, 1, '2026-11-14 19:06:00', '2026-11-14 19:08:39'), (1354, 1025, 9, 1, '2026-11-14 19:06:00', '2026-11-14 19:08:55'),
(1355, 1025, 37, 1, '2026-11-14 19:06:00', '2026-11-14 19:19:02');
UPDATE nhap_goi SET phuc_vu = 0 WHERE id IN (1351);   -- làm xong nhưng không bưng ra, hủy ở dưới
INSERT INTO gui_mon VALUES (1347, 1355);
-- 19:07 B03: HD-20261114-0018, 482.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1018, 'HD-20261114-0018', 1019, '2026-11-14', 2, 7, 6, '2026-11-14 19:03:57');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1018, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1019 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1018;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10180, 1018, 3, 482000, NULL, 'POS26318-0018', '2026-11-14 19:07:28', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 19:07:28', phan_ca_id = 12 WHERE id = 1018;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 3;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1038, 'OD-20261114-038', '2026-11-14', 30, 8, '2026-11-14 19:08:00', 2),
(1039, 'OD-20261114-039', '2026-11-14', 24, 3, '2026-11-14 19:13:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1038 AND 1039;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1356, 1037, 12, 3, '2026-11-14 19:08:00', '2026-11-14 19:10:02'), (1357, 1033, 26, 1, '2026-11-14 19:11:00', '2026-11-14 19:20:13'),
(1358, 1037, 1, 1, '2026-11-14 19:11:00', '2026-11-14 19:15:55'), (1359, 1037, 2, 1, '2026-11-14 19:11:00', '2026-11-14 19:20:55'),
(1360, 1037, 5, 1, '2026-11-14 19:11:00', '2026-11-14 19:22:50'), (1361, 1037, 29, 1, '2026-11-14 19:11:00', '2026-11-14 19:20:35'),
(1362, 1038, 9, 3, '2026-11-14 19:11:00', '2026-11-14 19:12:31'), (1363, 1038, 12, 8, '2026-11-14 19:11:00', '2026-11-14 19:13:25'),
(1364, 1038, 43, 1, '2026-11-14 19:11:00', '2026-11-14 19:12:40'), (1365, 1027, 10, 1, '2026-11-14 19:13:00', '2026-11-14 19:14:55'),
(1366, 1038, 2, 3, '2026-11-14 19:14:00', '2026-11-14 19:23:50'), (1367, 1038, 6, 1, '2026-11-14 19:14:00', '2026-11-14 19:25:11'),
(1368, 1038, 7, 1, '2026-11-14 19:14:00', '2026-11-14 19:25:55'), (1369, 1038, 8, 1, '2026-11-14 19:14:00', '2026-11-14 19:16:06'),
(1370, 1038, 11, 4, '2026-11-14 19:14:00', '2026-11-14 19:16:02'), (1371, 1038, 15, 1, '2026-11-14 19:14:00', '2026-11-14 19:27:48'),
(1372, 1038, 18, 1, '2026-11-14 19:14:00', '2026-11-14 19:27:11'), (1373, 1038, 25, 1, '2026-11-14 19:14:00', '2026-11-14 19:27:15'),
(1374, 1038, 37, 1, '2026-11-14 19:14:00', '2026-11-14 19:29:05'), (1375, 1038, 43, 2, '2026-11-14 19:14:00', '2026-11-14 19:16:55');
INSERT INTO gui_mon VALUES (1356, 1375);
-- 19:14 P01: HD-20261114-0019, 1.891.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1019, 'HD-20261114-0019', 1020, '2026-11-14', 10, 8, 6, '2026-11-14 19:11:21');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1177, 1019, 1177, 4, 0, 0, 7204), (1178, 1019, 1178, 10, 0, 0, 3002), (1181, 1019, 1181, 2, 1, 5035, 9502), (1182, 1019, 1182, 2, 1, 28199, 53211),
(1183, 1019, 1183, 1, 0, 0, 1801), (1184, 1019, 1184, 2, 0, 0, 2001), (1185, 1019, 1185, 1, 1, 8057, 15203), (1186, 1019, 1186, 1, 0, 0, 2501),
(1206, 1019, 1206, 1, 1, 6043, 11402), (1207, 1019, 1207, 3, 0, 0, 4503), (1208, 1019, 1208, 1, 0, 0, 8005), (1227, 1019, 1227, 1, 1, 14099, 26606),
(1228, 1019, 1228, 2, 0, 0, 3002), (1229, 1019, 1229, 1, 1, 3525, 6651), (1260, 1019, 1260, 1, 0, 0, 1501), (1261, 1019, 1261, 1, 0, 0, 2001),
(1293, 1019, 1293, 1, 0, 0, 1501), (1294, 1019, 1294, 1, 0, 0, 1001), (1295, 1019, 1295, 1, 1, 6042, 11402);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 71000, phu_thu_phong_rieng = 172000 WHERE id = 1019;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10190, 1019, 1, 1039000, 1100000, NULL, '2026-11-14 19:14:27', 6),
(10191, 1019, 2, 852000, NULL, 'FT26318-0019', '2026-11-14 19:14:27', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 19:14:27', phan_ca_id = 12 WHERE id = 1019;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 27;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1376, 1039, 9, 2, '2026-11-14 19:16:00', '2026-11-14 19:18:55'), (1377, 1039, 12, 3, '2026-11-14 19:16:00', '2026-11-14 19:18:55');
INSERT INTO gui_mon VALUES (1376, 1377);
-- Hủy sau chế biến, quản lý ca duyệt: B13, 45.000 đồng theo giá bán
INSERT INTO huy_mon (id, dong_order_id, so_luong, giai_doan, ly_do, nguoi_de_nghi_id, thoi_diem_de_nghi, trang_thai) VALUES
(1002, 1351, 1, 'Sau chế biến', 'Bếp làm nhầm món, khách không nhận', 7, '2026-11-14 19:15:55', 'Chờ duyệt');
UPDATE huy_mon SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-14 19:16:55', gia_tri_hao_hut = 0 WHERE id = 1002;
UPDATE dong_order SET trang_thai = 'Hủy sau chế biến' WHERE id = 1351;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1040, 'OD-20261114-040', '2026-11-14', 9, 5, '2026-11-14 19:17:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1040 AND 1040;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1378, 1039, 4, 1, '2026-11-14 19:17:00', '2026-11-14 19:42:00'), (1379, 1039, 9, 1, '2026-11-14 19:17:00', '2026-11-14 19:18:40'),
(1380, 1039, 11, 2, '2026-11-14 19:17:00', '2026-11-14 19:19:55'), (1381, 1039, 33, 1, '2026-11-14 19:17:00', '2026-11-14 19:31:55'),
(1382, 1039, 39, 1, '2026-11-14 19:17:00', '2026-11-14 19:26:55'), (1383, 1029, 8, 1, '2026-11-14 19:18:00', '2026-11-14 19:23:30'),
(1384, 1029, 11, 1, '2026-11-14 19:18:00', '2026-11-14 19:19:34'), (1385, 1034, 8, 1, '2026-11-14 19:19:00', '2026-11-14 19:21:02'),
(1386, 1034, 9, 4, '2026-11-14 19:19:00', '2026-11-14 19:21:55');
INSERT INTO gui_mon VALUES (1378, 1386);
-- 19:19 B08: HD-20261114-0020, 613.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1020, 'HD-20261114-0020', 1021, '2026-11-14', 3, 7, 6, '2026-11-14 19:16:12');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1020, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1021 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1020;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10200, 1020, 1, 613000, 700000, NULL, '2026-11-14 19:19:01', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 19:19:01', phan_ca_id = 12 WHERE id = 1020;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 8;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1041, 'OD-20261114-041', '2026-11-14', 12, 4, '2026-11-14 19:24:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1041 AND 1041;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1387, 1040, 8, 1, '2026-11-14 19:21:00', '2026-11-14 19:23:55'), (1388, 1040, 9, 6, '2026-11-14 19:21:00', '2026-11-14 19:21:41'),
(1389, 1040, 12, 5, '2026-11-14 19:21:00', '2026-11-14 19:23:12'), (1390, 1040, 2, 1, '2026-11-14 19:23:00', '2026-11-14 19:32:35'),
(1391, 1040, 8, 2, '2026-11-14 19:23:00', '2026-11-14 19:24:55'), (1392, 1040, 9, 4, '2026-11-14 19:23:00', '2026-11-14 19:24:56'),
(1393, 1040, 25, 1, '2026-11-14 19:23:00', '2026-11-14 19:36:50'), (1394, 1040, 42, 1, '2026-11-14 19:23:00', '2026-11-14 19:34:55'),
(1395, 1040, 44, 1, '2026-11-14 19:23:00', '2026-11-14 19:25:41'), (1396, 1032, 4, 2, '2026-11-14 19:25:00', '2026-11-14 19:50:00'),
(1397, 1032, 8, 2, '2026-11-14 19:25:00', '2026-11-14 19:26:14'), (1398, 1032, 9, 1, '2026-11-14 19:25:00', '2026-11-14 19:27:45'),
(1399, 1032, 44, 1, '2026-11-14 19:25:00', '2026-11-14 19:26:50'), (1400, 1032, 47, 1, '2026-11-14 19:25:00', '2026-11-14 19:26:37'),
(1401, 1033, 17, 1, '2026-11-14 19:26:00', '2026-11-14 19:35:55');
INSERT INTO gui_mon VALUES (1387, 1401);
-- 19:26 S03: HD-20261114-0021, 778.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1021, 'HD-20261114-0021', 1022, '2026-11-14', 4, 10, 6, '2026-11-14 19:22:36');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1021, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1022 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1021;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10210, 1021, 1, 778000, 800000, NULL, '2026-11-14 19:26:53', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 19:26:53', phan_ca_id = 12 WHERE id = 1021;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 19;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1042, 'OD-20261114-042', '2026-11-14', 25, 2, '2026-11-14 19:29:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1042 AND 1042;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1402, 1018, 8, 1, '2026-11-14 19:28:00', '2026-11-14 19:30:28'), (1403, 1030, 8, 1, '2026-11-14 19:28:00', '2026-11-14 19:28:45'),
(1404, 1030, 11, 1, '2026-11-14 19:28:00', '2026-11-14 19:30:36'), (1405, 1036, 9, 1, '2026-11-14 19:28:00', '2026-11-14 19:30:55'),
(1406, 1036, 11, 1, '2026-11-14 19:28:00', '2026-11-14 19:30:17'), (1407, 1036, 43, 1, '2026-11-14 19:28:00', '2026-11-14 19:30:37'),
(1408, 1036, 45, 1, '2026-11-14 19:28:00', '2026-11-14 19:29:29'), (1409, 1041, 8, 1, '2026-11-14 19:28:00', '2026-11-14 19:30:52'),
(1410, 1041, 9, 3, '2026-11-14 19:28:00', '2026-11-14 19:29:41'), (1411, 1041, 12, 4, '2026-11-14 19:28:00', '2026-11-14 19:30:55'),
(1412, 1041, 43, 2, '2026-11-14 19:28:00', '2026-11-14 19:30:33'), (1413, 1041, 46, 1, '2026-11-14 19:28:00', '2026-11-14 19:30:55'),
(1414, 1037, 4, 1, '2026-11-14 19:30:00', '2026-11-14 19:54:08'), (1415, 1037, 8, 1, '2026-11-14 19:30:00', '2026-11-14 19:31:43'),
(1416, 1037, 39, 1, '2026-11-14 19:30:00', '2026-11-14 19:36:36'), (1417, 1041, 2, 1, '2026-11-14 19:31:00', '2026-11-14 19:39:57'),
(1418, 1041, 4, 2, '2026-11-14 19:31:00', '2026-11-14 19:56:00'), (1419, 1041, 8, 2, '2026-11-14 19:31:00', '2026-11-14 19:33:44'),
(1420, 1041, 16, 1, '2026-11-14 19:31:00', '2026-11-14 19:42:19'), (1421, 1041, 27, 1, '2026-11-14 19:31:00', '2026-11-14 19:40:55'),
(1422, 1041, 44, 2, '2026-11-14 19:31:00', '2026-11-14 19:31:42'), (1423, 1042, 9, 1, '2026-11-14 19:32:00', '2026-11-14 19:34:33'),
(1424, 1042, 12, 2, '2026-11-14 19:32:00', '2026-11-14 19:34:55');
INSERT INTO gui_mon VALUES (1402, 1424);
-- 19:32 B10: HD-20261114-0022, 415.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1022, 'HD-20261114-0022', 1023, '2026-11-14', 2, 7, 6, '2026-11-14 19:29:01');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1022, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1023 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1022;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10220, 1022, 1, 415000, 450000, NULL, '2026-11-14 19:32:24', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 19:32:24', phan_ca_id = 12 WHERE id = 1022;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 10;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1043, 'OD-20261114-043', '2026-11-14', 14, 5, '2026-11-14 19:34:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1043 AND 1043;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1425, 1038, 8, 2, '2026-11-14 19:33:00', '2026-11-14 19:34:45'), (1426, 1038, 9, 3, '2026-11-14 19:33:00', '2026-11-14 19:35:05'),
(1427, 1038, 10, 1, '2026-11-14 19:33:00', '2026-11-14 19:35:55'), (1428, 1035, 11, 1, '2026-11-14 19:34:00', '2026-11-14 19:36:49'),
(1429, 1035, 44, 1, '2026-11-14 19:34:00', '2026-11-14 19:35:48'), (1430, 1042, 4, 1, '2026-11-14 19:35:00', '2026-11-14 20:00:00'),
(1431, 1042, 16, 1, '2026-11-14 19:35:00', '2026-11-14 19:43:11'), (1432, 1042, 30, 1, '2026-11-14 19:35:00', '2026-11-14 19:49:55');
INSERT INTO gui_mon VALUES (1425, 1432);
-- 19:37 S05: HD-20261114-0023, 792.000 đồng
INSERT INTO de_nghi_giam_gia (id, don_goi_mon_id, loai_giam, muc_giam, so_tien_giam, ty_le_tren_tam_tinh, nhom_ly_do, ly_do_chi_tiet, nguoi_de_nghi_id, thoi_diem_de_nghi, cap_duyet) VALUES
(1, 1024, 'Số tiền', 150000, 150000, 15.92, 'Khác', 'Khách quen của quán, quản lý ca giảm thêm', 6, '2026-11-14 19:29:59', 'Quản lý ca');
UPDATE de_nghi_giam_gia SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-14 19:31:59' WHERE id = 1;
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1023, 'HD-20261114-0023', 1024, '2026-11-14', 3, 10, 6, '2026-11-14 19:33:59');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1217, 1023, 1217, 2, 0, 0, 0), (1218, 1023, 1218, 3, 0, 0, 0), (1224, 1023, 1224, 1, 1, 6403, 0), (1225, 1023, 1225, 1, 1, 11890, 0),
(1226, 1023, 1226, 2, 1, 102439, 0), (1247, 1023, 1247, 2, 0, 0, 0), (1248, 1023, 1248, 1, 0, 0, 0), (1249, 1023, 1249, 1, 0, 0, 0),
(1282, 1023, 1282, 1, 1, 29268, 0), (1320, 1023, 1320, 1, 0, 0, 0), (1321, 1023, 1321, 1, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, tien_giam_ngoai_ct = 150000 WHERE id = 1023;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10230, 1023, 2, 792000, NULL, 'FT26318-0023', '2026-11-14 19:37:44', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 19:37:44', phan_ca_id = 12 WHERE id = 1023;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 21;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1044, 'OD-20261114-044', '2026-11-14', 26, 2, '2026-11-14 19:41:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1044 AND 1044;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1433, 1033, 6, 1, '2026-11-14 19:38:00', '2026-11-14 19:50:49'), (1434, 1033, 11, 1, '2026-11-14 19:38:00', '2026-11-14 19:38:41'),
(1435, 1043, 9, 2, '2026-11-14 19:38:00', '2026-11-14 19:39:50'), (1436, 1043, 11, 2, '2026-11-14 19:38:00', '2026-11-14 19:39:44'),
(1437, 1043, 12, 5, '2026-11-14 19:38:00', '2026-11-14 19:40:37'), (1438, 1043, 46, 1, '2026-11-14 19:38:00', '2026-11-14 19:40:08'),
(1439, 1043, 47, 1, '2026-11-14 19:38:00', '2026-11-14 19:39:24'), (1440, 1034, 6, 1, '2026-11-14 19:40:00', '2026-11-14 19:54:55'),
(1441, 1034, 11, 1, '2026-11-14 19:40:00', '2026-11-14 19:40:41'), (1442, 1034, 19, 1, '2026-11-14 19:40:00', '2026-11-14 19:54:55'),
(1443, 1034, 40, 1, '2026-11-14 19:40:00', '2026-11-14 19:51:55'), (1444, 1034, 43, 1, '2026-11-14 19:40:00', '2026-11-14 19:42:37'),
(1445, 1034, 44, 2, '2026-11-14 19:40:00', '2026-11-14 19:41:19'), (1446, 1036, 11, 1, '2026-11-14 19:40:00', '2026-11-14 19:40:52'),
(1447, 1039, 2, 2, '2026-11-14 19:40:00', '2026-11-14 19:49:33'), (1448, 1039, 9, 2, '2026-11-14 19:40:00', '2026-11-14 19:40:49'),
(1449, 1043, 3, 1, '2026-11-14 19:41:00', '2026-11-14 19:54:00'), (1450, 1043, 8, 1, '2026-11-14 19:41:00', '2026-11-14 19:43:55'),
(1451, 1043, 9, 1, '2026-11-14 19:41:00', '2026-11-14 19:45:46'), (1452, 1043, 11, 1, '2026-11-14 19:41:00', '2026-11-14 19:43:55'),
(1453, 1043, 27, 1, '2026-11-14 19:41:00', '2026-11-14 19:50:55'), (1454, 1043, 30, 1, '2026-11-14 19:41:00', '2026-11-14 19:55:55'),
(1455, 1043, 34, 1, '2026-11-14 19:41:00', '2026-11-14 19:58:24'), (1456, 1043, 35, 1, '2026-11-14 19:41:00', '2026-11-14 19:55:07'),
(1457, 1043, 37, 1, '2026-11-14 19:41:00', '2026-11-14 19:57:42'), (1458, 1043, 43, 1, '2026-11-14 19:41:00', '2026-11-14 19:42:10'),
(1459, 1040, 34, 1, '2026-11-14 19:42:00', '2026-11-14 20:06:55'), (1460, 1040, 44, 1, '2026-11-14 19:42:00', '2026-11-14 19:44:54');
INSERT INTO gui_mon VALUES (1433, 1460);
-- 19:42 B04: HD-20261114-0024, 748.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1024, 'HD-20261114-0024', 1025, '2026-11-14', 4, 7, 6, '2026-11-14 19:37:54');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1024, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1025 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1024;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10240, 1024, 2, 748000, NULL, 'FT26318-0024', '2026-11-14 19:42:14', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 19:42:14', phan_ca_id = 12 WHERE id = 1024;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 4;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1461, 1044, 11, 1, '2026-11-14 19:45:00', '2026-11-14 19:47:26'), (1462, 1044, 12, 2, '2026-11-14 19:45:00', '2026-11-14 19:46:38');
INSERT INTO gui_mon VALUES (1461, 1462);
-- 19:47 B11: HD-20261114-0025, 741.000 đồng
INSERT INTO de_nghi_giam_gia (id, don_goi_mon_id, loai_giam, muc_giam, so_tien_giam, ty_le_tren_tam_tinh, nhom_ly_do, ly_do_chi_tiet, nguoi_de_nghi_id, thoi_diem_de_nghi, cap_duyet) VALUES
(2, 1027, 'Số tiền', 150000, 150000, 16.84, 'Khác', 'Khách quen của quán, quản lý ca giảm thêm', 6, '2026-11-14 19:40:42', 'Quản lý ca');
UPDATE de_nghi_giam_gia SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-14 19:42:42' WHERE id = 2;
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1025, 'HD-20261114-0025', 1027, '2026-11-14', 3, 7, 6, '2026-11-14 19:44:42');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1250, 1025, 1250, 6, 0, 0, 0), (1251, 1025, 1251, 3, 0, 0, 0), (1252, 1025, 1252, 3, 0, 0, 0), (1253, 1025, 1253, 2, 1, 22727, 0),
(1254, 1025, 1254, 1, 1, 27273, 0), (1255, 1025, 1255, 1, 0, 0, 0), (1256, 1025, 1256, 1, 0, 0, 0), (1257, 1025, 1257, 1, 1, 9091, 0),
(1299, 1025, 1299, 1, 1, 27273, 0), (1300, 1025, 1300, 1, 1, 63636, 0), (1301, 1025, 1301, 1, 0, 0, 0), (1336, 1025, 1336, 1, 0, 0, 0),
(1365, 1025, 1365, 1, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, tien_giam_ngoai_ct = 150000 WHERE id = 1025;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10250, 1025, 2, 741000, NULL, 'FT26318-0025', '2026-11-14 19:47:29', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 19:47:29', phan_ca_id = 12 WHERE id = 1025;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 11;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1045, 'OD-20261114-045', '2026-11-14', 21, 4, '2026-11-14 19:52:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1045 AND 1045;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1463, 1044, 2, 1, '2026-11-14 19:48:00', '2026-11-14 19:57:55'), (1464, 1044, 3, 2, '2026-11-14 19:48:00', '2026-11-14 19:55:55'),
(1465, 1044, 34, 1, '2026-11-14 19:48:00', '2026-11-14 20:17:51'), (1466, 1041, 8, 1, '2026-11-14 19:50:00', '2026-11-14 19:52:55'),
(1467, 1041, 11, 3, '2026-11-14 19:50:00', '2026-11-14 19:52:36'), (1468, 1041, 43, 1, '2026-11-14 19:50:00', '2026-11-14 19:50:52'),
(1469, 1034, 2, 1, '2026-11-14 19:52:00', '2026-11-14 20:01:53'), (1470, 1034, 8, 3, '2026-11-14 19:52:00', '2026-11-14 19:54:26'),
(1471, 1034, 11, 1, '2026-11-14 19:52:00', '2026-11-14 19:52:58'), (1472, 1034, 14, 1, '2026-11-14 19:52:00', '2026-11-14 20:03:33');
INSERT INTO gui_mon VALUES (1463, 1472);
-- 19:53 B07: HD-20261114-0026, 626.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1026, 'HD-20261114-0026', 1028, '2026-11-14', 3, 7, 6, '2026-11-14 19:49:54');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1026, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1028 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1026;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10260, 1026, 1, 626000, 700000, NULL, '2026-11-14 19:53:41', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 19:53:41', phan_ca_id = 12 WHERE id = 1026;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 7;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1473, 1036, 9, 1, '2026-11-14 19:54:00', '2026-11-14 19:56:33');
INSERT INTO gui_mon VALUES (1473, 1473);

-- 19:55 và 20:10 gọi thêm ngô chiên bơ (lần 2 là khách gọi trùng)
INSERT INTO dong_order (id, don_goi_mon_id, mon_id, so_luong_goi, gia_luc_goi, ghi_chu, nguoi_goi_id, thoi_diem_goi, han_ra_mon, trang_thai) VALUES
(7, 1, 3, 1, 50000, NULL,              7, '2026-11-14 19:55:00', '2026-11-14 20:03:00', 'Chờ làm');
INSERT INTO giu_ton (dong_order_id, nguyen_lieu_id, luong_moi_don_vi, luong_giu, thoi_diem_giu) VALUES
(7, 4, 0.1, 0.1, '2026-11-14 19:55:00');

-- ===== Các bàn khác, 19:55–20:10 =====
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1046, 'OD-20261114-046', '2026-11-14', 17, 3, '2026-11-14 19:59:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1046 AND 1046;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1474, 1045, 8, 2, '2026-11-14 19:55:00', '2026-11-14 19:56:36'), (1475, 1045, 9, 6, '2026-11-14 19:55:00', '2026-11-14 19:56:11'),
(1476, 1045, 12, 4, '2026-11-14 19:55:00', '2026-11-14 19:57:02'), (1477, 1045, 43, 1, '2026-11-14 19:55:00', '2026-11-14 19:56:38'),
(1478, 1045, 45, 2, '2026-11-14 19:55:00', '2026-11-14 19:57:51'), (1479, 1038, 21, 1, '2026-11-14 19:56:00', '2026-11-14 20:10:55'),
(1480, 1045, 1, 1, '2026-11-14 19:58:00', '2026-11-14 20:08:00'), (1481, 1045, 4, 1, '2026-11-14 19:58:00', '2026-11-14 20:23:00'),
(1482, 1045, 8, 1, '2026-11-14 19:58:00', '2026-11-14 19:59:47'), (1483, 1045, 9, 7, '2026-11-14 19:58:00', '2026-11-14 20:00:20'),
(1484, 1045, 22, 1, '2026-11-14 19:58:00', '2026-11-14 20:06:46'), (1485, 1045, 28, 1, '2026-11-14 19:58:00', '2026-11-14 20:09:55'),
(1486, 1045, 43, 2, '2026-11-14 19:58:00', '2026-11-14 19:59:50'), (1487, 1045, 44, 2, '2026-11-14 19:58:00', '2026-11-14 20:00:13'),
(1488, 1045, 45, 1, '2026-11-14 19:58:00', '2026-11-14 19:59:52'), (1489, 1045, 46, 1, '2026-11-14 19:58:00', '2026-11-14 19:58:49'),
(1490, 1040, 8, 1, '2026-11-14 19:59:00', '2026-11-14 20:01:55'), (1491, 1040, 9, 2, '2026-11-14 19:59:00', '2026-11-14 20:00:48'),
(1492, 1040, 11, 1, '2026-11-14 19:59:00', '2026-11-14 20:00:39'), (1493, 1040, 43, 1, '2026-11-14 19:59:00', '2026-11-14 20:01:55'),
(1494, 1040, 44, 1, '2026-11-14 19:59:00', '2026-11-14 20:01:55'), (1495, 1040, 45, 2, '2026-11-14 19:59:00', '2026-11-14 20:01:05'),
(1496, 1042, 11, 1, '2026-11-14 19:59:00', '2026-11-14 20:01:47');
INSERT INTO gui_mon VALUES (1474, 1496);
-- 20:00 S04: HD-20261114-0027, 438.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1027, 'HD-20261114-0027', 1029, '2026-11-14', 2, 10, 6, '2026-11-14 19:58:01');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1027, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1029 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1027;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10270, 1027, 1, 438000, 450000, NULL, '2026-11-14 20:00:36', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 20:00:36', phan_ca_id = 12 WHERE id = 1027;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 20;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1497, 1046, 12, 3, '2026-11-14 20:02:00', '2026-11-14 20:04:05'), (1498, 1046, 44, 1, '2026-11-14 20:02:00', '2026-11-14 20:04:13'),
(1499, 1044, 11, 1, '2026-11-14 20:04:00', '2026-11-14 20:06:26');
INSERT INTO gui_mon VALUES (1497, 1499);
-- 20:04 B13: HD-20261114-0028, 481.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1028, 'HD-20261114-0028', 1030, '2026-11-14', 2, 7, 6, '2026-11-14 20:01:18');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1028, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1030 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1028;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10280, 1028, 3, 481000, NULL, 'POS26318-0028', '2026-11-14 20:04:56', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 20:04:56', phan_ca_id = 12 WHERE id = 1028;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 13;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1047, 'OD-20261114-047', '2026-11-14', 6, 5, '2026-11-14 20:06:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1047 AND 1047;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1500, 1026, 3, 2, '2026-11-14 20:05:00', '2026-11-14 20:12:55'), (1501, 1046, 11, 3, '2026-11-14 20:05:00', '2026-11-14 20:07:43'),
(1502, 1046, 19, 1, '2026-11-14 20:05:00', '2026-11-14 20:19:55'), (1503, 1046, 31, 1, '2026-11-14 20:05:00', '2026-11-14 20:14:16'),
(1504, 1046, 36, 1, '2026-11-14 20:05:00', '2026-11-14 20:19:55'), (1505, 1046, 38, 1, '2026-11-14 20:05:00', '2026-11-14 20:21:31'),
(1506, 1036, 3, 1, '2026-11-14 20:06:00', '2026-11-14 20:13:55'), (1507, 1036, 18, 1, '2026-11-14 20:06:00', '2026-11-14 20:20:36'),
(1508, 1043, 9, 1, '2026-11-14 20:06:00', '2026-11-14 20:06:49'), (1509, 1043, 43, 1, '2026-11-14 20:06:00', '2026-11-14 20:08:55'),
(1510, 1038, 9, 3, '2026-11-14 20:08:00', '2026-11-14 20:10:21'), (1511, 1038, 17, 1, '2026-11-14 20:08:00', '2026-11-14 20:21:02'),
(1512, 1038, 46, 1, '2026-11-14 20:08:00', '2026-11-14 20:10:04'), (1513, 1041, 9, 7, '2026-11-14 20:08:00', '2026-11-14 20:10:14'),
(1514, 1041, 10, 1, '2026-11-14 20:08:00', '2026-11-14 20:10:55');
INSERT INTO gui_mon VALUES (1500, 1514);

INSERT INTO dong_order (id, don_goi_mon_id, mon_id, so_luong_goi, gia_luc_goi, ghi_chu, nguoi_goi_id, thoi_diem_goi, han_ra_mon, trang_thai) VALUES
(8, 1, 3, 1, 50000, 'Khách gọi trùng', 7, '2026-11-14 20:10:00', '2026-11-14 20:18:00', 'Chờ làm');
INSERT INTO giu_ton (dong_order_id, nguyen_lieu_id, luong_moi_don_vi, luong_giu, thoi_diem_giu) VALUES
(8, 4, 0.1, 0.1, '2026-11-14 20:10:00');
UPDATE dong_order SET trang_thai = 'Đã phục vụ', thoi_diem_bat_dau = '2026-11-14 19:57:00',
       thoi_diem_xong = '2026-11-14 20:03:00', thoi_diem_phuc_vu = '2026-11-14 20:04:00', nguoi_phuc_vu_id = 7 WHERE id = 7;
UPDATE dong_order SET trang_thai = 'Đã xong', thoi_diem_bat_dau = '2026-11-14 20:12:00',
       thoi_diem_xong = '2026-11-14 20:17:00' WHERE id = 8;

-- ===== Các bàn khác, 20:10–20:22 =====
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1515, 1037, 11, 1, '2026-11-14 20:10:00', '2026-11-14 20:12:55'), (1516, 1047, 9, 2, '2026-11-14 20:10:00', '2026-11-14 20:11:01'),
(1517, 1047, 10, 1, '2026-11-14 20:10:00', '2026-11-14 20:12:07'), (1518, 1047, 11, 2, '2026-11-14 20:10:00', '2026-11-14 20:11:36'),
(1519, 1047, 12, 5, '2026-11-14 20:10:00', '2026-11-14 20:12:45'), (1520, 1047, 44, 1, '2026-11-14 20:10:00', '2026-11-14 20:10:49');
INSERT INTO gui_mon VALUES (1515, 1520);
-- 20:10 P02: HD-20261114-0029, 1.553.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1029, 'HD-20261114-0029', 1032, '2026-11-14', 8, 8, 6, '2026-11-14 20:07:57');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1304, 1029, 1304, 5, 0, 0, 7489), (1305, 1029, 1305, 8, 0, 0, 2397), (1306, 1029, 1306, 1, 0, 0, 9986), (1307, 1029, 1307, 2, 1, 6562, 12326),
(1308, 1029, 1308, 1, 1, 9086, 17067), (1309, 1029, 1309, 1, 1, 7572, 14223), (1310, 1029, 1310, 1, 0, 0, 1498), (1311, 1029, 1311, 2, 0, 0, 1997),
(1312, 1029, 1312, 1, 1, 7571, 14223), (1313, 1029, 1313, 1, 1, 4038, 7585), (1352, 1029, 1352, 1, 0, 0, 1797), (1396, 1029, 1396, 2, 1, 18171, 34135),
(1397, 1029, 1397, 2, 0, 0, 3595), (1398, 1029, 1398, 1, 0, 0, 1498), (1399, 1029, 1399, 1, 0, 0, 1198), (1400, 1029, 1400, 1, 0, 0, 9986);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 53000, phu_thu_phong_rieng = 141000 WHERE id = 1029;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10290, 1029, 1, 1553000, 1600000, NULL, '2026-11-14 20:10:54', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 20:10:54', phan_ca_id = 12 WHERE id = 1029;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 28;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1048, 'OD-20261114-048', '2026-11-14', 13, 4, '2026-11-14 20:13:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1048 AND 1048;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1521, 1039, 33, 1, '2026-11-14 20:12:00', '2026-11-14 20:25:38'), (1522, 1039, 43, 1, '2026-11-14 20:12:00', '2026-11-14 20:14:55'),
(1523, 1047, 2, 1, '2026-11-14 20:13:00', '2026-11-14 20:22:55'), (1524, 1047, 7, 1, '2026-11-14 20:13:00', '2026-11-14 20:24:55'),
(1525, 1047, 8, 1, '2026-11-14 20:13:00', '2026-11-14 20:15:06'), (1526, 1047, 9, 1, '2026-11-14 20:13:00', '2026-11-14 20:15:50'),
(1527, 1047, 11, 1, '2026-11-14 20:13:00', '2026-11-14 20:15:17'), (1528, 1047, 46, 1, '2026-11-14 20:13:00', '2026-11-14 20:15:52');
INSERT INTO gui_mon VALUES (1521, 1528);
-- 20:15 B15: HD-20261114-0030, 461.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1030, 'HD-20261114-0030', 1033, '2026-11-14', 2, 7, 6, '2026-11-14 20:11:38');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1030, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1033 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1030;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10300, 1030, 2, 461000, NULL, 'FT26318-0030', '2026-11-14 20:15:25', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 20:15:25', phan_ca_id = 12 WHERE id = 1030;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 15;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1049, 'OD-20261114-049', '2026-11-14', 20, 2, '2026-11-14 20:19:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1049 AND 1049;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1529, 1048, 12, 4, '2026-11-14 20:16:00', '2026-11-14 20:18:55'), (1530, 1042, 9, 2, '2026-11-14 20:17:00', '2026-11-14 20:19:44'),
(1531, 1042, 11, 1, '2026-11-14 20:17:00', '2026-11-14 20:19:18'), (1532, 1043, 1, 1, '2026-11-14 20:19:00', '2026-11-14 20:23:55'),
(1533, 1043, 2, 1, '2026-11-14 20:19:00', '2026-11-14 20:28:15'), (1534, 1043, 8, 1, '2026-11-14 20:19:00', '2026-11-14 20:20:47'),
(1535, 1043, 11, 1, '2026-11-14 20:19:00', '2026-11-14 20:20:32'), (1536, 1043, 40, 1, '2026-11-14 20:19:00', '2026-11-14 20:30:55'),
(1537, 1043, 43, 1, '2026-11-14 20:19:00', '2026-11-14 20:20:45'), (1538, 1045, 3, 1, '2026-11-14 20:19:00', '2026-11-14 20:26:55'),
(1539, 1045, 8, 2, '2026-11-14 20:19:00', '2026-11-14 20:21:40'), (1540, 1045, 9, 1, '2026-11-14 20:19:00', '2026-11-14 20:20:36'),
(1541, 1045, 10, 1, '2026-11-14 20:19:00', '2026-11-14 20:21:44'), (1542, 1045, 43, 1, '2026-11-14 20:19:00', '2026-11-14 20:21:43'),
(1543, 1048, 3, 1, '2026-11-14 20:19:00', '2026-11-14 20:26:55'), (1544, 1048, 5, 1, '2026-11-14 20:19:00', '2026-11-14 20:38:50'),
(1545, 1048, 6, 1, '2026-11-14 20:19:00', '2026-11-14 20:32:52'), (1546, 1048, 8, 2, '2026-11-14 20:19:00', '2026-11-14 20:21:55'),
(1547, 1048, 9, 3, '2026-11-14 20:19:00', '2026-11-14 20:21:52'), (1548, 1048, 22, 1, '2026-11-14 20:19:00', '2026-11-14 20:28:55');
UPDATE nhap_goi SET phuc_vu = 0 WHERE id IN (1533);   -- làm xong nhưng không bưng ra, hủy ở dưới
INSERT INTO gui_mon VALUES (1529, 1548);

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

-- ===== Các bàn khác, 20:22–20:31 =====
-- 20:22 P03: HD-20261114-0031, 1.914.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1031, 'HD-20261114-0031', 1034, '2026-11-14', 9, 8, 6, '2026-11-14 20:18:49');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1326, 1031, 1326, 2, 0, 0, 3600), (1327, 1031, 1327, 2, 0, 0, 4000), (1328, 1031, 1328, 2, 0, 0, 2000), (1329, 1031, 1329, 9, 0, 0, 2700),
(1330, 1031, 1330, 1, 1, 14110, 26589), (1331, 1031, 1331, 6, 0, 0, 9000), (1332, 1031, 1332, 2, 0, 0, 4000), (1333, 1031, 1333, 1, 1, 6047, 11395),
(1334, 1031, 1334, 1, 1, 16126, 30388), (1335, 1031, 1335, 1, 0, 0, 8000), (1385, 1031, 1385, 1, 0, 0, 1800), (1386, 1031, 1386, 4, 0, 0, 6000),
(1440, 1031, 1440, 1, 1, 6047, 11395), (1441, 1031, 1441, 1, 0, 0, 1000), (1442, 1031, 1442, 1, 1, 7055, 13295), (1443, 1031, 1443, 1, 1, 3780, 7122),
(1444, 1031, 1444, 1, 0, 0, 2500), (1445, 1031, 1445, 2, 0, 0, 2400), (1469, 1031, 1469, 1, 1, 3276, 6172), (1470, 1031, 1470, 3, 0, 0, 5400),
(1471, 1031, 1471, 1, 0, 0, 1000), (1472, 1031, 1472, 1, 1, 7559, 14244);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 64000, phu_thu_phong_rieng = 174000 WHERE id = 1031;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10310, 1031, 2, 1914000, NULL, 'FT26318-0031', '2026-11-14 20:22:18', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 20:22:18', phan_ca_id = 12 WHERE id = 1031;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 29;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1050, 'OD-20261114-050', '2026-11-14', 27, 7, '2026-11-14 20:26:00', 2);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1050 AND 1050;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1549, 1040, 1, 1, '2026-11-14 20:23:00', '2026-11-14 20:27:55'), (1550, 1040, 8, 1, '2026-11-14 20:23:00', '2026-11-14 20:24:18'),
(1551, 1040, 11, 2, '2026-11-14 20:23:00', '2026-11-14 20:24:42'), (1552, 1040, 17, 1, '2026-11-14 20:23:00', '2026-11-14 20:36:29'),
(1553, 1040, 44, 1, '2026-11-14 20:23:00', '2026-11-14 20:25:55'), (1554, 1049, 9, 3, '2026-11-14 20:23:00', '2026-11-14 20:25:01'),
(1555, 1049, 11, 2, '2026-11-14 20:23:00', '2026-11-14 20:25:45'), (1556, 1049, 12, 2, '2026-11-14 20:23:00', '2026-11-14 20:24:45'),
(1557, 1049, 4, 1, '2026-11-14 20:24:00', '2026-11-14 20:40:04'), (1558, 1049, 9, 1, '2026-11-14 20:24:00', '2026-11-14 20:24:53'),
(1559, 1049, 24, 1, '2026-11-14 20:24:00', '2026-11-14 20:33:55'), (1560, 1049, 28, 1, '2026-11-14 20:24:00', '2026-11-14 20:38:21'),
(1561, 1049, 29, 1, '2026-11-14 20:24:00', '2026-11-14 20:33:55'), (1562, 1046, 2, 1, '2026-11-14 20:25:00', '2026-11-14 20:34:55'),
(1563, 1046, 9, 1, '2026-11-14 20:25:00', '2026-11-14 20:26:24');
INSERT INTO gui_mon VALUES (1549, 1563);
-- 20:26 B16: HD-20261114-0032, 513.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1032, 'HD-20261114-0032', 1035, '2026-11-14', 2, 7, 6, '2026-11-14 20:23:44');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1032, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1035 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1032;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10320, 1032, 2, 513000, NULL, 'FT26318-0032', '2026-11-14 20:26:40', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 20:26:40', phan_ca_id = 12 WHERE id = 1032;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 16;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1564, 1050, 9, 2, '2026-11-14 20:29:00', '2026-11-14 20:31:11'), (1565, 1050, 10, 1, '2026-11-14 20:29:00', '2026-11-14 20:31:48'),
(1566, 1050, 12, 7, '2026-11-14 20:29:00', '2026-11-14 20:30:49'), (1567, 1050, 6, 1, '2026-11-14 20:30:00', '2026-11-14 20:40:37'),
(1568, 1050, 8, 1, '2026-11-14 20:30:00', '2026-11-14 20:31:22'), (1569, 1050, 9, 5, '2026-11-14 20:30:00', '2026-11-14 20:32:55'),
(1570, 1050, 28, 1, '2026-11-14 20:30:00', '2026-11-14 20:40:54'), (1571, 1050, 35, 1, '2026-11-14 20:30:00', '2026-11-14 20:44:41'),
(1572, 1050, 36, 1, '2026-11-14 20:30:00', '2026-11-14 20:44:55'), (1573, 1050, 38, 1, '2026-11-14 20:30:00', '2026-11-14 20:45:42');
INSERT INTO gui_mon VALUES (1564, 1573);
-- Hủy sau chế biến, quản lý ca duyệt: B14, 65.000 đồng theo giá bán
INSERT INTO huy_mon (id, dong_order_id, so_luong, giai_doan, ly_do, nguoi_de_nghi_id, thoi_diem_de_nghi, trang_thai) VALUES
(1003, 1533, 1, 'Sau chế biến', 'Khách báo nhầm món, bếp đã chiên xong', 7, '2026-11-14 20:29:15', 'Chờ duyệt');
UPDATE huy_mon SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-14 20:30:15', gia_tri_hao_hut = 0 WHERE id = 1003;
UPDATE dong_order SET trang_thai = 'Hủy sau chế biến' WHERE id = 1533;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1574, 1026, 5, 1, '2026-11-14 20:31:00', '2026-11-14 20:41:03'), (1575, 1026, 9, 1, '2026-11-14 20:31:00', '2026-11-14 20:33:46'),
(1576, 1026, 11, 1, '2026-11-14 20:31:00', '2026-11-14 20:32:11'), (1577, 1041, 8, 1, '2026-11-14 20:31:00', '2026-11-14 20:33:54'),
(1578, 1041, 10, 1, '2026-11-14 20:31:00', '2026-11-14 20:31:43'), (1579, 1041, 46, 1, '2026-11-14 20:31:00', '2026-11-14 20:33:55');
INSERT INTO gui_mon VALUES (1574, 1579);

-- 20:31 Bàn S02 (order OD-20261114-026) vừa giữ đĩa mực cuối: tồn khả dụng của mực về 0
INSERT INTO nhat_ky_het_ton (nguyen_lieu_id, ngay_kd, thoi_diem_het) VALUES (7, '2026-11-14', '2026-11-14 20:31:00');
UPDATE mon SET trang_thai = 'Tạm ngưng', ly_do_tam_ngung = 'Hết tồn' WHERE id = 5;
INSERT INTO nhat_ky_trang_thai_mon (mon_id, trang_thai_cu, trang_thai_moi, nguyen_nhan, thoi_diem) VALUES
(5, 'Đang bán', 'Tạm ngưng', 'Hết tồn', '2026-11-14 20:31:00');

-- ===== Các bàn khác, 20:31–20:38 =====
-- 20:32 S06: HD-20261114-0033, 704.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1033, 'HD-20261114-0033', 1036, '2026-11-14', 3, 10, 6, '2026-11-14 20:28:51');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1033, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1036 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1033;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10330, 1033, 2, 704000, NULL, 'FT26318-0033', '2026-11-14 20:32:36', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 20:32:36', phan_ca_id = 12 WHERE id = 1033;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 22;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1051, 'OD-20261114-051', '2026-11-14', 28, 8, '2026-11-14 20:33:00', 2);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1051 AND 1051;
INSERT INTO nhat_ky_goi_bi_chan (id, ngay_kd, thoi_diem, don_goi_mon_id, mon_id, so_luong_goi, so_phan_con_lai, nguon, nhan_vien_id) VALUES
(1001, '2026-11-14', '2026-11-14 20:34:00', 1045, 5, 1, 0, 'Phục vụ', 10);   -- S05 gọi mực nướng
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1580, 1044, 9, 1, '2026-11-14 20:37:00', '2026-11-14 20:38:08'), (1581, 1044, 11, 1, '2026-11-14 20:37:00', '2026-11-14 20:39:55'),
(1582, 1051, 11, 2, '2026-11-14 20:37:00', '2026-11-14 20:39:55'), (1583, 1051, 12, 8, '2026-11-14 20:37:00', '2026-11-14 20:38:41');
INSERT INTO gui_mon VALUES (1580, 1583);

-- 20:38 B05 gọi mực nướng sa tế: bị chặn
INSERT INTO nhat_ky_goi_bi_chan (id, ngay_kd, thoi_diem, don_goi_mon_id, mon_id, so_luong_goi, so_phan_con_lai, nguon, nhan_vien_id) VALUES
(1, '2026-11-14', '2026-11-14 20:38:00', 1, 5, 1, 0, 'Phục vụ', 7);

-- ===== Các bàn khác, 20:38–21:46 =====
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1584, 1047, 4, 1, '2026-11-14 20:38:00', '2026-11-14 20:52:50'), (1585, 1047, 9, 1, '2026-11-14 20:38:00', '2026-11-14 20:40:55'),
(1586, 1047, 32, 1, '2026-11-14 20:38:00', '2026-11-14 20:52:55'), (1587, 1047, 40, 1, '2026-11-14 20:38:00', '2026-11-14 20:49:55'),
(1588, 1047, 43, 1, '2026-11-14 20:38:00', '2026-11-14 20:38:44'), (1589, 1047, 45, 2, '2026-11-14 20:38:00', '2026-11-14 20:40:37');
INSERT INTO gui_mon VALUES (1584, 1589);
-- 20:38 B02: HD-20261114-0034, 557.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1034, 'HD-20261114-0034', 1037, '2026-11-14', 3, 7, 6, '2026-11-14 20:35:53');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1034, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1037 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1034;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10340, 1034, 2, 557000, NULL, 'FT26318-0034', '2026-11-14 20:38:52', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 20:38:52', phan_ca_id = 12 WHERE id = 1034;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 2;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1052, 'OD-20261114-052', '2026-11-14', 10, 3, '2026-11-14 20:41:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1052 AND 1052;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1590, 1042, 11, 2, '2026-11-14 20:39:00', '2026-11-14 20:41:37'), (1591, 1045, 8, 2, '2026-11-14 20:39:00', '2026-11-14 20:41:25'),
(1592, 1045, 11, 4, '2026-11-14 20:39:00', '2026-11-14 20:41:13'), (1593, 1045, 43, 1, '2026-11-14 20:39:00', '2026-11-14 20:41:13'),
(1594, 1051, 6, 1, '2026-11-14 20:39:00', '2026-11-14 20:49:34'), (1595, 1051, 7, 1, '2026-11-14 20:39:00', '2026-11-14 20:50:55'),
(1596, 1051, 9, 3, '2026-11-14 20:39:00', '2026-11-14 20:40:41'), (1597, 1051, 17, 1, '2026-11-14 20:39:00', '2026-11-14 20:53:55'),
(1598, 1051, 21, 1, '2026-11-14 20:39:00', '2026-11-14 20:48:31'), (1599, 1051, 30, 1, '2026-11-14 20:39:00', '2026-11-14 20:53:31'),
(1600, 1051, 45, 1, '2026-11-14 20:39:00', '2026-11-14 20:40:45'), (1601, 1048, 4, 1, '2026-11-14 20:41:00', '2026-11-14 21:00:29'),
(1602, 1048, 11, 1, '2026-11-14 20:41:00', '2026-11-14 20:42:08'), (1603, 1048, 14, 1, '2026-11-14 20:41:00', '2026-11-14 20:51:02'),
(1604, 1043, 9, 1, '2026-11-14 20:42:00', '2026-11-14 20:43:12'), (1605, 1043, 10, 1, '2026-11-14 20:42:00', '2026-11-14 20:44:26'),
(1606, 1043, 46, 1, '2026-11-14 20:42:00', '2026-11-14 20:44:49');
INSERT INTO gui_mon VALUES (1590, 1606);
-- 20:43 P04: HD-20261114-0035, 1.772.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1035, 'HD-20261114-0035', 1038, '2026-11-14', 8, 8, 6, '2026-11-14 20:40:47');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1362, 1035, 1362, 3, 0, 0, 4497), (1363, 1035, 1363, 8, 0, 0, 2399), (1364, 1035, 1364, 1, 0, 0, 2498), (1366, 1035, 1366, 3, 1, 9711, 18517),
(1367, 1035, 1367, 1, 1, 5976, 11395), (1368, 1035, 1368, 1, 1, 13943, 26589), (1369, 1035, 1369, 1, 0, 0, 1799), (1370, 1035, 1370, 4, 0, 0, 3998),
(1371, 1035, 1371, 1, 1, 5976, 11395), (1372, 1035, 1372, 1, 1, 6474, 12345), (1373, 1035, 1373, 1, 1, 2988, 5698), (1374, 1035, 1374, 1, 1, 6474, 12345),
(1375, 1035, 1375, 2, 0, 0, 4997), (1425, 1035, 1425, 2, 0, 0, 3598), (1426, 1035, 1426, 3, 0, 0, 4497), (1427, 1035, 1427, 1, 0, 0, 1999),
(1479, 1035, 1479, 1, 1, 4980, 9496), (1510, 1035, 1510, 3, 0, 0, 4497), (1511, 1035, 1511, 1, 1, 5478, 10446), (1512, 1035, 1512, 1, 0, 0, 7995);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 62000, phu_thu_phong_rieng = 161000 WHERE id = 1035;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10350, 1035, 1, 1772000, 1800000, NULL, '2026-11-14 20:43:29', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 20:43:29', phan_ca_id = 12 WHERE id = 1035;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 30;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1607, 1052, 9, 1, '2026-11-14 20:44:00', '2026-11-14 20:46:55'), (1608, 1052, 11, 1, '2026-11-14 20:44:00', '2026-11-14 20:46:55'),
(1609, 1052, 12, 3, '2026-11-14 20:44:00', '2026-11-14 20:46:05'), (1610, 1049, 11, 1, '2026-11-14 20:45:00', '2026-11-14 20:47:46'),
(1611, 1052, 2, 1, '2026-11-14 20:45:00', '2026-11-14 20:54:13'), (1612, 1052, 8, 1, '2026-11-14 20:45:00', '2026-11-14 20:47:55'),
(1613, 1052, 9, 1, '2026-11-14 20:45:00', '2026-11-14 20:47:55'), (1614, 1052, 11, 1, '2026-11-14 20:45:00', '2026-11-14 20:47:36'),
(1615, 1052, 25, 1, '2026-11-14 20:45:00', '2026-11-14 20:54:07'), (1616, 1052, 35, 1, '2026-11-14 20:45:00', '2026-11-14 20:59:55'),
(1617, 1052, 45, 1, '2026-11-14 20:45:00', '2026-11-14 20:47:23');
INSERT INTO gui_mon VALUES (1607, 1617);
INSERT INTO nhat_ky_goi_bi_chan (id, ngay_kd, thoi_diem, don_goi_mon_id, mon_id, so_luong_goi, so_phan_con_lai, nguon, nhan_vien_id) VALUES
(1002, '2026-11-14', '2026-11-14 20:47:00', 1043, 5, 1, 0, 'Phục vụ', 7);   -- B14 gọi mực nướng
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1053, 'OD-20261114-053', '2026-11-14', 7, 3, '2026-11-14 20:50:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1053 AND 1053;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1618, 1046, 2, 1, '2026-11-14 20:49:00', '2026-11-14 21:02:43'), (1619, 1046, 9, 2, '2026-11-14 20:49:00', '2026-11-14 20:54:15'),
(1620, 1046, 10, 1, '2026-11-14 20:49:00', '2026-11-14 20:50:59');
INSERT INTO gui_mon VALUES (1618, 1620);
-- 20:50 S08: HD-20261114-0036, 704.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1036, 'HD-20261114-0036', 1039, '2026-11-14', 3, 10, 6, '2026-11-14 20:47:54');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1036, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1039 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1036;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10360, 1036, 1, 704000, 800000, NULL, '2026-11-14 20:50:40', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 20:50:40', phan_ca_id = 12 WHERE id = 1036;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 24;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1621, 1050, 2, 1, '2026-11-14 20:53:00', '2026-11-14 21:08:00'), (1622, 1050, 8, 1, '2026-11-14 20:53:00', '2026-11-14 20:55:55'),
(1623, 1050, 9, 3, '2026-11-14 20:53:00', '2026-11-14 20:55:55'), (1624, 1050, 11, 1, '2026-11-14 20:53:00', '2026-11-14 20:54:03'),
(1625, 1050, 46, 1, '2026-11-14 20:53:00', '2026-11-14 20:55:55'), (1626, 1050, 47, 1, '2026-11-14 20:53:00', '2026-11-14 20:55:55'),
(1627, 1053, 12, 3, '2026-11-14 20:54:00', '2026-11-14 20:54:48');
INSERT INTO gui_mon VALUES (1621, 1627);
-- 20:54 B09: HD-20261114-0037, 998.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1037, 'HD-20261114-0037', 1040, '2026-11-14', 5, 7, 6, '2026-11-14 20:50:23');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1387, 1037, 1387, 1, 0, 0, 0), (1388, 1037, 1388, 6, 0, 0, 0), (1389, 1037, 1389, 5, 0, 0, 0), (1390, 1037, 1390, 1, 1, 3250, 0),
(1391, 1037, 1391, 2, 0, 0, 0), (1392, 1037, 1392, 4, 0, 0, 0), (1393, 1037, 1393, 1, 1, 3000, 0), (1394, 1037, 1394, 1, 1, 3500, 0),
(1395, 1037, 1395, 1, 0, 0, 0), (1459, 1037, 1459, 1, 1, 13000, 0), (1460, 1037, 1460, 1, 0, 0, 0), (1490, 1037, 1490, 1, 0, 0, 0),
(1491, 1037, 1491, 2, 0, 0, 0), (1492, 1037, 1492, 1, 0, 0, 0), (1493, 1037, 1493, 1, 0, 0, 0), (1494, 1037, 1494, 1, 0, 0, 0),
(1495, 1037, 1495, 2, 0, 0, 0), (1549, 1037, 1549, 1, 1, 1750, 0), (1550, 1037, 1550, 1, 0, 0, 0), (1551, 1037, 1551, 2, 0, 0, 0),
(1552, 1037, 1552, 1, 1, 5500, 0), (1553, 1037, 1553, 1, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 30000 WHERE id = 1037;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10370, 1037, 2, 998000, NULL, 'FT26318-0037', '2026-11-14 20:54:39', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 20:54:39', phan_ca_id = 12 WHERE id = 1037;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 9;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1628, 1045, 1, 1, '2026-11-14 20:55:00', '2026-11-14 20:59:55'), (1629, 1045, 8, 1, '2026-11-14 20:55:00', '2026-11-14 20:57:49'),
(1630, 1045, 10, 2, '2026-11-14 20:55:00', '2026-11-14 20:56:40'), (1631, 1045, 45, 1, '2026-11-14 20:55:00', '2026-11-14 20:55:59'),
(1632, 1048, 24, 1, '2026-11-14 20:55:00', '2026-11-14 21:04:55'), (1633, 1048, 44, 1, '2026-11-14 20:55:00', '2026-11-14 20:57:08'),
(1634, 1053, 9, 1, '2026-11-14 20:55:00', '2026-11-14 20:57:55'), (1635, 1053, 13, 1, '2026-11-14 20:55:00', '2026-11-14 21:06:48'),
(1636, 1053, 18, 1, '2026-11-14 20:55:00', '2026-11-14 21:07:42'), (1637, 1053, 24, 1, '2026-11-14 20:55:00', '2026-11-14 21:04:55'),
(1638, 1053, 31, 1, '2026-11-14 20:55:00', '2026-11-14 21:07:43'), (1639, 1053, 37, 1, '2026-11-14 20:55:00', '2026-11-14 21:12:19');
INSERT INTO gui_mon VALUES (1628, 1639);
INSERT INTO nhat_ky_goi_bi_chan (id, ngay_kd, thoi_diem, don_goi_mon_id, mon_id, so_luong_goi, so_phan_con_lai, nguon, nhan_vien_id) VALUES
(1003, '2026-11-14', '2026-11-14 20:55:00', 1050, 5, 1, 0, 'Phục vụ', 8);   -- P01 gọi mực nướng
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1054, 'OD-20261114-054', '2026-11-14', 4, 2, '2026-11-14 20:58:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1054 AND 1054;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1640, 1047, 8, 3, '2026-11-14 20:57:00', '2026-11-14 20:59:51'), (1641, 1047, 11, 1, '2026-11-14 20:57:00', '2026-11-14 20:59:55'),
(1642, 1047, 21, 1, '2026-11-14 20:57:00', '2026-11-14 21:06:00'), (1643, 1047, 43, 3, '2026-11-14 20:57:00', '2026-11-14 20:59:25'),
(1644, 1047, 46, 1, '2026-11-14 20:57:00', '2026-11-14 20:59:55');
INSERT INTO gui_mon VALUES (1640, 1644);
-- 21:00 B12: HD-20261114-0038, 1.208.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1038, 'HD-20261114-0038', 1041, '2026-11-14', 4, 7, 6, '2026-11-14 20:57:42');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1409, 1038, 1409, 1, 0, 0, 0), (1410, 1038, 1410, 3, 0, 0, 0), (1411, 1038, 1411, 4, 0, 0, 0), (1412, 1038, 1412, 2, 0, 0, 0),
(1413, 1038, 1413, 1, 0, 0, 0), (1417, 1038, 1417, 1, 1, 3250, 0), (1418, 1038, 1418, 2, 1, 18000, 0), (1419, 1038, 1419, 2, 0, 0, 0),
(1420, 1038, 1420, 1, 1, 8000, 0), (1421, 1038, 1421, 1, 1, 3750, 0), (1422, 1038, 1422, 2, 0, 0, 0), (1466, 1038, 1466, 1, 0, 0, 0),
(1467, 1038, 1467, 3, 0, 0, 0), (1468, 1038, 1468, 1, 0, 0, 0), (1513, 1038, 1513, 7, 0, 0, 0), (1514, 1038, 1514, 1, 0, 0, 0),
(1577, 1038, 1577, 1, 0, 0, 0), (1578, 1038, 1578, 1, 0, 0, 0), (1579, 1038, 1579, 1, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 33000 WHERE id = 1038;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10380, 1038, 1, 1208000, 1300000, NULL, '2026-11-14 21:00:54', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 21:00:54', phan_ca_id = 12 WHERE id = 1038;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 12;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1645, 1051, 9, 6, '2026-11-14 21:01:00', '2026-11-14 21:02:38'), (1646, 1054, 9, 1, '2026-11-14 21:01:00', '2026-11-14 21:02:14'),
(1647, 1054, 12, 2, '2026-11-14 21:01:00', '2026-11-14 21:03:05'), (1648, 1054, 2, 1, '2026-11-14 21:04:00', '2026-11-14 21:13:55'),
(1649, 1054, 3, 1, '2026-11-14 21:04:00', '2026-11-14 21:17:00'), (1650, 1054, 6, 1, '2026-11-14 21:04:00', '2026-11-14 21:13:53'),
(1651, 1054, 9, 2, '2026-11-14 21:04:00', '2026-11-14 21:04:48'), (1652, 1054, 41, 1, '2026-11-14 21:04:00', '2026-11-14 21:19:46'),
(1653, 1054, 45, 2, '2026-11-14 21:04:00', '2026-11-14 21:05:17');
INSERT INTO gui_mon VALUES (1645, 1653);
-- 21:05 S07: HD-20261114-0039, 612.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1039, 'HD-20261114-0039', 1018, '2026-11-14', 3, 10, 6, '2026-11-14 21:01:58');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1039, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1018 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1039;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10390, 1039, 3, 431000, NULL, 'POS26318-0039', '2026-11-14 21:05:11', 6),
(10391, 1039, 2, 181000, NULL, 'FT26318-0039', '2026-11-14 21:05:11', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 21:05:11', phan_ca_id = 12 WHERE id = 1039;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 23;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1055, 'OD-20261114-055', '2026-11-14', 22, 2, '2026-11-14 21:07:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1055 AND 1055;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1654, 1050, 6, 1, '2026-11-14 21:08:00', '2026-11-14 21:19:47'), (1655, 1050, 8, 1, '2026-11-14 21:08:00', '2026-11-14 21:09:18'),
(1656, 1050, 9, 2, '2026-11-14 21:08:00', '2026-11-14 21:10:55'), (1657, 1050, 13, 1, '2026-11-14 21:08:00', '2026-11-14 21:22:55'),
(1658, 1050, 44, 1, '2026-11-14 21:08:00', '2026-11-14 21:09:54');
INSERT INTO gui_mon VALUES (1654, 1658);
INSERT INTO nhat_ky_goi_bi_chan (id, ngay_kd, thoi_diem, don_goi_mon_id, mon_id, so_luong_goi, so_phan_con_lai, nguon, nhan_vien_id) VALUES
(1004, '2026-11-14', '2026-11-14 21:09:00', 1047, 5, 1, 0, 'Phục vụ', 7);   -- B06 gọi mực nướng
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1659, 1055, 8, 2, '2026-11-14 21:10:00', '2026-11-14 21:12:24'), (1660, 1055, 9, 4, '2026-11-14 21:10:00', '2026-11-14 21:11:00'),
(1661, 1055, 11, 3, '2026-11-14 21:10:00', '2026-11-14 21:12:55'), (1662, 1055, 12, 2, '2026-11-14 21:10:00', '2026-11-14 21:11:39');
INSERT INTO gui_mon VALUES (1659, 1662);
-- 21:10 S09: HD-20261114-0040, 501.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1040, 'HD-20261114-0040', 1042, '2026-11-14', 2, 10, 6, '2026-11-14 21:07:11');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1040, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1042 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1040;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10400, 1040, 1, 501000, 600000, NULL, '2026-11-14 21:10:23', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 21:10:23', phan_ca_id = 12 WHERE id = 1040;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 25;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1663, 1055, 6, 2, '2026-11-14 21:13:00', '2026-11-14 21:26:28'), (1664, 1055, 39, 1, '2026-11-14 21:13:00', '2026-11-14 21:22:52'),
(1665, 1051, 8, 1, '2026-11-14 21:14:00', '2026-11-14 21:15:46');
INSERT INTO gui_mon VALUES (1663, 1665);
-- 21:15 Hoàn tiền HT-20261114-01 (mẫu 03 §2): đĩa mực nướng sa tế bàn S07 bị cháy, hoàn 150.000 tiền mặt, không hoàn nhập kho
INSERT INTO phieu_hoan_tien (id, so_phieu, hoa_don_id, ngay_kd, so_tien_hoan, phuong_thuc_tt_id, ly_do, nguoi_de_nghi_id, thoi_diem_lap, cap_duyet) VALUES
(1, 'HT-20261114-01', 1039, '2026-11-14', 150000, 1, 'Đĩa mực nướng sa tế bị cháy, khách phàn nàn sau khi thanh toán', 6, '2026-11-14 21:15:00', 'Quản lý ca');
INSERT INTO dong_hoan (id, phieu_hoan_tien_id, dong_hoa_don_id, so_luong, so_tien, da_phuc_vu, hoan_nhap_kho) VALUES
(1, 1, 1179, 1, 150000, 1, 0);
UPDATE phieu_hoan_tien SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-14 21:15:00', phan_ca_id = 12 WHERE id = 1;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1056, 'OD-20261114-056', '2026-11-14', 19, 2, '2026-11-14 21:16:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1056 AND 1056;
-- 21:17 B14: HD-20261114-0041, 1.295.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1041, 'HD-20261114-0041', 1043, '2026-11-14', 5, 7, 6, '2026-11-14 21:14:31');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1435, 1041, 1435, 2, 0, 0, 0), (1436, 1041, 1436, 2, 0, 0, 0), (1437, 1041, 1437, 5, 0, 0, 0), (1438, 1041, 1438, 1, 0, 0, 0),
(1439, 1041, 1439, 1, 0, 0, 0), (1449, 1041, 1449, 1, 1, 2515, 0), (1450, 1041, 1450, 1, 0, 0, 0), (1451, 1041, 1451, 1, 0, 0, 0),
(1452, 1041, 1452, 1, 0, 0, 0), (1453, 1041, 1453, 1, 1, 3773, 0), (1454, 1041, 1454, 1, 1, 3521, 0), (1455, 1041, 1455, 1, 1, 13080, 0),
(1456, 1041, 1456, 1, 1, 6037, 0), (1457, 1041, 1457, 1, 1, 6540, 0), (1458, 1041, 1458, 1, 0, 0, 0), (1508, 1041, 1508, 1, 0, 0, 0),
(1509, 1041, 1509, 1, 0, 0, 0), (1532, 1041, 1532, 1, 1, 1761, 0), (1534, 1041, 1534, 1, 0, 0, 0), (1535, 1041, 1535, 1, 0, 0, 0),
(1536, 1041, 1536, 1, 1, 3773, 0), (1537, 1041, 1537, 1, 0, 0, 0), (1604, 1041, 1604, 1, 0, 0, 0), (1605, 1041, 1605, 1, 0, 0, 0),
(1606, 1041, 1606, 1, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 41000 WHERE id = 1041;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10410, 1041, 1, 1295000, 1300000, NULL, '2026-11-14 21:17:11', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 21:17:11', phan_ca_id = 12 WHERE id = 1041;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 14;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1666, 1048, 11, 1, '2026-11-14 21:19:00', '2026-11-14 21:21:04'), (1667, 1056, 8, 1, '2026-11-14 21:20:00', '2026-11-14 21:22:51'),
(1668, 1056, 12, 2, '2026-11-14 21:20:00', '2026-11-14 21:22:55'), (1669, 1053, 8, 1, '2026-11-14 21:21:00', '2026-11-14 21:22:23'),
(1670, 1053, 9, 1, '2026-11-14 21:21:00', '2026-11-14 21:21:56'), (1671, 1056, 9, 2, '2026-11-14 21:21:00', '2026-11-14 21:23:50'),
(1672, 1056, 37, 1, '2026-11-14 21:21:00', '2026-11-14 21:40:06');
INSERT INTO gui_mon VALUES (1666, 1672);
-- 21:21 S02: HD-20261114-0042, 379.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1042, 'HD-20261114-0042', 1026, '2026-11-14', 2, 10, 6, '2026-11-14 21:18:15');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1042, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1026 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1042;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10420, 1042, 1, 379000, 400000, NULL, '2026-11-14 21:21:43', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 21:21:43', phan_ca_id = 12 WHERE id = 1042;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 18;
INSERT INTO nhat_ky_goi_bi_chan (id, ngay_kd, thoi_diem, don_goi_mon_id, mon_id, so_luong_goi, so_phan_con_lai, nguon, nhan_vien_id) VALUES
(1005, '2026-11-14', '2026-11-14 21:23:00', 1048, 5, 1, 0, 'Phục vụ', 7);   -- B13 gọi mực nướng
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1057, 'OD-20261114-057', '2026-11-14', 15, 3, '2026-11-14 21:24:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1057 AND 1057;
-- 21:25 S10: HD-20261114-0043, 476.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1043, 'HD-20261114-0043', 1044, '2026-11-14', 2, 10, 6, '2026-11-14 21:23:09');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1043, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1044 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1043;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10430, 1043, 1, 476000, 500000, NULL, '2026-11-14 21:25:52', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 21:25:52', phan_ca_id = 12 WHERE id = 1043;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 26;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1673, 1054, 11, 3, '2026-11-14 21:27:00', '2026-11-14 21:28:04'), (1674, 1057, 12, 3, '2026-11-14 21:27:00', '2026-11-14 21:29:40'),
(1675, 1057, 2, 1, '2026-11-14 21:30:00', '2026-11-14 21:39:55'), (1676, 1057, 4, 1, '2026-11-14 21:30:00', '2026-11-14 21:47:45'),
(1677, 1057, 13, 1, '2026-11-14 21:30:00', '2026-11-14 21:44:55'), (1678, 1057, 25, 1, '2026-11-14 21:30:00', '2026-11-14 21:44:55'),
(1679, 1050, 13, 1, '2026-11-14 21:31:00', '2026-11-14 21:42:22'), (1680, 1050, 45, 1, '2026-11-14 21:31:00', '2026-11-14 21:33:37');
INSERT INTO gui_mon VALUES (1673, 1680);
-- 21:32 S05: HD-20261114-0044, 1.207.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1044, 'HD-20261114-0044', 1045, '2026-11-14', 4, 10, 6, '2026-11-14 21:29:28');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1474, 1044, 1474, 2, 0, 0, 0), (1475, 1044, 1475, 6, 0, 0, 0), (1476, 1044, 1476, 4, 0, 0, 0), (1477, 1044, 1477, 1, 0, 0, 0),
(1478, 1044, 1478, 2, 0, 0, 0), (1480, 1044, 1480, 1, 1, 1769, 0), (1481, 1044, 1481, 1, 1, 9099, 0), (1482, 1044, 1482, 1, 0, 0, 0),
(1483, 1044, 1483, 7, 0, 0, 0), (1484, 1044, 1484, 1, 1, 2275, 0), (1485, 1044, 1485, 1, 1, 5560, 0), (1486, 1044, 1486, 2, 0, 0, 0),
(1487, 1044, 1487, 2, 0, 0, 0), (1488, 1044, 1488, 1, 0, 0, 0), (1489, 1044, 1489, 1, 0, 0, 0), (1538, 1044, 1538, 1, 1, 2528, 0),
(1539, 1044, 1539, 2, 0, 0, 0), (1540, 1044, 1540, 1, 0, 0, 0), (1541, 1044, 1541, 1, 0, 0, 0), (1542, 1044, 1542, 1, 0, 0, 0),
(1591, 1044, 1591, 2, 0, 0, 0), (1592, 1044, 1592, 4, 0, 0, 0), (1593, 1044, 1593, 1, 0, 0, 0), (1628, 1044, 1628, 1, 1, 1769, 0),
(1629, 1044, 1629, 1, 0, 0, 0), (1630, 1044, 1630, 2, 0, 0, 0), (1631, 1044, 1631, 1, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 23000 WHERE id = 1044;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10440, 1044, 2, 1207000, NULL, 'FT26318-0044', '2026-11-14 21:32:18', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 21:32:18', phan_ca_id = 12 WHERE id = 1044;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 21;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1058, 'OD-20261114-058', '2026-11-14', 14, 5, '2026-11-14 21:33:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1058 AND 1058;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1681, 1052, 11, 1, '2026-11-14 21:33:00', '2026-11-14 21:35:34'), (1682, 1053, 10, 1, '2026-11-14 21:35:00', '2026-11-14 21:37:42'),
(1683, 1053, 11, 1, '2026-11-14 21:35:00', '2026-11-14 21:36:01');
INSERT INTO gui_mon VALUES (1681, 1683);
-- 21:36 S01: HD-20261114-0045, 841.000 đồng
INSERT INTO de_nghi_giam_gia (id, don_goi_mon_id, loai_giam, muc_giam, so_tien_giam, ty_le_tren_tam_tinh, nhom_ly_do, ly_do_chi_tiet, nguoi_de_nghi_id, thoi_diem_de_nghi, cap_duyet) VALUES
(3, 1046, 'Số tiền', 120000, 120000, 12.49, 'Phục vụ chậm', 'Khách khiếu nại món ra chậm', 6, '2026-11-14 21:28:14', 'Quản lý ca');
UPDATE de_nghi_giam_gia SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-14 21:30:14' WHERE id = 3;
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1045, 'HD-20261114-0045', 1046, '2026-11-14', 3, 10, 6, '2026-11-14 21:32:14');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1497, 1045, 1497, 3, 0, 0, 0), (1498, 1045, 1498, 1, 0, 0, 0), (1501, 1045, 1501, 3, 0, 0, 0), (1502, 1045, 1502, 1, 1, 19882, 0),
(1503, 1045, 1503, 1, 1, 18461, 0), (1504, 1045, 1504, 1, 1, 17751, 0), (1505, 1045, 1505, 1, 1, 45444, 0), (1562, 1045, 1562, 1, 1, 9231, 0),
(1563, 1045, 1563, 1, 0, 0, 0), (1618, 1045, 1618, 1, 1, 9231, 0), (1619, 1045, 1619, 2, 0, 0, 0), (1620, 1045, 1620, 1, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, tien_giam_ngoai_ct = 120000 WHERE id = 1045;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10450, 1045, 2, 841000, NULL, 'FT26318-0045', '2026-11-14 21:36:09', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 21:36:09', phan_ca_id = 12 WHERE id = 1045;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 17;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1684, 1051, 11, 1, '2026-11-14 21:37:00', '2026-11-14 21:37:49'), (1685, 1051, 20, 1, '2026-11-14 21:37:00', '2026-11-14 21:55:48'),
(1686, 1051, 46, 1, '2026-11-14 21:37:00', '2026-11-14 21:38:11'), (1687, 1058, 8, 1, '2026-11-14 21:37:00', '2026-11-14 21:37:41'),
(1688, 1058, 9, 1, '2026-11-14 21:37:00', '2026-11-14 21:38:58'), (1689, 1058, 11, 2, '2026-11-14 21:37:00', '2026-11-14 21:38:44'),
(1690, 1058, 12, 5, '2026-11-14 21:37:00', '2026-11-14 21:38:53');
INSERT INTO gui_mon VALUES (1684, 1690);
INSERT INTO nhat_ky_goi_bi_chan (id, ngay_kd, thoi_diem, don_goi_mon_id, mon_id, so_luong_goi, so_phan_con_lai, nguon, nhan_vien_id) VALUES
(1006, '2026-11-14', '2026-11-14 21:38:00', 1056, 5, 1, 0, 'Phục vụ', 10);   -- S03 gọi mực nướng
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1059, 'OD-20261114-059', '2026-11-14', 21, 2, '2026-11-14 21:41:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1059 AND 1059;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1691, 1058, 6, 1, '2026-11-14 21:40:00', '2026-11-14 21:54:55'), (1692, 1058, 8, 3, '2026-11-14 21:40:00', '2026-11-14 21:42:55'),
(1693, 1058, 11, 1, '2026-11-14 21:40:00', '2026-11-14 21:42:55'), (1694, 1058, 30, 1, '2026-11-14 21:40:00', '2026-11-14 21:54:55');
INSERT INTO gui_mon VALUES (1691, 1694);
-- 21:42 B06: HD-20261114-0046, 1.336.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1046, 'HD-20261114-0046', 1047, '2026-11-14', 5, 7, 6, '2026-11-14 21:38:54');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1516, 1046, 1516, 2, 0, 0, 0), (1517, 1046, 1517, 1, 0, 0, 0), (1518, 1046, 1518, 2, 0, 0, 0), (1519, 1046, 1519, 5, 0, 0, 0),
(1520, 1046, 1520, 1, 0, 0, 0), (1523, 1046, 1523, 1, 1, 3250, 0), (1524, 1046, 1524, 1, 1, 14000, 0), (1525, 1046, 1525, 1, 0, 0, 0),
(1526, 1046, 1526, 1, 0, 0, 0), (1527, 1046, 1527, 1, 0, 0, 0), (1528, 1046, 1528, 1, 0, 0, 0), (1584, 1046, 1584, 1, 1, 9000, 0),
(1585, 1046, 1585, 1, 0, 0, 0), (1586, 1046, 1586, 1, 1, 8000, 0), (1587, 1046, 1587, 1, 1, 3750, 0), (1588, 1046, 1588, 1, 0, 0, 0),
(1589, 1046, 1589, 2, 0, 0, 0), (1640, 1046, 1640, 3, 0, 0, 0), (1641, 1046, 1641, 1, 0, 0, 0), (1642, 1046, 1642, 1, 1, 5000, 0),
(1643, 1046, 1643, 3, 0, 0, 0), (1644, 1046, 1644, 1, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 43000 WHERE id = 1046;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10460, 1046, 2, 1336000, NULL, 'FT26318-0046', '2026-11-14 21:42:47', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 21:42:47', phan_ca_id = 12 WHERE id = 1046;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 6;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1695, 1059, 9, 2, '2026-11-14 21:44:00', '2026-11-14 21:44:42'), (1696, 1059, 12, 2, '2026-11-14 21:44:00', '2026-11-14 21:46:53');
INSERT INTO gui_mon VALUES (1695, 1696);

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

-- ===== Các bàn khác, 21:46–21:50 =====
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1697, 1053, 9, 2, '2026-11-14 21:47:00', '2026-11-14 21:49:55'), (1698, 1053, 11, 2, '2026-11-14 21:47:00', '2026-11-14 21:48:49'),
(1699, 1056, 3, 1, '2026-11-14 21:47:00', '2026-11-14 21:53:59'), (1700, 1059, 3, 1, '2026-11-14 21:47:00', '2026-11-14 21:54:55'),
(1701, 1059, 11, 2, '2026-11-14 21:47:00', '2026-11-14 21:49:55'), (1702, 1059, 31, 1, '2026-11-14 21:47:00', '2026-11-14 21:59:25'),
(1703, 1059, 32, 1, '2026-11-14 21:47:00', '2026-11-14 21:57:36'), (1704, 1059, 41, 1, '2026-11-14 21:47:00', '2026-11-14 21:58:55'),
(1705, 1050, 4, 1, '2026-11-14 21:48:00', '2026-11-14 22:03:12'), (1706, 1050, 11, 2, '2026-11-14 21:48:00', '2026-11-14 21:50:37'),
(1707, 1052, 11, 1, '2026-11-14 21:48:00', '2026-11-14 21:50:55'), (1708, 1052, 35, 1, '2026-11-14 21:48:00', '2026-11-14 22:02:18'),
(1709, 1054, 10, 1, '2026-11-14 21:48:00', '2026-11-14 21:50:55');
INSERT INTO gui_mon VALUES (1697, 1709);

-- 21:50 Thanh toán (giao dịch 7.7): ghi các khoản trước, rồi mới chuyển Đã thanh toán
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(1, 1, 1, 500000, 500000, NULL,           '2026-11-14 21:50:00', 6),
(2, 1, 2, 518000, NULL,   'FT26318-0047', '2026-11-14 21:50:00', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 21:50:00', phan_ca_id = 12
 WHERE id = 1 AND trang_thai = 'Tạm';
-- Trigger trg_hoa_don_sau_thanh_toan làm tiếp trong cùng câu lệnh (KT-40): xuất bán theo định mức, lô
-- hết hạn trước xuất trước (bia 21 chai lô BHN-260926, tôm 0,1 kg lô TOM-261114 vì lô TOM-261110 đã
-- hết, ngô 0,1 kg lô NGO-261030; QT-KH-03, 08), đóng order vì mọi dòng đã tính tiền, bàn B05 → Chờ dọn.
-- 21:56 phục vụ báo dọn xong
UPDATE ban SET trang_thai = 'Trống'   WHERE id = 5;

-- ===== Các bàn khác, 21:50–00:40 =====
-- Hóa đơn HD-20261114-0052 gắn khách mẫu TV-000001 theo số điện thoại: tích 63 điểm (QT-KQ-03)
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1060, 'OD-20261114-060', '2026-11-14', 18, 4, '2026-11-14 21:50:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1060 AND 1060;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1710, 1055, 24, 1, '2026-11-14 21:51:00', '2026-11-14 22:00:11'), (1711, 1057, 9, 1, '2026-11-14 21:53:00', '2026-11-14 21:54:59'),
(1712, 1060, 9, 1, '2026-11-14 21:54:00', '2026-11-14 21:55:46'), (1713, 1060, 11, 1, '2026-11-14 21:54:00', '2026-11-14 21:54:54'),
(1714, 1060, 12, 4, '2026-11-14 21:54:00', '2026-11-14 21:56:55'), (1715, 1060, 3, 1, '2026-11-14 21:55:00', '2026-11-14 22:02:54'),
(1716, 1060, 6, 1, '2026-11-14 21:55:00', '2026-11-14 22:09:55'), (1717, 1060, 9, 1, '2026-11-14 21:55:00', '2026-11-14 21:57:10'),
(1718, 1060, 11, 1, '2026-11-14 21:55:00', '2026-11-14 21:57:49'), (1719, 1060, 36, 1, '2026-11-14 21:55:00', '2026-11-14 22:08:35');
UPDATE nhap_goi SET phuc_vu = 0 WHERE id IN (1710);   -- làm xong nhưng không bưng ra, hủy ở dưới
INSERT INTO gui_mon VALUES (1710, 1719);
-- 21:55 B13: HD-20261114-0048, 865.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1048, 'HD-20261114-0048', 1048, '2026-11-14', 4, 7, 6, '2026-11-14 21:51:43');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1048, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1048 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1048;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10480, 1048, 2, 865000, NULL, 'FT26318-0048', '2026-11-14 21:55:52', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 21:55:52', phan_ca_id = 12 WHERE id = 1048;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 13;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1720, 1051, 6, 1, '2026-11-14 21:57:00', '2026-11-14 22:10:40'), (1721, 1051, 20, 1, '2026-11-14 21:57:00', '2026-11-14 22:16:55'),
(1722, 1051, 47, 1, '2026-11-14 21:57:00', '2026-11-14 21:59:12');
INSERT INTO gui_mon VALUES (1720, 1722);
INSERT INTO nhat_ky_goi_bi_chan (id, ngay_kd, thoi_diem, don_goi_mon_id, mon_id, so_luong_goi, so_phan_con_lai, nguon, nhan_vien_id) VALUES
(1007, '2026-11-14', '2026-11-14 21:57:00', 1058, 5, 1, 0, 'Phục vụ', 7);   -- B14 gọi mực nướng
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1061, 'OD-20261114-061', '2026-11-14', 5, 2, '2026-11-14 22:02:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1061 AND 1061;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1723, 1058, 8, 1, '2026-11-14 22:00:00', '2026-11-14 22:02:15'), (1724, 1058, 9, 1, '2026-11-14 22:00:00', '2026-11-14 22:01:51'),
(1725, 1058, 10, 2, '2026-11-14 22:00:00', '2026-11-14 22:00:49'), (1726, 1058, 14, 1, '2026-11-14 22:00:00', '2026-11-14 22:13:07'),
(1727, 1058, 44, 1, '2026-11-14 22:00:00', '2026-11-14 22:01:22');
INSERT INTO gui_mon VALUES (1723, 1727);
-- Hủy sau chế biến, quản lý ca duyệt: S06, 45.000 đồng theo giá bán
INSERT INTO huy_mon (id, dong_order_id, so_luong, giai_doan, ly_do, nguoi_de_nghi_id, thoi_diem_de_nghi, trang_thai) VALUES
(1004, 1710, 1, 'Sau chế biến', 'Khách về sớm, món chưa kịp bưng', 10, '2026-11-14 22:01:11', 'Chờ duyệt');
UPDATE huy_mon SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-14 22:02:11', gia_tri_hao_hut = 0 WHERE id = 1004;
UPDATE dong_order SET trang_thai = 'Hủy sau chế biến' WHERE id = 1710;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1728, 1054, 10, 1, '2026-11-14 22:05:00', '2026-11-14 22:06:24'), (1729, 1054, 43, 1, '2026-11-14 22:05:00', '2026-11-14 22:06:46'),
(1730, 1054, 44, 1, '2026-11-14 22:05:00', '2026-11-14 22:07:01'), (1731, 1056, 11, 2, '2026-11-14 22:05:00', '2026-11-14 22:06:58'),
(1732, 1061, 10, 1, '2026-11-14 22:05:00', '2026-11-14 22:06:16'), (1733, 1061, 12, 2, '2026-11-14 22:05:00', '2026-11-14 22:07:05'),
(1734, 1053, 9, 1, '2026-11-14 22:06:00', '2026-11-14 22:08:55'), (1735, 1061, 2, 1, '2026-11-14 22:06:00', '2026-11-14 22:15:55'),
(1736, 1061, 9, 2, '2026-11-14 22:06:00', '2026-11-14 22:08:55'), (1737, 1061, 11, 1, '2026-11-14 22:06:00', '2026-11-14 22:08:55'),
(1738, 1061, 19, 1, '2026-11-14 22:06:00', '2026-11-14 22:17:33'), (1739, 1061, 42, 2, '2026-11-14 22:06:00', '2026-11-14 22:17:55');
INSERT INTO gui_mon VALUES (1728, 1739);
-- 22:06 S04: HD-20261114-0049, 476.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1049, 'HD-20261114-0049', 1049, '2026-11-14', 2, 10, 6, '2026-11-14 22:03:19');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1049, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1049 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1049;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10490, 1049, 2, 476000, NULL, 'FT26318-0049', '2026-11-14 22:06:14', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 22:06:14', phan_ca_id = 12 WHERE id = 1049;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 20;
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(1062, 'OD-20261114-062', '2026-11-14', 1, 4, '2026-11-14 22:15:00', 5);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id)
SELECT id, id, 'Mở bàn', ban_id, thoi_diem_mo, nguoi_mo_id FROM don_goi_mon WHERE id BETWEEN 1062 AND 1062;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1740, 1055, 11, 1, '2026-11-14 22:08:00', '2026-11-14 22:10:43'), (1741, 1055, 42, 1, '2026-11-14 22:08:00', '2026-11-14 22:19:15'),
(1742, 1052, 14, 1, '2026-11-14 22:12:00', '2026-11-14 22:26:13'), (1743, 1059, 9, 1, '2026-11-14 22:13:00', '2026-11-14 22:15:55'),
(1744, 1060, 9, 6, '2026-11-14 22:14:00', '2026-11-14 22:16:31'), (1745, 1060, 44, 1, '2026-11-14 22:14:00', '2026-11-14 22:14:57'),
(1746, 1062, 8, 2, '2026-11-14 22:18:00', '2026-11-14 22:20:26'), (1747, 1062, 11, 2, '2026-11-14 22:18:00', '2026-11-14 22:20:47'),
(1748, 1062, 12, 4, '2026-11-14 22:18:00', '2026-11-14 22:20:39'), (1749, 1062, 45, 1, '2026-11-14 22:18:00', '2026-11-14 22:20:55');
INSERT INTO gui_mon VALUES (1740, 1749);
-- 22:18 P01: HD-20261114-0050, 1.969.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1050, 'HD-20261114-0050', 1050, '2026-11-14', 7, 8, 6, '2026-11-14 22:14:58');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1564, 1050, 1564, 2, 0, 0, 3000), (1565, 1050, 1565, 1, 0, 0, 2000), (1566, 1050, 1566, 7, 0, 0, 2100), (1567, 1050, 1567, 1, 1, 6000, 11400),
(1568, 1050, 1568, 1, 0, 0, 1800), (1569, 1050, 1569, 5, 0, 0, 7500), (1570, 1050, 1570, 1, 1, 5500, 10450), (1571, 1050, 1571, 1, 1, 6000, 11400),
(1572, 1050, 1572, 1, 1, 6250, 11875), (1573, 1050, 1573, 1, 1, 16000, 30400), (1621, 1050, 1621, 1, 1, 3250, 6175), (1622, 1050, 1622, 1, 0, 0, 1800),
(1623, 1050, 1623, 3, 0, 0, 4500), (1624, 1050, 1624, 1, 0, 0, 1000), (1625, 1050, 1625, 1, 0, 0, 8000), (1626, 1050, 1626, 1, 0, 0, 10000),
(1654, 1050, 1654, 1, 1, 6000, 11400), (1655, 1050, 1655, 1, 0, 0, 1800), (1656, 1050, 1656, 2, 0, 0, 3000), (1657, 1050, 1657, 1, 1, 4500, 8550),
(1658, 1050, 1658, 1, 0, 0, 1200), (1679, 1050, 1679, 1, 1, 4500, 8550), (1680, 1050, 1680, 1, 0, 0, 2000), (1705, 1050, 1705, 1, 1, 9000, 17100),
(1706, 1050, 1706, 2, 0, 0, 2000);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 67000, phu_thu_phong_rieng = 179000 WHERE id = 1050;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10500, 1050, 1, 1969000, 2000000, NULL, '2026-11-14 22:18:03', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 22:18:03', phan_ca_id = 12 WHERE id = 1050;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 27;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1750, 1058, 8, 2, '2026-11-14 22:20:00', '2026-11-14 22:21:36'), (1751, 1058, 9, 3, '2026-11-14 22:20:00', '2026-11-14 22:22:55'),
(1752, 1058, 11, 1, '2026-11-14 22:20:00', '2026-11-14 22:22:30'), (1753, 1062, 10, 1, '2026-11-14 22:20:00', '2026-11-14 22:22:55'),
(1754, 1062, 32, 1, '2026-11-14 22:20:00', '2026-11-14 22:34:55');
INSERT INTO gui_mon VALUES (1750, 1754);
INSERT INTO nhat_ky_goi_bi_chan (id, ngay_kd, thoi_diem, don_goi_mon_id, mon_id, so_luong_goi, so_phan_con_lai, nguon, nhan_vien_id) VALUES
(1008, '2026-11-14', '2026-11-14 22:21:00', 1053, 5, 1, 0, 'Phục vụ', 7);   -- B07 gọi mực nướng
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1755, 1054, 2, 1, '2026-11-14 22:26:00', '2026-11-14 22:33:29'), (1756, 1054, 44, 1, '2026-11-14 22:26:00', '2026-11-14 22:27:46'),
(1757, 1056, 32, 1, '2026-11-14 22:28:00', '2026-11-14 22:39:00');
UPDATE nhap_goi SET phuc_vu = 0 WHERE id IN (1755);   -- làm xong nhưng không bưng ra, hủy ở dưới
INSERT INTO gui_mon VALUES (1755, 1757);
-- 22:29 P02: HD-20261114-0051, 1.681.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1051, 'HD-20261114-0051', 1051, '2026-11-14', 8, 8, 6, '2026-11-14 22:25:56');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1582, 1051, 1582, 2, 0, 0, 2003), (1583, 1051, 1583, 8, 0, 0, 2403), (1594, 1051, 1594, 1, 1, 6000, 11415), (1595, 1051, 1595, 1, 1, 14000, 26635),
(1596, 1051, 1596, 3, 0, 0, 4506), (1597, 1051, 1597, 1, 1, 5500, 10464), (1598, 1051, 1598, 1, 1, 5000, 9512), (1599, 1051, 1599, 1, 1, 3500, 6659),
(1600, 1051, 1600, 1, 0, 0, 2002), (1645, 1051, 1645, 6, 0, 0, 9012), (1665, 1051, 1665, 1, 0, 0, 1802), (1684, 1051, 1684, 1, 0, 0, 1001),
(1685, 1051, 1685, 1, 1, 9500, 18074), (1686, 1051, 1686, 1, 0, 0, 8010), (1720, 1051, 1720, 1, 1, 6000, 11415), (1721, 1051, 1721, 1, 1, 9500, 18074),
(1722, 1051, 1722, 1, 0, 0, 10013);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 59000, phu_thu_phong_rieng = 153000 WHERE id = 1051;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10510, 1051, 2, 1681000, NULL, 'FT26318-0051', '2026-11-14 22:29:27', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 22:29:27', phan_ca_id = 12 WHERE id = 1051;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 28;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1758, 1059, 9, 1, '2026-11-14 22:30:00', '2026-11-14 22:30:59'), (1759, 1055, 8, 1, '2026-11-14 22:31:00', '2026-11-14 22:32:32'),
(1760, 1060, 1, 1, '2026-11-14 22:34:00', '2026-11-14 22:38:55'), (1761, 1060, 7, 1, '2026-11-14 22:34:00', '2026-11-14 22:43:42'),
(1762, 1060, 36, 1, '2026-11-14 22:34:00', '2026-11-14 22:46:37');
INSERT INTO gui_mon VALUES (1758, 1762);
-- Hủy sau chế biến, quản lý ca duyệt: B04, 65.000 đồng theo giá bán
INSERT INTO huy_mon (id, dong_order_id, so_luong, giai_doan, ly_do, nguoi_de_nghi_id, thoi_diem_de_nghi, trang_thai) VALUES
(1005, 1755, 1, 'Sau chế biến', 'Phục vụ nhập trùng dòng, món đã xong', 7, '2026-11-14 22:34:29', 'Chờ duyệt');
UPDATE huy_mon SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 2, thoi_diem_duyet = '2026-11-14 22:35:29', gia_tri_hao_hut = 0 WHERE id = 1005;
UPDATE dong_order SET trang_thai = 'Hủy sau chế biến' WHERE id = 1755;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1763, 1062, 8, 1, '2026-11-14 22:38:00', '2026-11-14 22:40:04'), (1764, 1062, 9, 2, '2026-11-14 22:38:00', '2026-11-14 22:40:30');
INSERT INTO gui_mon VALUES (1763, 1764);
-- 22:41 B10: HD-20261114-0052, 632.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1052, 'HD-20261114-0052', 1052, '2026-11-14', 3, 7, 6, '2026-11-14 22:38:06');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1052, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1052 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1, tai_khoan_khach_id = 1, cach_gan_tai_khoan = 'SĐT', diem_cong = 63 WHERE id = 1052;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10520, 1052, 1, 632000, 700000, NULL, '2026-11-14 22:41:32', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 22:41:32', phan_ca_id = 12 WHERE id = 1052;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 10;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1765, 1056, 25, 1, '2026-11-14 22:43:00', '2026-11-14 22:51:08'), (1766, 1058, 8, 1, '2026-11-14 22:43:00', '2026-11-14 22:45:22'),
(1767, 1058, 17, 1, '2026-11-14 22:43:00', '2026-11-14 22:54:02'), (1768, 1057, 11, 1, '2026-11-14 22:50:00', '2026-11-14 22:52:03'),
(1769, 1057, 20, 1, '2026-11-14 22:50:00', '2026-11-14 23:09:55'), (1770, 1062, 8, 1, '2026-11-14 22:51:00', '2026-11-14 22:53:55'),
(1771, 1062, 9, 2, '2026-11-14 22:51:00', '2026-11-14 22:53:16'), (1772, 1062, 44, 1, '2026-11-14 22:51:00', '2026-11-14 22:52:34'),
(1773, 1061, 10, 1, '2026-11-14 22:52:00', '2026-11-14 22:54:55');
INSERT INTO gui_mon VALUES (1765, 1773);
-- 22:52 B07: HD-20261114-0053, 677.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1053, 'HD-20261114-0053', 1053, '2026-11-14', 3, 7, 6, '2026-11-14 22:48:28');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1053, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1053 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1053;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10530, 1053, 2, 677000, NULL, 'FT26318-0053', '2026-11-14 22:52:22', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 22:52:22', phan_ca_id = 12 WHERE id = 1053;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 7;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1774, 1058, 8, 1, '2026-11-14 22:55:00', '2026-11-14 22:57:55'), (1775, 1058, 9, 2, '2026-11-14 22:55:00', '2026-11-14 22:57:16'),
(1776, 1058, 10, 1, '2026-11-14 22:55:00', '2026-11-14 22:56:59'), (1777, 1058, 13, 1, '2026-11-14 22:55:00', '2026-11-14 23:04:31'),
(1778, 1058, 43, 1, '2026-11-14 22:55:00', '2026-11-14 22:56:24'), (1779, 1060, 8, 1, '2026-11-14 22:55:00', '2026-11-14 22:57:46'),
(1780, 1060, 20, 1, '2026-11-14 22:55:00', '2026-11-14 23:07:15'), (1781, 1060, 45, 2, '2026-11-14 22:55:00', '2026-11-14 22:55:50'),
(1782, 1060, 46, 1, '2026-11-14 22:55:00', '2026-11-14 22:57:22');
INSERT INTO gui_mon VALUES (1774, 1782);
-- 23:03 B04: HD-20261114-0054, 525.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1054, 'HD-20261114-0054', 1054, '2026-11-14', 2, 7, 6, '2026-11-14 22:59:22');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1054, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1054 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1054;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10540, 1054, 1, 525000, 600000, NULL, '2026-11-14 23:03:38', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 23:03:38', phan_ca_id = 12 WHERE id = 1054;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 4;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1783, 1057, 9, 1, '2026-11-14 23:04:00', '2026-11-14 23:06:51'), (1784, 1062, 2, 1, '2026-11-14 23:05:00', '2026-11-14 23:13:42'),
(1785, 1062, 7, 1, '2026-11-14 23:05:00', '2026-11-14 23:14:45'), (1786, 1062, 9, 4, '2026-11-14 23:05:00', '2026-11-14 23:07:34'),
(1787, 1062, 10, 1, '2026-11-14 23:05:00', '2026-11-14 23:06:52'), (1788, 1062, 11, 2, '2026-11-14 23:05:00', '2026-11-14 23:07:55'),
(1789, 1062, 22, 1, '2026-11-14 23:05:00', '2026-11-14 23:14:44'), (1790, 1062, 28, 1, '2026-11-14 23:05:00', '2026-11-14 23:12:34');
INSERT INTO gui_mon VALUES (1783, 1790);
-- 23:13 S06: HD-20261114-0055, 515.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1055, 'HD-20261114-0055', 1055, '2026-11-14', 2, 10, 6, '2026-11-14 23:10:18');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1055, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1055 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1055;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10550, 1055, 2, 515000, NULL, 'FT26318-0055', '2026-11-14 23:13:21', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 23:13:21', phan_ca_id = 12 WHERE id = 1055;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 22;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1791, 1058, 46, 1, '2026-11-14 23:14:00', '2026-11-14 23:16:40'), (1792, 1058, 47, 1, '2026-11-14 23:14:00', '2026-11-14 23:16:55'),
(1793, 1060, 9, 2, '2026-11-14 23:19:00', '2026-11-14 23:20:48'), (1794, 1060, 10, 1, '2026-11-14 23:19:00', '2026-11-14 23:21:55'),
(1795, 1062, 8, 1, '2026-11-14 23:23:00', '2026-11-14 23:25:55'), (1796, 1062, 9, 2, '2026-11-14 23:23:00', '2026-11-14 23:25:55'),
(1797, 1062, 43, 1, '2026-11-14 23:23:00', '2026-11-14 23:24:14'), (1798, 1061, 9, 2, '2026-11-14 23:24:00', '2026-11-14 23:26:48');
INSERT INTO gui_mon VALUES (1791, 1798);
-- 23:26 S03: HD-20261114-0056, 474.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1056, 'HD-20261114-0056', 1056, '2026-11-14', 2, 10, 6, '2026-11-14 23:22:49');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1056, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1056 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1056;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10560, 1056, 2, 474000, NULL, 'FT26318-0056', '2026-11-14 23:26:38', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 23:26:38', phan_ca_id = 12 WHERE id = 1056;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 19;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1799, 1060, 8, 1, '2026-11-14 23:35:00', '2026-11-14 23:37:08'), (1800, 1060, 9, 1, '2026-11-14 23:35:00', '2026-11-14 23:36:28'),
(1801, 1060, 43, 1, '2026-11-14 23:35:00', '2026-11-14 23:37:32');
INSERT INTO gui_mon VALUES (1799, 1801);
-- 23:37 B15: HD-20261114-0057, 634.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1057, 'HD-20261114-0057', 1057, '2026-11-14', 3, 7, 6, '2026-11-14 23:34:22');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1057, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1057 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1057;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10570, 1057, 2, 634000, NULL, 'FT26318-0057', '2026-11-14 23:37:50', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 23:37:50', phan_ca_id = 12 WHERE id = 1057;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 15;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1802, 1061, 8, 1, '2026-11-14 23:39:00', '2026-11-14 23:40:31'), (1803, 1061, 10, 1, '2026-11-14 23:39:00', '2026-11-14 23:40:25');
INSERT INTO gui_mon VALUES (1802, 1803);
-- 23:49 B14: HD-20261114-0058, 1.112.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1058, 'HD-20261114-0058', 1058, '2026-11-14', 5, 7, 6, '2026-11-14 23:46:38');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1687, 1058, 1687, 1, 0, 0, 0), (1688, 1058, 1688, 1, 0, 0, 0), (1689, 1058, 1689, 2, 0, 0, 0), (1690, 1058, 1690, 5, 0, 0, 0),
(1691, 1058, 1691, 1, 1, 6000, 0), (1692, 1058, 1692, 3, 0, 0, 0), (1693, 1058, 1693, 1, 0, 0, 0), (1694, 1058, 1694, 1, 1, 3500, 0),
(1723, 1058, 1723, 1, 0, 0, 0), (1724, 1058, 1724, 1, 0, 0, 0), (1725, 1058, 1725, 2, 0, 0, 0), (1726, 1058, 1726, 1, 1, 7500, 0),
(1727, 1058, 1727, 1, 0, 0, 0), (1750, 1058, 1750, 2, 0, 0, 0), (1751, 1058, 1751, 3, 0, 0, 0), (1752, 1058, 1752, 1, 0, 0, 0),
(1766, 1058, 1766, 1, 0, 0, 0), (1767, 1058, 1767, 1, 1, 5500, 0), (1774, 1058, 1774, 1, 0, 0, 0), (1775, 1058, 1775, 2, 0, 0, 0),
(1776, 1058, 1776, 1, 0, 0, 0), (1777, 1058, 1777, 1, 1, 4500, 0), (1778, 1058, 1778, 1, 0, 0, 0), (1791, 1058, 1791, 1, 0, 0, 0),
(1792, 1058, 1792, 1, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 27000 WHERE id = 1058;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10580, 1058, 2, 1112000, NULL, 'FT26318-0058', '2026-11-14 23:49:13', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-14 23:49:13', phan_ca_id = 12 WHERE id = 1058;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 14;
INSERT INTO nhap_goi (id, don_goi_mon_id, mon_id, so_luong, goi, xong) VALUES
(1804, 1062, 9, 2, '2026-11-14 23:54:00', '2026-11-14 23:55:20');
INSERT INTO gui_mon VALUES (1804, 1804);
-- 00:00 S05: HD-20261114-0059, 506.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1059, 'HD-20261114-0059', 1059, '2026-11-14', 2, 10, 6, '2026-11-14 23:58:00');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1059, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1059 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1059;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10590, 1059, 3, 506000, NULL, 'POS26318-0059', '2026-11-15 00:00:31', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-15 00:00:31', phan_ca_id = 12 WHERE id = 1059;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 21;
-- 00:10 S02: HD-20261114-0060, 1.289.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1060, 'HD-20261114-0060', 1060, '2026-11-14', 4, 10, 6, '2026-11-15 00:07:35');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1712, 1060, 1712, 1, 0, 0, 0), (1713, 1060, 1713, 1, 0, 0, 0), (1714, 1060, 1714, 4, 0, 0, 0), (1715, 1060, 1715, 1, 1, 2486, 0),
(1716, 1060, 1716, 1, 1, 5968, 0), (1717, 1060, 1717, 1, 0, 0, 0), (1718, 1060, 1718, 1, 0, 0, 0), (1719, 1060, 1719, 1, 1, 6216, 0),
(1744, 1060, 1744, 6, 0, 0, 0), (1745, 1060, 1745, 1, 0, 0, 0), (1760, 1060, 1760, 1, 1, 1741, 0), (1761, 1060, 1761, 1, 1, 13924, 0),
(1762, 1060, 1762, 1, 1, 6216, 0), (1779, 1060, 1779, 1, 0, 0, 0), (1780, 1060, 1780, 1, 1, 9449, 0), (1781, 1060, 1781, 2, 0, 0, 0),
(1782, 1060, 1782, 1, 0, 0, 0), (1793, 1060, 1793, 2, 0, 0, 0), (1794, 1060, 1794, 1, 0, 0, 0), (1799, 1060, 1799, 1, 0, 0, 0),
(1800, 1060, 1800, 1, 0, 0, 0), (1801, 1060, 1801, 1, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 46000 WHERE id = 1060;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10600, 1060, 1, 1289000, 1300000, NULL, '2026-11-15 00:10:20', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-15 00:10:20', phan_ca_id = 12 WHERE id = 1060;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 18;
-- 00:22 B05: HD-20261114-0061, 499.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1061, 'HD-20261114-0061', 1061, '2026-11-14', 2, 7, 6, '2026-11-15 00:20:13');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong)
SELECT id, 1061, id, so_luong_goi FROM dong_order WHERE don_goi_mon_id = 1061 AND so_luong_huy = 0;
UPDATE hoa_don SET so_lan_in = 1 WHERE id = 1061;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10610, 1061, 2, 499000, NULL, 'FT26318-0061', '2026-11-15 00:22:51', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-15 00:22:51', phan_ca_id = 12 WHERE id = 1061;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 5;
-- 00:32 B01: HD-20261114-0062, 1.046.000 đồng
INSERT INTO hoa_don (id, so_hoa_don, don_goi_mon_id, ngay_kd, so_khach, phuc_vu_id, nguoi_lap_id, thoi_diem_lap) VALUES
(1062, 'HD-20261114-0062', 1062, '2026-11-14', 4, 7, 6, '2026-11-15 00:28:50');
INSERT INTO dong_hoa_don (id, hoa_don_id, dong_order_id, so_luong, thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo) VALUES
(1746, 1062, 1746, 2, 0, 0, 0), (1747, 1062, 1747, 2, 0, 0, 0), (1748, 1062, 1748, 4, 0, 0, 0), (1749, 1062, 1749, 1, 0, 0, 0),
(1753, 1062, 1753, 1, 0, 0, 0), (1754, 1062, 1754, 1, 1, 8000, 0), (1763, 1062, 1763, 1, 0, 0, 0), (1764, 1062, 1764, 2, 0, 0, 0),
(1770, 1062, 1770, 1, 0, 0, 0), (1771, 1062, 1771, 2, 0, 0, 0), (1772, 1062, 1772, 1, 0, 0, 0), (1784, 1062, 1784, 1, 1, 3250, 0),
(1785, 1062, 1785, 1, 1, 14000, 0), (1786, 1062, 1786, 4, 0, 0, 0), (1787, 1062, 1787, 1, 0, 0, 0), (1788, 1062, 1788, 2, 0, 0, 0),
(1789, 1062, 1789, 1, 1, 2250, 0), (1790, 1062, 1790, 1, 1, 5500, 0), (1795, 1062, 1795, 1, 0, 0, 0), (1796, 1062, 1796, 2, 0, 0, 0),
(1797, 1062, 1797, 1, 0, 0, 0), (1804, 1062, 1804, 2, 0, 0, 0);
UPDATE hoa_don SET so_lan_in = 1, chuong_trinh_giam_gia_id = 1, tien_giam_uu_dai = 33000 WHERE id = 1062;
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, tien_khach_dua, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(10620, 1062, 2, 1046000, NULL, 'FT26318-0062', '2026-11-15 00:32:51', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-15 00:32:51', phan_ca_id = 12 WHERE id = 1062;
UPDATE ban SET trang_thai = 'Trống' WHERE id = 1;

DROP TRIGGER trg_gui_mon;
DROP TABLE gui_mon;
DROP TABLE nhap_goi;

-- Nhật ký thao tác nhạy cảm (NFR-03), trích của bàn B05
INSERT INTO nhat_ky_thao_tac (id, thoi_diem, nhan_vien_id, tai_khoan_id, bang, ban_ghi_id, hanh_dong, du_lieu_cu, du_lieu_moi, ly_do) VALUES
(1, '2026-11-14 20:22:00', 2, 2,   'huy_mon', 1, 'Đổi trạng thái', '{"trang_thai":"Chờ duyệt"}', '{"trang_thai":"Đã duyệt"}', 'Khách gọi trùng'),
(2, '2026-11-14 21:50:00', 6, 101, 'hoa_don', 1, 'Đổi trạng thái', '{"trang_thai":"Tạm"}', '{"trang_thai":"Đã thanh toán"}', NULL);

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

-- Chốt ca thu ngân (QT-HD-07). Số chụp theo mẫu 03, bằng tổng khoan_thanh_toan và phieu_hoan_tien của ca.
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
-- ton_so_sach là số chụp lúc đếm, trigger trg_dong_kiem_ke_anh_chup_* kiểm với sổ cái (KT-39). Hàng có hạn
-- sử dụng đếm gộp cả nguyên liệu như mẫu 02 nên không ghi lô; lô bị trừ ghi ở dòng điều chỉnh (mục 7.10).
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
UPDATE phieu_dieu_chinh SET trang_thai = 'Đã ghi sổ' WHERE id = 1;
INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von, dong_dieu_chinh_id, nhan_vien_id)
SELECT '2026-11-15 00:55:00', '2026-11-14', 1, 'BHN-260926', 'Điều chỉnh', -2, gia_von_binh_quan, 1, 2 FROM nguyen_lieu WHERE id = 1;
-- Dòng tôm sú (−0,6 kg, vượt ngưỡng, quản lý ca tự đếm) để Chờ duyệt: chủ quán xử lý sáng 15/11

-- 00:55 Chốt báo cáo ngày 14/11 (mẫu 05). Số liệu chụp, bằng số tính từ chứng từ ở v_doanh_thu_ngay.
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
-- 07:10 ngày 15/11 thủ kho rà biên bản sau khi báo cáo đã chốt: ghi chú, không sửa số (QT-BC-04, giả định)
INSERT INTO ghi_chu_bao_cao (id, ngay_kd, ngay_kd_phat_sinh, loai_chung_tu, so_chung_tu, noi_dung, thoi_diem, nguoi_ghi_id) VALUES
(1, '2026-11-14', '2026-11-15', 'Biên bản kiểm kê', 'KK-20261114-01', 'Thủ kho đã rà soát; dòng tôm sú -0,6 kg vẫn chờ chủ quán duyệt', '2026-11-15 07:10:00', 13);
-- Đề nghị nhập cho thứ Bảy 21/11 theo ghi chú của quản lý ca ở mẫu 05 (F1.4.3; người lập, giờ lập giả định)
INSERT INTO phieu_de_nghi_nhap (id, so_phieu, nguoi_lap_id, thoi_diem_lap, ngay_can_hang, ghi_chu) VALUES
(1, 'DNN-20261115-01', 11, '2026-11-15 15:00:00', '2026-11-21', 'Điều chỉnh lượng nhập thứ Bảy theo báo cáo ngày 14/11');
INSERT INTO dong_de_nghi_nhap (phieu_de_nghi_nhap_id, nguyen_lieu_id, so_luong, ghi_chu) VALUES
(1, 7, 3.5, '14/11 hết lúc 20:31, 9 lần khách gọi bị chặn'),
(1, 8, 4.7, '14/11 thừa 0,4 kg phải hủy');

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

-- 15/11 07:45 Nhập ngô: cuối ngày 14/11 chỉ còn 0,8 kg, tiệc P02 cần 1,0 kg (giả định, mẫu 06 không ghi)
INSERT INTO phieu_nhap (id, so_phieu, ngay_kd, thoi_diem, nha_cung_cap_id, nguoi_lap_id) VALUES
(4, 'PN-20261115-01', '2026-11-15', '2026-11-15 07:45:00', 3, 13);
INSERT INTO dong_nhap (id, phieu_nhap_id, nguyen_lieu_id, dvt_nhap, so_luong_giao, so_luong_tra_lai, he_so_quy_doi, don_gia) VALUES
(6, 4, 4, 'kg', 4.0, 0, 1, 40000);
UPDATE dong_nhap SET nguoi_nhan_id = 11, thoi_diem_nhan = '2026-11-15 14:05:00' WHERE id = 6;
INSERT INTO lo_hang (nguyen_lieu_id, ma_lo, dong_nhap_id, han_su_dung, so_luong_nhap) VALUES (4, 'NGO-261115', 6, '2026-12-20', 4.0);
UPDATE phieu_nhap SET trang_thai = 'Đã nhập kho' WHERE id = 4;
INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von, dong_nhap_id, nhan_vien_id) VALUES
('2026-11-15 07:45:00', '2026-11-15', 4, 'NGO-261115', 'Nhập', 4.0, 40000, 6, 13);
UPDATE ncc_nguyen_lieu SET gia_gan_nhat = 40000 WHERE nha_cung_cap_id = 3 AND nguyen_lieu_id = 4;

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
UPDATE viec_decor SET thoi_diem_bao_xong = '2026-11-15 18:20:00' WHERE id = 1;   -- giờ báo xong giả định
UPDATE viec_decor SET thoi_diem_hoan_tat = '2026-11-15 18:22:00', nguoi_xac_nhan_id = 2 WHERE id = 1;
UPDATE yeu_cau_decor SET trang_thai = 'Hoàn tất' WHERE id = 1;

-- 19:00 Khách đến, quản lý ca xếp phòng P02 (số order và chi tiết món là giả định;
-- mẫu 06 chỉ cho tổng món ăn 2.600.000 và đồ uống 1.600.000)
INSERT INTO don_goi_mon (id, so_order, ngay_kd, ban_id, dat_ban_id, so_khach, thoi_diem_mo, nguoi_mo_id) VALUES
(2, 'OD-20261115-041', '2026-11-15', 28, 1, 12, '2026-11-15 19:00:00', 2);
INSERT INTO lich_su_ban_order (id, don_goi_mon_id, loai, ban_den_id, thoi_diem, nguoi_thuc_hien_id) VALUES
(2, 2, 'Mở bàn', 28, '2026-11-15 19:00:00', 2);
UPDATE dat_ban SET trang_thai = 'Đã nhận bàn' WHERE id = 1;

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
INSERT INTO khoan_thanh_toan (id, hoa_don_id, phuong_thuc_tt_id, so_tien, ma_giao_dich, thoi_diem, thu_ngan_id) VALUES
(3, 2, 2, 4927000, 'FT26319-0052', '2026-11-15 22:40:00', 6);
UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = '2026-11-15 22:40:00', phan_ca_id = 18
 WHERE id = 2 AND trang_thai = 'Tạm';
-- Trigger trg_hoa_don_sau_thanh_toan (KT-40): cọc TC-20261110-01 → Đã trừ vào hóa đơn; xuất bán tôm 0,4 kg
-- lô TOM-261114; ngô 0,8 kg lô NGO-261030 và 0,2 kg lô NGO-261115; bia 52 chai lô BHN-260926 và 33 chai lô
-- BHN-261114; đóng order; phòng P02 → Chờ dọn.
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

-- ---------------------------------------------------------------------
-- 2.10. Hủy đặt phòng và hoàn cọc, voucher, hạng (toàn bộ là giả định, không có trong biểu mẫu)
-- ---------------------------------------------------------------------
-- 10/11 đặt phòng P03 cho tối 20/11 kèm gói Cơ bản, cọc 150.000; 12/11 khách hủy trước hơn 24 giờ: hoàn đủ (QT-BG-11, QT-HD-11)
INSERT INTO dat_ban (id, so_phieu, loai, kenh, ten_khach, sdt_khach, so_khach, khu_vuc_mong_muon_id, gio_hen,
                     ban_id, chan_tu, chan_den, trang_thai, thoi_diem_gui, nguoi_tiep_nhan_id, nguoi_xac_nhan_id, thoi_diem_xac_nhan) VALUES
(4, 'DP-20261110-08', 'Đặt trước', 'Điện thoại', 'Anh Khải (giả định)', '0955000033', 8, 3, '2026-11-20 19:00:00',
    29, '2026-11-20 18:00:00', '2026-11-20 21:00:00', 'Chờ đến', '2026-11-10 11:00:00', 4, 3, '2026-11-10 11:05:00');
INSERT INTO yeu_cau_decor (id, so_phieu, dat_ban_id, goi_decor_id, dip, mau_chu_dao, gio_phai_xong, gio_bat_dau_chuan_bi,
                           phi_decor, tien_coc, han_coc, nguoi_tao_id, thoi_diem_tao) VALUES
(2, 'YCD-20261110-08', 4, 1, 'Liên hoan', 'Trắng', '2026-11-20 18:30:00', '2026-11-20 17:30:00',
    300000, 150000, '2026-11-11 11:05:00', 3, '2026-11-10 11:05:00');
INSERT INTO phieu_thu_coc (id, so_phieu, yeu_cau_decor_id, so_tien, phuong_thuc_tt_id, ma_giao_dich, thoi_diem, ngay_kd, thu_ngan_id, phan_ca_id) VALUES
(2, 'TC-20261110-02', 2, 150000, 2, 'DP20261110-08', '2026-11-10 11:20:00', '2026-11-10', 4, 1);
UPDATE yeu_cau_decor SET trang_thai = 'Đã xác nhận' WHERE id = 2;
UPDATE dat_ban SET trang_thai = 'Đã hủy', ly_do_huy = 'Khách dời lịch liên hoan', thoi_diem_huy = '2026-11-12 10:30:00', ben_huy = 'Khách' WHERE id = 4;
UPDATE yeu_cau_decor SET trang_thai = 'Đã hủy' WHERE id = 2;
INSERT INTO phieu_hoan_coc (id, so_phieu, phieu_thu_coc_id, thoi_diem_khach_huy, so_tien, phuong_thuc_tt_id, han_hoan, nguoi_lap_id) VALUES
(1, 'HCO-20261112-01', 2, '2026-11-12 10:30:00', 150000, 2, '2026-11-13', 4);
UPDATE phieu_hoan_coc SET trang_thai = 'Đã duyệt', nguoi_duyet_id = 3, thoi_diem_duyet = '2026-11-12 10:40:00' WHERE id = 1;
UPDATE phieu_hoan_coc SET trang_thai = 'Đã chi', thoi_diem_chi = '2026-11-12 11:00:00', phan_ca_id = 101, ma_giao_dich = 'FT26316-HCO1' WHERE id = 1;
UPDATE phieu_thu_coc SET trang_thai = 'Đã hoàn' WHERE id = 2;

-- Mã SMS: khách mẫu đăng ký tài khoản 01/11
INSERT INTO ma_xac_nhan_sms (id, sdt, muc_dich, ma_bam, thoi_diem_gui, het_han, so_lan_thu, da_dung_luc) VALUES
(1, '0900000001', 'Đăng ký', 'CHO_GIU_CHO_MA_BAM', '2026-11-01 11:58:00', '2026-11-01 12:03:00', 1, '2026-11-01 12:00:00');

-- 20/11 phát một đợt voucher cho khách đã ghé (F1.8.9): lập Nháp, phát, rồi ghi voucher từng khách
INSERT INTO dot_phat_voucher (id, so_dot, mau_voucher_id, nguoi_lap_id, han_dung, loi_nhan) VALUES
(1, 'DPV-20261120-01', 5, 1, '2026-12-04', 'Sông Quê mời anh chị ghé lại');
UPDATE dot_phat_voucher SET trang_thai = 'Đã phát', thoi_diem_phat = '2026-11-20 09:00:00' WHERE id = 1;
INSERT INTO voucher (id, ma_voucher, tai_khoan_khach_id, mau_voucher_id, loai_giam, muc_giam, giam_toi_da, hoa_don_toi_thieu, pham_vi, nguon, ngay_phat, han_dung)
SELECT 1, 'VC-20261120-0001', 1, id, loai_giam, muc_giam, giam_toi_da, hoa_don_toi_thieu, pham_vi, nguon, '2026-11-20', '2026-12-04'
  FROM mau_voucher WHERE id = 5;
INSERT INTO dong_dot_phat (dot_phat_voucher_id, tai_khoan_khach_id, voucher_id, da_gui_thong_bao) VALUES (1, 1, 1, 1);

-- Xét hạng kỳ 12/2026: chi tiêu 12 tháng là hóa đơn ngày 14/11, giữ hạng Thành viên (QT-KQ-04)
INSERT INTO lich_su_hang (id, tai_khoan_khach_id, ky_xet, chi_tieu_12_thang, hang_cu_id, hang_moi_id) VALUES
(1, 1, '2026-12', 632000, 1, 1);

COMMIT;
