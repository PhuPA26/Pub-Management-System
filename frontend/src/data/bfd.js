/* =========================================================
   Danh mục chức năng lá – chép từ docs/survey/bfd-phan-ra-chuc-nang.md §3, §4
   Mỗi lá F1.x.y ứng với đúng một màn src/screens/F1-x-y.jsx.
   Sửa BFD thì sửa cả file này để menu ☰ và bảng đối chiếu khớp.
   d: thiết bị (desktop | tablet | kds | mobile)
   p: người dùng mẫu hiện trên khung (xem PERSONAS)
   a: xử lý tự động gắn với form (BFD §4)
   Phần quyền (ROLES) về sau có thể lấy từ API thay cho hằng số ở đây.
   ========================================================= */
export const PERSONAS = {
  owner: { name: "Phạm Quốc Hưng", role: "Chủ quán", shift: "Toàn thời gian" },
  qlB: { name: "Đỗ Minh Tuấn", role: "Quản lý ca", shift: "Ca B, 16:00–24:00" },
  qlA: { name: "Bùi Thanh Sơn", role: "Quản lý ca", shift: "Ca A, 10:00–16:00" },
  tnA: { name: "Vũ Thị Ngân", role: "Thu ngân, cả hai vai", shift: "Ca A, 10:00–16:00" },
  mai: { name: "Nguyễn Thị Mai", role: "Phục vụ", shift: "Ca B, Sân" },
  lan: { name: "Ngô Thị Lan", role: "Pha chế", shift: "Ca B, Quầy bar" },
  tnBan: { name: "Đặng Thu Hằng", role: "Thu ngân, phụ trách bàn", shift: "Ca B, 16:00–24:00" },
  tnTT: { name: "Lê Thị Hoa", role: "Thu ngân, thanh toán", shift: "Ca B, 16:00–24:00" },
  kho: { name: "Vũ Văn Hải", role: "Thủ kho", shift: "Ca kho, 07:00–15:00" },
  bt: { name: "Hoàng Văn Bình", role: "Bếp trưởng", shift: "Ca bếp trưởng, 14:00–23:30" },
  pv: { name: "Trần Văn Nam", role: "Phục vụ", shift: "Ca B, Tầng 1" },
  bep: { name: "Nguyễn Văn Tú", role: "Bếp nóng", shift: "Ca B" },
  khach: { name: "Anh Huy", role: "Khách hàng", shift: "" },
  nv: { name: "Trần Văn Nam", role: "Phục vụ", shift: "Ca B, Tầng 1" },
};

export const BRANCHES = [
  { c: "F1.0", n: "Quản trị hệ thống", m: "Chung", ic: "settings" },
  { c: "F1.1", n: "Quản lý bàn và đặt phòng VIP", m: "TV1", ic: "layout-grid" },
  { c: "F1.2", n: "Gọi món và chế biến", m: "TV1", ic: "chef-hat" },
  { c: "F1.3", n: "Thực đơn", m: "TV1", ic: "book-open" },
  { c: "F1.4", n: "Kho", m: "TV1", ic: "package" },
  { c: "F1.5", n: "Hóa đơn và thanh toán", m: "TV2", ic: "receipt" },
  { c: "F1.6", n: "Nhân viên", m: "TV2", ic: "users" },
  { c: "F1.7", n: "Báo cáo", m: "TV2", ic: "bar-chart-3" },
  { c: "F1.8", n: "Khách hàng thân thiết", m: "TV2", ic: "heart-handshake" },
];

export const BFD = [
  // F1.0 Quản trị hệ thống
  { c: "F1.0.1", n: "Đăng nhập, đổi mật khẩu và người trực máy", t: "Thao tác", u: "Mọi nhân viên (tài khoản cá nhân hoặc tài khoản máy)", d: "desktop", p: "qlB", r: "QT-NV-07, NFR-02, YC-NV-07" },
  { c: "F1.0.2", n: "Tài khoản và phân quyền", t: "Danh mục MD", u: "Chủ quán", d: "desktop", p: "owner", r: "QT-NV-01, 07, YC-NV-01, 07" },
  { c: "F1.0.3", n: "Khu vực và bàn", t: "Danh mục MD", u: "Chủ quán", d: "desktop", p: "owner", r: "NV01 §5, QT-KQ-08" },
  { c: "F1.0.4", n: "Ca làm việc và định biên", t: "Danh mục MD", u: "Chủ quán", d: "desktop", p: "owner", r: "QT-NV-02, QT-NV-04" },
  { c: "F1.0.5", n: "Phương thức thanh toán", t: "Danh mục", u: "Chủ quán", d: "desktop", p: "owner", r: "QT-HD-04" },
  { c: "F1.0.6", n: "Tham số hệ thống", t: "Danh mục", u: "Chủ quán", d: "desktop", p: "owner", r: "NFR-07" },

  // F1.1 Quản lý bàn và đặt phòng VIP
  { c: "F1.1.1", n: "Sơ đồ bàn và xếp bàn", t: "Thao tác", u: "Thu ngân phụ trách bàn (bàn thường), quản lý ca (phòng VIP)", d: "desktop", p: "tnBan", r: "QT-BG-01, 02, YC-BG-01",
    a: "Báo phục vụ khu vực khi bàn được xếp (YC-BG-06)" },
  { c: "F1.1.2", n: "Phiếu đặt bàn và danh sách chờ", t: "Chứng từ", u: "Thu ngân phụ trách bàn", d: "desktop", p: "tnBan", r: "QT-BG-02, QT-KQ-07, YC-BG-02, 12",
    a: "Nhả đặt bàn quá giờ hẹn + 15 phút (QT-BG-02); Báo khách kết quả xác nhận đặt online (QT-KQ-07); Báo thu ngân khi danh sách chờ còn khách và có bàn Trống" },
  { c: "F1.1.3", n: "Chuyển và gộp bàn", t: "Thao tác", u: "Người có quyền xếp loại bàn đó; quản lý ca khi chuyển giữa bàn thường và phòng VIP", d: "desktop", p: "tnBan", r: "QT-BG-05, YC-BG-08",
    a: "Chuyển dòng order, đổi số bàn trên màn hình bếp, hủy hóa đơn tạm (QT-BG-05)" },
  { c: "F1.1.4", n: "Tách bàn", t: "Thao tác", u: "Người có quyền xếp loại bàn đó; có phòng VIP thì quản lý ca", d: "desktop", p: "tnBan", r: "QT-BG-13, YC-BG-08",
    a: "Chuyển dòng order, đổi số bàn trên màn hình bếp, hủy hóa đơn tạm (QT-BG-13)" },
  { c: "F1.1.5", n: "Phiếu đặt phòng VIP và yêu cầu decor", t: "Chứng từ MD", u: "Quản lý ca", d: "desktop", p: "qlB", r: "QT-BG-02, 10, 11, QT-KQ-07, YC-BG-10",
    a: "Hủy đặt phòng và yêu cầu decor quá hạn cọc (QT-BG-11); Chuyển cọc thành doanh thu decor khi hủy muộn hoặc Không đến (QT-HD-09); Báo quản lý ca phòng VIP có cọc sau giờ hẹn + 60 phút" },
  { c: "F1.1.6", n: "Duyệt phụ kiện decor ngoài bảng giá", t: "Duyệt", u: "Chủ quán", d: "desktop", p: "owner", r: "QT-BG-10, QT-NV-01" },
  { c: "F1.1.7", n: "Lịch decor và giao việc decor", t: "Thao tác", u: "Quản lý ca", d: "desktop", p: "qlB", r: "QT-BG-12, YC-BG-11",
    a: "Tạo việc decor cho ngày tiệc, giờ bắt đầu = giờ phải xong − thời gian chuẩn bị; Báo đỏ khi chưa Hoàn tất lúc 30 phút trước giờ khách đến (QT-BG-12)" },
  { c: "F1.1.8", n: "Thực hiện việc decor", t: "Thao tác", u: "Phục vụ (app)", d: "tablet", p: "pv", r: "QT-BG-12, YC-BG-11",
    a: "Đánh dấu bắt đầu thì lập phiếu xuất vật tư decor chờ xác nhận (QT-KH-12)" },
  { c: "F1.1.9", n: "Gói decor và danh mục vật tư", t: "Danh mục MD", u: "Chủ quán", d: "desktop", p: "owner", r: "QT-BG-10, QT-KH-12" },
  { c: "F1.1.10", n: "Bảng giá phụ kiện decor", t: "Danh mục", u: "Chủ quán", d: "desktop", p: "owner", r: "QT-BG-10" },

  // F1.2 Gọi món và chế biến
  { c: "F1.2.1", n: "Bàn trong khu vực", t: "Thao tác", u: "Phục vụ (app)", d: "tablet", p: "pv", r: "QT-BG-07, 08, YC-BG-06",
    a: "Xác nhận dọn xong: bàn về Trống, báo thu ngân phụ trách bàn nếu danh sách chờ còn khách (QT-BG-02)" },
  { c: "F1.2.2", n: "Order của bàn", t: "Chứng từ MD", u: "Phục vụ (app)", d: "tablet", p: "pv", r: "QT-BG-03, 04, 06, 07, QT-KQ-08, 09, YC-BG-03, 04, 07, 09, 12",
    a: "Gửi món: kiểm tra tồn khả dụng, giữ tồn, chặn dòng thiếu tồn, ghi nhật ký gọi bị chặn (QT-BG-03, QT-KH-06); Sinh phiếu chế biến kèm hạn ra món (QT-BG-09); Trả tồn giữ khi hủy dòng Chờ làm, trả đồ uống, từ chối dòng QR; Hủy hóa đơn tạm khi order đổi lúc bàn Chờ thanh toán (QT-HD-01)" },
  { c: "F1.2.3", n: "Duyệt hủy món sau chế biến", t: "Duyệt", u: "Quản lý ca", d: "desktop", p: "qlB", r: "QT-BG-04, YC-BG-07",
    a: "Duyệt: xuất hao hụt theo định mức (QT-KH-03, YC-KH-03)" },
  { c: "F1.2.4", n: "Màn hình chế biến bếp và bar", t: "Thao tác", u: "Bếp và bar", d: "kds", p: "bep", r: "QT-BG-09, QT-TD-03, YC-BG-05, YC-TD-02",
    a: "Đổi màu vàng ở 80% thời gian chuẩn, đỏ khi quá hạn (QT-BG-09); Đã xong: báo phục vụ khu vực (YC-BG-06)" },
  { c: "F1.2.5", n: "Theo dõi ra món trong ca", t: "Tra cứu", u: "Quản lý ca", d: "desktop", p: "qlB", r: "QT-BG-09, QT-KQ-08" },

  // F1.3 Thực đơn
  { c: "F1.3.1", n: "Nhóm món", t: "Danh mục", u: "Chủ quán; quản lý ca cập nhật theo quyết định của chủ quán", d: "desktop", p: "owner", r: "QT-NV-01, YC-TD-01" },
  { c: "F1.3.2", n: "Món", t: "Danh mục", u: "Chủ quán; quản lý ca cập nhật; bếp trưởng đề xuất thời gian chuẩn", d: "desktop", p: "owner", r: "QT-TD-03, QT-BG-09, QT-BC-06, YC-TD-01" },
  { c: "F1.3.3", n: "Phiếu ban hành giá bán", t: "Chứng từ MD", u: "Chủ quán", d: "desktop", p: "owner", r: "QT-TD-01, YC-TD-01" },
  { c: "F1.3.4", n: "Định mức món", t: "Danh mục MD", u: "Bếp trưởng lập, chủ quán duyệt", d: "desktop", p: "bt", r: "QT-TD-02, YC-TD-01" },
  { c: "F1.3.5", n: "Tình trạng bán của món", t: "Thao tác", u: "Quản lý ca, bếp trưởng", d: "desktop", p: "qlB", r: "QT-TD-03, QT-KH-06, YC-TD-02, YC-KH-06",
    a: "Tự tạm ngưng và mở bán lại món theo số phần còn bán khi tồn khả dụng thay đổi (QT-TD-03, QT-KH-06)" },

  // F1.4 Kho
  { c: "F1.4.1", n: "Nguyên liệu và vật tư", t: "Danh mục", u: "Thủ kho", d: "desktop", p: "kho", r: "QT-KH-05, 07, 09, YC-KH-01, 07" },
  { c: "F1.4.2", n: "Nhà cung cấp", t: "Danh mục", u: "Thủ kho", d: "desktop", p: "kho", r: "YC-KH-01" },
  { c: "F1.4.3", n: "Phiếu đề nghị nhập hàng", t: "Chứng từ MD", u: "Bếp và bar, thủ kho", d: "desktop", p: "kho", r: "README §5.3" },
  { c: "F1.4.4", n: "Phiếu nhập kho", t: "Chứng từ MD", u: "Thủ kho lập; bếp, bar xác nhận đã nhận hàng trong ngày", d: "desktop", p: "kho", r: "QT-KH-01, 02, 07, YC-KH-02, 07",
    a: "Lưu phiếu: tính giá vốn bình quân (QT-KH-01), tự mở bán lại món đủ tồn (QT-TD-03)" },
  { c: "F1.4.5", n: "Phiếu trả nhà cung cấp", t: "Chứng từ MD", u: "Thủ kho", d: "desktop", p: "kho", r: "QT-KH-02, 08, YC-KH-02",
    a: "Trừ tồn theo lô hết hạn trước; tự tạm ngưng món thiếu tồn (QT-TD-03)" },
  { c: "F1.4.6", n: "Phiếu xuất hủy hàng hỏng", t: "Chứng từ MD", u: "Thủ kho lập, quản lý ca xác nhận", d: "desktop", p: "kho", r: "QT-KH-03, YC-KH-02",
    a: "Xác nhận: trừ tồn, tự tạm ngưng món thiếu tồn (QT-TD-03), báo thủ kho khi dưới mức tối thiểu (QT-KH-05)" },
  { c: "F1.4.7", n: "Phiếu hủy lô hết hạn", t: "Chứng từ MD", u: "Thủ kho lập, quản lý ca xác nhận", d: "desktop", p: "kho", r: "QT-KH-10, YC-KH-08",
    a: "Đầu ngày kinh doanh: khóa lô Hết hạn (QT-KH-10)" },
  { c: "F1.4.8", n: "Phiếu hủy hàng tươi cuối ngày", t: "Chứng từ MD", u: "Bếp trưởng (danh sách đóng quán) lập, quản lý ca B xác nhận", d: "desktop", p: "bt", r: "QT-KH-11, YC-KH-09",
    a: "Xác nhận: tồn hàng tươi về 0, phần lệch chuyển thành chênh lệch kiểm kê" },
  { c: "F1.4.9", n: "Phiếu xuất vật tư decor", t: "Chứng từ MD", u: "Hệ thống lập, quản lý ca xác nhận", d: "desktop", p: "qlB", r: "QT-KH-12, YC-KH-10",
    a: "Phiếu do hệ thống lập khi phục vụ đánh dấu bắt đầu việc decor trên F1.1.8 (QT-KH-12)" },
  { c: "F1.4.10", n: "Biên bản kiểm kê", t: "Chứng từ MD", u: "Thủ kho, pha chế và quản lý ca B nhập; quản lý ca hoặc chủ quán duyệt", d: "desktop", p: "qlB", r: "QT-KH-04, 08, YC-KH-04",
    a: "Duyệt dòng chênh lệch: lập phiếu điều chỉnh tồn (QT-KH-04)" },
  { c: "F1.4.11", n: "Tồn kho hiện tại", t: "Tra cứu", u: "Thủ kho, quản lý ca", d: "desktop", p: "kho", r: "QT-KH-05, 06, 12, YC-KH-06, 10",
    a: "Kiểm tra tồn vật tư cho ngày tiệc khi yêu cầu decor Đã xác nhận (QT-KH-12); Báo thủ kho khi dưới mức tối thiểu (QT-KH-05)" },
  { c: "F1.4.12", n: "Thẻ kho", t: "Báo cáo", u: "Thủ kho", d: "desktop", p: "kho", r: "YC-KH-05" },
  { c: "F1.4.13", n: "Lô cận hạn và hết hạn", t: "Tra cứu", u: "Thủ kho, quản lý ca, pha chế", d: "desktop", p: "kho", r: "QT-KH-09, 10, YC-KH-08",
    a: "Hằng ngày đầu ngày kinh doanh: đánh dấu lô Cận hạn, khóa lô Hết hạn (QT-KH-09, 10)" },
  { c: "F1.4.14", n: "Hủy hàng tươi và giờ hết tồn", t: "Báo cáo", u: "Thủ kho", d: "desktop", p: "kho", r: "QT-KH-05, 11, YC-KH-09",
    a: "Ghi giờ hết tồn khả dụng của hàng tươi trong ngày (QT-KH-05)" },
  { c: "F1.4.15", n: "Phiếu điều chỉnh kho", t: "Chứng từ MD", u: "Thủ kho", d: "desktop", p: "kho", r: "QT-KH-01, 04, YC-KH-02",
    a: "Điều chỉnh đơn giá: tính lại giá vốn bình quân (QT-KH-01); Thay đổi tồn: tự tạm ngưng hoặc mở bán món (QT-TD-03)" },

  // F1.5 Hóa đơn và thanh toán
  { c: "F1.5.1", n: "Hóa đơn bàn", t: "Chứng từ MD", u: "Thu ngân thanh toán", d: "desktop", p: "tnTT", r: "QT-HD-01, 02, 03, 08, 09, QT-KQ-01, 02, 06, YC-HD-01, 02, 08, YC-KQ-03",
    a: "In hóa đơn tạm: voucher chuyển Đang dùng; hóa đơn tạm bị hủy thì voucher về Còn hiệu lực (QT-KQ-06)" },
  { c: "F1.5.2", n: "Tách hóa đơn", t: "Thao tác", u: "Thu ngân thanh toán", d: "desktop", p: "tnTT", r: "QT-HD-10, YC-HD-04" },
  { c: "F1.5.3", n: "Thanh toán hóa đơn", t: "Chứng từ MD", u: "Thu ngân thanh toán", d: "desktop", p: "tnTT", r: "QT-HD-04, 06, YC-HD-03, 05",
    a: "Giao dịch thanh toán: hóa đơn Đã thanh toán, đóng order, xuất bán theo định mức và lô hết hạn trước, bàn Chờ dọn, phiếu cọc Đã trừ vào hóa đơn (QT-HD-06, 09, QT-KH-03, 08); Cộng điểm, voucher Đã dùng (QT-KQ-03, 06)" },
  { c: "F1.5.4", n: "Duyệt giảm giá ngoài chương trình", t: "Duyệt", u: "Quản lý ca (đến 20%), chủ quán (trên 20%)", d: "desktop", p: "qlB", r: "QT-HD-02, QT-NV-01, YC-HD-02" },
  { c: "F1.5.5", n: "Tra cứu và in lại hóa đơn", t: "Tra cứu", u: "Thu ngân, quản lý ca", d: "desktop", p: "tnTT", r: "QT-HD-05" },
  { c: "F1.5.6", n: "Phiếu hoàn tiền", t: "Chứng từ MD", u: "Thu ngân lập; quản lý ca duyệt, chủ quán nếu quá ngày kinh doanh", d: "desktop", p: "tnTT", r: "QT-HD-05, 06, YC-HD-06",
    a: "Duyệt: hoàn nhập kho món chưa phục vụ (QT-HD-06); Trừ điểm theo số tiền hoàn (QT-KQ-03)" },
  { c: "F1.5.7", n: "Phiếu thu cọc decor", t: "Chứng từ", u: "Thu ngân thanh toán", d: "desktop", p: "tnTT", r: "QT-BG-11, QT-HD-09, YC-HD-09",
    a: "Lưu phiếu: yêu cầu decor Đã xác nhận, kiểm tra tồn vật tư cho ngày tiệc (QT-KH-12)" },
  { c: "F1.5.8", n: "Phiếu hoàn cọc decor", t: "Chứng từ", u: "Thu ngân thanh toán lập, quản lý ca duyệt", d: "desktop", p: "tnTT", r: "QT-BG-11, QT-HD-11, YC-HD-09" },
  { c: "F1.5.9", n: "Phiếu chốt ca thu ngân", t: "Chứng từ MD", u: "Thu ngân lập, quản lý ca xác nhận", d: "desktop", p: "tnTT", r: "QT-HD-07, YC-HD-07",
    a: "Xác nhận: báo chủ quán khi chênh lệch vượt ngưỡng 50.000 đ (QT-HD-07)" },
  { c: "F1.5.10", n: "Chương trình giảm giá", t: "Danh mục", u: "Chủ quán", d: "desktop", p: "owner", r: "QT-HD-02" },
  { c: "F1.5.11", n: "Phụ thu và ngày lễ", t: "Danh mục", u: "Chủ quán", d: "desktop", p: "owner", r: "QT-HD-03" },

  // F1.6 Nhân viên
  { c: "F1.6.1", n: "Hồ sơ nhân viên", t: "Danh mục", u: "Chủ quán", d: "desktop", p: "owner", r: "QT-NV-01, YC-NV-01" },
  { c: "F1.6.2", n: "Lịch ca tuần", t: "Chứng từ MD", u: "Quản lý ca lập, chủ quán duyệt và công bố", d: "desktop", p: "qlB", r: "QT-NV-02, 06, YC-NV-02" },
  { c: "F1.6.3", n: "Điều chuyển vai và khu vực trong ca", t: "Thao tác", u: "Quản lý ca", d: "desktop", p: "qlB", r: "QT-NV-06, YC-NV-06" },
  { c: "F1.6.4", n: "Danh sách đóng quán", t: "Chứng từ MD", u: "Quản lý ca B", d: "desktop", p: "qlB", r: "QT-NV-04, YC-NV-06",
    a: "Khóa quyền tạm của danh sách đóng quán khi chốt báo cáo ngày (F1.7.6) hoặc 02:00 (QT-NV-04)" },
  { c: "F1.6.5", n: "Phiếu đổi ca", t: "Chứng từ", u: "Nhân viên đề nghị, quản lý ca duyệt; quản lý ca xếp người thay khi có người báo nghỉ", d: "desktop", p: "qlB", r: "QT-NV-05, YC-NV-04",
    a: "Duyệt: chuyển ca, vai trong ca và khu vực của người xin sang người nhận trên lịch ca (QT-NV-05, 06)" },
  { c: "F1.6.6", n: "Chấm công", t: "Thao tác", u: "Mọi nhân viên (máy chấm công tại quầy)", d: "tablet", p: "nv", r: "QT-NV-03, YC-NV-03" },
  { c: "F1.6.7", n: "Bổ sung chấm công và xác nhận làm thêm", t: "Thao tác", u: "Quản lý ca", d: "desktop", p: "qlB", r: "QT-NV-03, YC-NV-03" },
  { c: "F1.6.8", n: "Lịch ca và công của tôi", t: "Tra cứu", u: "Nhân viên, quản lý ca (tài khoản cá nhân)", d: "desktop", p: "nv", r: "QT-NV-08, YC-NV-02, 03, 08" },
  { c: "F1.6.9", n: "Bảng công tháng", t: "Báo cáo", u: "Quản lý ca, chủ quán", d: "desktop", p: "owner", r: "QT-NV-03, YC-NV-03" },
  { c: "F1.6.10", n: "Đăng ký ca mong muốn", t: "Chứng từ MD", u: "Mọi nhân viên", d: "desktop", p: "nv", r: "NV04 §2, §4, YC-NV-02" },

  // F1.7 Báo cáo
  { c: "F1.7.1", n: "Báo cáo doanh thu", t: "Báo cáo", u: "Quản lý ca, chủ quán", d: "desktop", p: "owner", r: "QT-BC-01, YC-BC-01" },
  { c: "F1.7.2", n: "Món bán chạy", t: "Báo cáo", u: "Quản lý ca, chủ quán", d: "desktop", p: "owner", r: "QT-BC-02, 06, YC-BC-02, 07" },
  { c: "F1.7.3", n: "Tồn kho tổng hợp và giá trị tồn", t: "Báo cáo", u: "Chủ quán, thủ kho", d: "desktop", p: "owner", r: "QT-BC-03, YC-BC-03" },
  { c: "F1.7.4", n: "Kiểm soát thất thoát", t: "Báo cáo", u: "Chủ quán", d: "desktop", p: "owner", r: "YC-BC-04" },
  { c: "F1.7.5", n: "Thời gian ra món và món bị chặn", t: "Báo cáo", u: "Quản lý ca, chủ quán, bếp trưởng; thủ kho (phần món bị chặn)", d: "desktop", p: "owner", r: "QT-BC-05, YC-BC-06" },
  { c: "F1.7.6", n: "Chốt báo cáo ngày", t: "Thao tác", u: "Quản lý ca B chốt, chủ quán xem", d: "desktop", p: "qlB", r: "QT-BC-04, YC-BC-05",
    a: "Chốt: khóa quyền tạm của danh sách đóng quán (QT-NV-04); Lập danh sách món bán chạy hiển thị và dòng lý do (QT-BC-06, QT-KQ-09)" },

  // F1.8 Khách hàng thân thiết
  { c: "F1.8.1", n: "Đăng ký và đăng nhập tài khoản khách", t: "Thao tác", u: "Khách muốn tích điểm (web)", d: "mobile", p: "khach", r: "QT-KQ-01, YC-KQ-01" },
  { c: "F1.8.2", n: "Tài khoản của tôi", t: "Tra cứu", u: "Thành viên (web)", d: "mobile", p: "khach", r: "QT-KQ-03, 04, YC-KQ-01" },
  { c: "F1.8.3", n: "Ví voucher và đổi điểm", t: "Thao tác", u: "Thành viên (web)", d: "mobile", p: "khach", r: "QT-KQ-05, YC-KQ-02",
    a: "Hằng ngày: hết hạn điểm và voucher (QT-KQ-03, 05)" },
  { c: "F1.8.4", n: "Đặt bàn online", t: "Chứng từ", u: "Khách, không cần tài khoản; thành viên (web)", d: "mobile", p: "khach", r: "QT-KQ-07, QT-BG-10, 11, YC-KQ-06" },
  { c: "F1.8.5", n: "Gọi món qua QR tại bàn", t: "Chứng từ MD", u: "Khách tại bàn, không cần tài khoản (quét QR ở bàn)", d: "mobile", p: "khach", r: "QT-KQ-08, 09, QT-BG-03, YC-KQ-07, 09",
    a: "Gửi món: kiểm tra và giữ tồn dòng QR, báo phục vụ khu vực; báo quản lý ca khi chờ quá 5 phút (QT-KQ-08); Khách tự hủy dòng Chờ xác nhận: trả tồn giữ" },
  { c: "F1.8.6", n: "Hồ sơ khách hàng", t: "Thao tác", u: "Chủ quán, quản lý ca (xem)", d: "desktop", p: "owner", r: "QT-KQ-01, 04" },
  { c: "F1.8.7", n: "Chính sách điểm và hạng thành viên", t: "Danh mục MD", u: "Chủ quán", d: "desktop", p: "owner", r: "QT-KQ-03, 04",
    a: "Ngày 1 hằng tháng: xét hạng, phát voucher lên hạng và sinh nhật (QT-KQ-04, 05)" },
  { c: "F1.8.8", n: "Mẫu voucher", t: "Danh mục", u: "Chủ quán", d: "desktop", p: "owner", r: "QT-KQ-05" },
  { c: "F1.8.9", n: "Đợt phát voucher khách quen", t: "Chứng từ MD", u: "Chủ quán", d: "desktop", p: "owner", r: "QT-KQ-05, YC-KQ-05" },
  { c: "F1.8.10", n: "Báo cáo khách hàng thân thiết", t: "Báo cáo", u: "Chủ quán", d: "desktop", p: "owner", r: "YC-KQ-08" },
];

/* =========================================================
   Tài khoản theo chức vụ: menu ☰ chỉ hiện các màn chức vụ đó được dùng
   ========================================================= */
export const GROUPS = {
  "F1.0": { n: "Quản trị hệ thống", ic: "settings" },
  "F1.1": { n: "Bàn và đặt phòng VIP", ic: "layout-grid" },
  "F1.2": { n: "Gọi món và chế biến", ic: "chef-hat" },
  "F1.3": { n: "Thực đơn", ic: "book-open" },
  "F1.4": { n: "Kho", ic: "package" },
  "F1.5": { n: "Hóa đơn và thanh toán", ic: "receipt" },
  "F1.6": { n: "Nhân viên", ic: "users" },
  "F1.7": { n: "Báo cáo", ic: "bar-chart-3" },
  "F1.8": { n: "Khách hàng thân thiết", ic: "heart-handshake" },
};
const STAFF = ["F1.6.8", "F1.6.10", "F1.6.5"];
/* kind: personal = tài khoản riêng của một người; station = tài khoản của máy đặt tại quán,
   nhân viên trong ca dùng chung và chọn "người trực" khi nhận máy */
export const ROLES = {
  /* ----- Tài khoản cá nhân ----- */
  chuquan: { kind: "personal", label: "Chủ quán", icon: "crown", who: { name: "Phạm Quốc Hưng", shift: "Toàn thời gian" }, home: "F1.7.1", user: "hung.pq",
    leaves: ["F1.0.2","F1.0.3","F1.0.4","F1.0.5","F1.0.6","F1.1.6","F1.1.9","F1.1.10","F1.3.1","F1.3.2","F1.3.3","F1.3.4","F1.4.10","F1.5.4","F1.5.6","F1.5.10","F1.5.11","F1.6.1","F1.6.2","F1.6.5","F1.6.9","F1.7.1","F1.7.2","F1.7.3","F1.7.4","F1.7.5","F1.7.6","F1.8.6","F1.8.7","F1.8.8","F1.8.9","F1.8.10"],
    notes: ["Chênh lệch kiểm kê tôm sú −0,6 kg chờ duyệt", "Lịch ca tuần 23–29/11 chờ duyệt", "Báo cáo ngày 14/11 đã chốt lúc 00:55"] },
  quanly: { kind: "personal", label: "Quản lý ca", icon: "clipboard-check", who: { name: "Đỗ Minh Tuấn", shift: "Ca B, 16:00–24:00" }, home: "F1.1.1", user: "tuan.dm",
    leaves: ["F1.1.1","F1.1.3","F1.1.4","F1.1.5","F1.1.7","F1.2.3","F1.2.5","F1.3.1","F1.3.2","F1.3.5","F1.4.6","F1.4.7","F1.4.8","F1.4.9","F1.4.10","F1.4.11","F1.4.13","F1.5.4","F1.5.5","F1.5.6","F1.5.8","F1.5.9","F1.6.2","F1.6.3","F1.6.4","F1.6.7","F1.6.9","F1.7.1","F1.7.2","F1.7.5","F1.7.6","F1.8.6"].concat(STAFF),
    notes: ["S08 đề nghị giảm 150.000 đ chờ duyệt", "Hủy món Gà rang muối bàn S03 chờ duyệt", "P03 chưa xong decor, khách đến 19:00", "Yêu cầu phòng VIP online 28/11 chờ xác nhận"] },
  /* Bếp trưởng: việc quản lý bếp làm trên tài khoản cá nhân; khi đứng bếp thì trực máy bếp (QT-NV-01, 07) */
  beptruong: { kind: "personal", label: "Bếp trưởng", icon: "chef-hat", who: { name: "Hoàng Văn Bình", shift: "Ca bếp trưởng, 14:00–23:30" }, home: "F1.3.5", user: "binh.hv",
    leaves: ["F1.3.2","F1.3.4","F1.3.5","F1.4.3","F1.4.8","F1.7.5"].concat(STAFF),
    notes: ["Đề xuất Gà rang muối 22 phút chờ chủ quán duyệt", "Định mức Lẩu thái hải sản bản 3 chờ duyệt", "Mực ống tươi hết lúc 20:31"] },
  nhanvien: { kind: "personal", label: "Nhân viên", icon: "user-round", who: { name: "Trần Văn Nam", shift: "Phục vụ, Ca B" }, home: "F1.6.8", user: "nam.tv",
    leaves: STAFF.slice(),
    notes: ["Lịch ca tuần 16–22/11 đã công bố", "Hạn đăng ký ca tuần 23–29/11: Thứ Năm 19/11", "Đi muộn 5 phút ngày 10/11 đã ghi nhận"] },

  /* ----- Tài khoản máy của quán ----- */
  thungan: { kind: "station", label: "Máy thu ngân", icon: "monitor", who: { name: "Lê Thị Hoa", shift: "Quầy thu ngân, Ca B" }, home: "F1.1.1", user: "may.thungan",
    crew: ["Đặng Thu Hằng|Thu ngân phụ trách bàn", "Lê Thị Hoa|Thu ngân thanh toán", "Vũ Thị Ngân|Thu ngân ca A"],
    leaves: ["F1.1.1","F1.1.2","F1.1.3","F1.1.4","F1.5.1","F1.5.2","F1.5.3","F1.5.5","F1.5.6","F1.5.7","F1.5.8","F1.5.9"],
    notes: ["B05 gọi thanh toán", "Có 1 nhóm khách trong danh sách chờ", "Đặt bàn online 20:00 của chị Linh chờ xác nhận"] },
  phucvu: { kind: "station", label: "Máy phục vụ", icon: "tablet-smartphone", who: { name: "Trần Văn Nam", shift: "Ca B, Tầng 1" }, home: "F1.2.1", user: "may.phucvu", tablet: true,
    crew: ["Trần Văn Nam|Phục vụ Tầng 1", "Phạm Thu Trang|Phục vụ Tầng 1", "Nguyễn Thị Mai|Phục vụ Sân", "Đinh Thu Hà|Phục vụ Tầng 2"],
    leaves: ["F1.2.1","F1.2.2","F1.1.8"],
    notes: ["B05: khách gọi 2 Coca-Cola qua QR", "B11: Nem chua rán đã xong, mang ra", "B03 vừa được xếp 4 khách"] },
  bep: { kind: "station", label: "Máy bếp", icon: "utensils", who: { name: "Nguyễn Văn Tú", shift: "Bếp nóng, Ca B" }, home: "F1.2.4", user: "may.bep", dark: true,
    crew: ["Hoàng Văn Bình|Bếp trưởng", "Nguyễn Văn Tú|Bếp nóng", "Lý Văn Hùng|Bếp nướng"],
    leaves: ["F1.2.4","F1.4.3","F1.4.4"],
    notes: ["B05 thêm 1 Gà rang muối", "Mực ống tươi đã hết lúc 20:31", "Gà rang muối trễ 6 lần 19:30–20:30"] },
  bar: { kind: "station", label: "Máy quầy bar", icon: "beer", who: { name: "Ngô Thị Lan", shift: "Quầy bar, Ca B" }, home: "F1.2.4", user: "may.bar", dark: true,
    crew: ["Ngô Thị Lan|Pha chế", "Trịnh Minh Khoa|Pha chế"],
    leaves: ["F1.2.4","F1.4.3","F1.4.4","F1.4.10","F1.4.13"],
    notes: ["Lô Coca-Cola COC-261020 cận hạn, bán trước", "Kiểm kê cuối ca B lúc 23:30"] },
  kho: { kind: "station", label: "Máy kho", icon: "package", who: { name: "Vũ Văn Hải", shift: "Phòng kho, 07:00–15:00" }, home: "F1.4.11", user: "may.kho",
    crew: ["Vũ Văn Hải|Thủ kho", "Bùi Thanh Sơn|Quản lý ca A (nhận hàng thay)"],
    leaves: ["F1.4.1","F1.4.2","F1.4.3","F1.4.4","F1.4.5","F1.4.6","F1.4.7","F1.4.10","F1.4.11","F1.4.12","F1.4.13","F1.4.14","F1.4.15","F1.7.3","F1.7.5"],
    notes: ["Đậu phộng rang dưới mức tối thiểu", "Lô Coca-Cola COC-261020 cận hạn 05/12"] },
  /* Máy chấm công tại quầy: không có người trực, mỗi nhân viên chấm bằng tài khoản cá nhân (BFD §3, F1.6.6) */
  chamcong: { kind: "station", label: "Máy chấm công", icon: "fingerprint", who: { name: "Nhân viên tự chấm", shift: "Quầy thu ngân" }, home: "F1.6.6", user: "may.chamcong",
    leaves: ["F1.6.6"], notes: [] },
};

/* Màn cha của từng màn: nút quay lại về đây khi không có trang trước trong cùng hệ thống */
export const PARENT = {
  "F1.1.2": "F1.1.1", "F1.1.3": "F1.1.1", "F1.1.4": "F1.1.1", "F1.1.5": "F1.1.1", "F1.1.7": "F1.1.5",
  "F1.1.8": "F1.2.1", "F1.1.10": "F1.1.9",
  "F1.2.2": "F1.2.1", "F1.2.3": "F1.2.5",
  "F1.3.2": "F1.3.1", "F1.3.3": "F1.3.2", "F1.3.4": "F1.3.2",
  "F1.4.2": "F1.4.1", "F1.4.3": "F1.4.11", "F1.4.4": "F1.4.11", "F1.4.5": "F1.4.11", "F1.4.6": "F1.4.11", "F1.4.7": "F1.4.13",
  "F1.4.8": "F1.4.11", "F1.4.9": "F1.4.11", "F1.4.10": "F1.4.11", "F1.4.12": "F1.4.11", "F1.4.14": "F1.4.11", "F1.4.15": "F1.4.11",
  "F1.5.2": "F1.5.1", "F1.5.3": "F1.5.1", "F1.5.4": "F1.5.1", "F1.5.6": "F1.5.5", "F1.5.7": "F1.5.1", "F1.5.8": "F1.5.5", "F1.5.9": "F1.5.1",
  "F1.6.3": "F1.6.2", "F1.6.4": "F1.6.2", "F1.6.5": "F1.6.8", "F1.6.7": "F1.6.9", "F1.6.10": "F1.6.8",
  "F1.7.2": "F1.7.1", "F1.7.3": "F1.7.1", "F1.7.4": "F1.7.1", "F1.7.5": "F1.7.1", "F1.7.6": "F1.7.1",
  "F1.8.3": "F1.8.2", "F1.8.7": "F1.8.6", "F1.8.8": "F1.8.6", "F1.8.9": "F1.8.8", "F1.8.10": "F1.8.6",
};
/* Người dùng mẫu của từng màn → tài khoản */
export const P2R = { owner: "chuquan", qlB: "quanly", qlA: "quanly", tnA: "thungan", tnTT: "thungan", tnBan: "thungan", pv: "phucvu", mai: "phucvu", nv: "nhanvien", bep: "bep", lan: "bar", bt: "beptruong", kho: "kho", khach: "khach" };

export const DEVICES = {
  desktop: "Máy tính (quầy, văn phòng)",
  tablet: "Máy tính bảng ngang",
  kds: "Màn hình cố định bếp và bar (chế độ tối)",
  mobile: "Trình duyệt điện thoại của khách",
};

/* "F1.1.1" → "F1-1-1" (tên file màn) và "/man-hinh/F1-1-1" (đường dẫn) */
export const screenId = (code) => code.replace(/\./g, "-");
export const screenPath = (code) => "/man-hinh/" + screenId(code);
export const findLeaf = (code) => BFD.find((x) => x.c === code);
