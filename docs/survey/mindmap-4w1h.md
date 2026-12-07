# Mindmap 4W+1H của khảo sát

> Tổng hợp câu trả lời 4W+1H (Who, What, Where, When, How) theo bài tập ở tài liệu hướng dẫn xây dựng HTTTQL (phần Khảo sát). Nội dung rút từ các tài liệu nghiệp vụ 00–05 và biểu mẫu mô phỏng, mô tả hiện trạng của Quán nhậu Sông Quê (tên giả định), không thêm thông tin mới. Chi tiết và nguồn nằm ở từng nghiệp vụ.

```mermaid
mindmap
  root((Quán nhậu Sông Quê))
    NV01 Bàn và gọi món
      Who: thu ngân, phục vụ, bếp, bar, quản lý ca, khách
      What: đặt bàn, xếp bàn, order, chế biến, decor phòng VIP
      Where: quầy thu ngân, bàn, bếp, quầy bar, phòng P01–P04
      When: 10:00–24:00, cao điểm 18:00–21:30, bếp nhận món đến 23:30
      How: sổ đặt bàn, bảng trắng, phiếu order ba liên, Zalo
    NV02 Thực đơn và kho
      Who: chủ quán, bếp trưởng, thủ kho, pha chế, nhà cung cấp
      What: món, giá, định mức, nhập, xuất, kiểm kê, hạn sử dụng
      Where: kho khô, tủ đông, tủ mát quầy bar, cửa kho
      When: nhận hàng 07:00–09:30, kiểm kê cuối ngày và chủ nhật
      How: Excel kho, phiếu giao, phiếu lĩnh, đếm và cân tay
    NV03 Hóa đơn và thanh toán
      Who: thu ngân, phục vụ, quản lý ca, chủ quán, khách
      What: hóa đơn, giảm giá, phụ thu, thanh toán, hoàn tiền, chốt ca
      Where: quầy thu ngân, tại bàn
      When: khi khách gọi tính tiền, cuối ca A 16:00, cuối ca B sau 24:00
      How: liên 3 phiếu order, máy tính tiền, QR chuyển khoản, máy POS, sổ bàn giao
    NV04 Nhân viên và báo cáo
      Who: chủ quán, quản lý ca, mọi nhân viên
      What: hồ sơ, lịch ca, đổi ca, chấm công, báo cáo
      Where: quầy thu ngân, bảng tin, nhóm Zalo
      When: lịch tuần trước thứ Sáu, chấm công đầu và cuối ca, báo cáo sau chốt ca
      How: sổ nhân viên, Excel lịch ca, sổ chấm công, tin nhắn báo cáo
    NV05 Khách hàng thân thiết
      Who: chủ quán, quản lý ca, thu ngân, khách quen
      What: nhận diện khách quen, giữ bàn, giảm giá khách quen
      Where: quầy thu ngân, Zalo cá nhân
      When: khi khách đặt bàn, khi thanh toán
      How: trí nhớ, danh bạ điện thoại, giảm giá miệng
```

| Nghiệp vụ | Who | What | Where | When | How | Nguồn |
| --- | --- | --- | --- | --- | --- | --- |
| 01 Bàn và gọi món | Thu ngân nhận đặt bàn, phục vụ tự xếp khách và ghi món, bếp và bar chế biến, quản lý ca nhận decor phòng VIP | Đặt bàn, xếp bàn, gọi và thêm món, hủy món, decor phòng VIP | Quầy thu ngân, cửa quán, bàn, bếp, quầy bar, tầng 2 | Cả ngày 10:00–24:00, cao điểm 18:00–21:30 | Sổ đặt bàn, bảng trắng, phiếu order ba liên, báo miệng, Zalo | [NV01 §3](01-quan-ly-ban-va-goi-mon.md), [mẫu 01](forms/mau-01-phieu-order.md) |
| 02 Thực đơn và kho | Chủ quán định giá, bếp trưởng đề xuất món, thủ kho nhập xuất kiểm kê, pha chế đếm bia | Thực đơn, giá, nhập kho, xuất bếp và bar, xuất hủy, kiểm kê, hạn sử dụng | Kho, tủ đông, tủ mát, cửa kho | Nhận hàng buổi sáng, kiểm kê cuối ngày và chủ nhật | Excel kho, phiếu giao, phiếu lĩnh, đếm và cân | [NV02 §3](02-quan-ly-thuc-don-va-kho.md), [mẫu 02](forms/mau-02-nhap-kho-kiem-ke.md) |
| 03 Hóa đơn và thanh toán | Thu ngân tính tiền, phục vụ đếm vỏ và mang hóa đơn, quản lý ca cho giảm giá và nhận bàn giao | Hóa đơn tạm, giảm giá, phụ thu, thanh toán, hoàn tiền, chốt ca | Quầy thu ngân, tại bàn | Khi khách gọi tính tiền, cuối mỗi ca | Gom liên 3, nhập máy tính tiền, tính tay, QR, POS, sổ bàn giao | [NV03 §3](03-quan-ly-hoa-don-va-thanh-toan.md), [mẫu 03](forms/mau-03-hoa-don-chot-ca.md) |
| 04 Nhân viên và báo cáo | Chủ quán tuyển và duyệt lịch, quản lý ca lập lịch và tổng hợp công, nhân viên chấm công | Hồ sơ, lịch ca, đổi ca, chấm công, báo cáo doanh thu và tồn kho | Quầy thu ngân, bảng tin, Zalo | Thứ Năm–thứ Sáu lập lịch, đầu và cuối ca chấm công, cuối tháng tổng hợp | Sổ nhân viên, Excel, sổ chấm công, tin nhắn và ảnh Excel | [NV04 §3](04-quan-ly-nhan-vien-va-bao-cao.md), [mẫu 04](forms/mau-04-phan-ca-cham-cong.md), [mẫu 05](forms/mau-05-bao-cao-ngay.md) |
| 05 Khách hàng thân thiết | Quản lý ca, chủ quán nhận ra khách quen, thu ngân giảm theo lời quản lý ca | Nhận diện khách quen, giữ bàn, giảm giá hoặc tặng món cho khách quen | Quầy thu ngân, Zalo và điện thoại cá nhân | Khi khách đặt bàn, khi thanh toán | Trí nhớ, danh bạ, giảm giá ngoài chương trình lý do "khách quen" | [NV05 §3](05-quan-ly-khach-hang-than-thiet.md), [mẫu 05](forms/mau-05-bao-cao-ngay.md) |
