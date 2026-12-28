# 00. Tổng quan quán nhậu

> Hiện trạng mô phỏng tại Quán nhậu Sông Quê (tên giả định) theo kịch bản ở [README §1](README.md#1-thông-tin-khảo-sát). Nhóm chưa khảo sát trực tiếp tại quán. Số liệu quy mô, doanh thu và nhân sự là giả định hợp lý cho một quán nhậu quy mô vừa ở Hà Nội, cần xác nhận khi có cơ sở thực tế.

## 1. Thông tin chung

| Mục | Nội dung |
| --- | --- |
| Tên cơ sở | Quán nhậu Sông Quê (tên giả định) |
| Loại hình | Hộ kinh doanh dịch vụ ăn uống, chủ quán trực tiếp điều hành |
| Địa điểm | Một cơ sở tại Hà Nội, mặt phố, có sân trước và bãi giữ xe máy |
| Diện tích sử dụng | Khoảng 400 m² gồm tầng 1, sân trước, tầng 2, bếp và kho |
| Giờ hoạt động | 10:00–24:00 hằng ngày. Bếp nhận món đến 23:30. Đóng cửa ngày mùng 1 và mùng 2 Tết. |
| Lượng khách | Ngày thường 55–60 lượt bàn, khoảng 200 khách. Cuối tuần và ngày lễ 70–80 lượt bàn, khoảng 300 khách. Giờ cao điểm 18:00–21:30. |
| Doanh thu | Trung bình 45–60 triệu đồng/ngày. Đồ uống chiếm khoảng 40%, món ăn khoảng 60%. |

## 2. Quy mô và bố trí mặt bằng

| Khu vực | Mã bàn | Số bàn | Chỗ tiêu chuẩn/bàn | Ghi chú |
| --- | --- | ---: | ---: | --- |
| Tầng 1 trong nhà | B01–B16 | 16 | 4–6 | Có điều hòa, gần quầy bar và quầy thu ngân |
| Sân trước | S01–S10 | 10 | 4–8 | Bàn nhựa, ghép được khi đông khách, chỉ phục vụ khi trời không mưa |
| Tầng 2 phòng riêng | P01–P04 | 4 | 10–12 | Phòng VIP. Nhận đặt trước, có phụ thu phòng riêng (NV03), nhận trang trí theo yêu cầu cho tiệc (NV01) |
| **Tổng** | | **30** | | Khoảng 150 chỗ ngồi |

Khu phụ trợ: bếp nóng, bếp nướng ngoài sân, quầy bar (bia, rượu, nước ngọt, đá), kho khô và tủ đông/tủ mát, quầy thu ngân cạnh lối vào.

## 3. Mô hình kinh doanh

| Khía cạnh | Mô tả |
| --- | --- |
| Phân khúc | Quán nhậu bình dân đến trung cấp, khách chủ yếu là nhóm bạn, đồng nghiệp sau giờ làm, tiệc nhỏ. |
| Sản phẩm | Khoảng 80 món ăn (mồi nhậu, nướng, lẩu, hải sản, rau) và 30 loại đồ uống (bia chai, bia lon, bia hơi theo cốc, rượu, nước ngọt). Chi tiết ở NV02. |
| Cách phục vụ | Khách ngồi bàn, phục vụ ghi món tại bàn. Món ăn chuyển xuống bếp, đồ uống chuyển ra quầy bar. Khách thanh toán một lần khi ra về. |
| Đặt bàn | Nhận qua điện thoại, Zalo hoặc trực tiếp. Phòng riêng tầng 2 bắt buộc đặt trước. |
| Dịch vụ decor | Trang trí phòng VIP cho sinh nhật, liên hoan, sự kiện công ty theo yêu cầu của khách khi đặt phòng. Hiện báo giá miệng, ghi chú tay, có khách cọc có khách không. |
| Thanh toán | Tiền mặt, chuyển khoản qua mã QR của quán, thẻ ngân hàng qua máy POS và ví điện tử. |
| Giá | Giá niêm yết trên thực đơn, đã gồm thuế. Phụ thu phòng riêng và phụ thu ngày lễ theo quy định của chủ quán. |
| Khuyến mại | Giảm giá theo chương trình do chủ quán ban hành (ví dụ giảm 5% món ăn với hóa đơn từ 1.000.000 đồng). Ngoài chương trình, quản lý ca có thể giảm giá cho khách quen hoặc khi có khiếu nại. |
| Nguồn hàng | Bia và nước ngọt từ đại lý, giao 2–3 lần/tuần. Hải sản, thịt, rau từ chợ đầu mối và mối quen, giao hằng ngày buổi sáng. |
| Không có | Giao hàng tận nơi, bán qua ứng dụng giao đồ ăn, nhiều chi nhánh. |

## 4. Cơ cấu nhân sự

```mermaid
flowchart TD
    CQ["Chủ quán"] --> QL["Quản lý ca (2)"]
    CQ --> TK["Thủ kho kiêm mua hàng (1)"]
    QL --> TN["Thu ngân (3)"]
    QL --> PV["Phục vụ (8)"]
    QL --> BT["Bếp trưởng (1)"]
    QL --> PC["Pha chế quầy bar (2)"]
    QL --> BV["Bảo vệ kiêm giữ xe (2)"]
    BT --> PB["Phụ bếp (3)"]
```

| Vị trí | Số người | Ca | Báo cáo cho |
| --- | ---: | --- | --- |
| Chủ quán | 1 | Theo nhu cầu, thường có mặt buổi tối | — |
| Quản lý ca | 2 | Mỗi người phụ trách một ca, xoay ca theo tuần | Chủ quán |
| Thu ngân | 3 | Ca A 1 người. Ca B 2 người: một phụ trách bàn, một phụ trách thanh toán | Quản lý ca |
| Phục vụ | 8 | Định biên ca A 3 người, ca B 5 người (thứ Sáu–Chủ nhật 7 người). 8 phục vụ chính thức xoay ca, mỗi người nghỉ 1 ngày/tuần; chỗ trống được bù bằng phục vụ bán thời gian | Quản lý ca |
| Bếp trưởng | 1 | 14:00–23:30 | Quản lý ca, chủ quán về thực đơn |
| Phụ bếp | 3 | Ca A 1 người, ca B 2 người. Buổi trưa chỉ bán thực đơn rút gọn (mục 6) | Bếp trưởng |
| Pha chế quầy bar | 2 | Ca A, ca B | Quản lý ca |
| Thủ kho kiêm mua hàng | 1 | 07:00–15:00 | Chủ quán |
| Bảo vệ kiêm giữ xe | 2 | Ca A, ca B | Quản lý ca |
| **Tổng** | **23** | | |

Ca làm việc: ca A 10:00–16:00, ca B 16:00–24:00. Hai vị trí có giờ riêng được khai báo thành ca theo vị trí: ca kho 07:00–15:00 (thủ kho) và ca bếp trưởng 14:00–23:30. Sau 24:00, những người quản lý ca B giữ lại đóng quán (thanh toán bàn cuối, chốt ca, kiểm kê, hủy hàng tươi) làm tiếp đến khi xong việc và tính làm thêm (QT-NV-04). Phục vụ và phụ bếp làm bán thời gian có thể đăng ký ca lẻ. Nhân viên bán thời gian (chủ yếu sinh viên, đăng ký theo tuần) bù chỗ trống khi nhân viên chính thức nghỉ và tăng phục vụ ca B cuối tuần; họ không tính vào 23 nhân viên chính thức ở bảng trên.

**Ngày nghỉ tuần.** Mỗi nhân viên nghỉ 1 ngày/tuần. 23 người chỉ vừa đủ kín ca, nên ngày nghỉ của mỗi vị trí phải có người làm thay *(giả định, cần hỏi lại chủ quán)*:

| Người nghỉ | Ai làm thay |
| --- | --- |
| Quản lý ca | Chủ quán đứng ca đó |
| Thu ngân, pha chế, phục vụ, phụ bếp, bảo vệ | Nhân viên bán thời gian đã quen việc của đúng vị trí đó, xếp vào lịch tuần như người chính thức |
| Bếp trưởng | Phụ bếp cứng tay nhất cầm bếp theo định mức có sẵn, chủ quán giao quyền Bếp trưởng cho ngày đó. Nghỉ ngày thường, không nghỉ thứ Sáu–Chủ nhật |
| Thủ kho | Chủ quán hoặc quản lý ca A nhận hàng tươi, giữ phiếu giao để thủ kho ghi sổ hôm sau. Nghỉ ngày thường, vì chủ nhật kiểm kê cuối tuần |

Người báo nghỉ đột xuất trong ngày thì quản lý ca gọi người thay theo cùng bảng này (QT-NV-05).

## 5. Các vị trí và nhiệm vụ

| Vị trí | Nhiệm vụ chính | Nghiệp vụ liên quan |
| --- | --- | --- |
| Chủ quán | Quyết định thực đơn, giá bán, chương trình khuyến mại, phụ thu. Duyệt lịch ca tuần, chênh lệch kiểm kê lớn. Xem doanh thu, tồn kho, thất thoát. Cấp và khóa tài khoản. | 02, 03, 04 |
| Quản lý ca | Điều phối nhân viên trong ca, xử lý khiếu nại. Nhận đặt và xếp phòng VIP. Duyệt hủy món sau chế biến, giảm giá ngoài chương trình, hoàn tiền. Lập lịch ca, sửa chấm công có lý do. Nhận bàn giao chốt ca, chốt báo cáo ngày. | 01, 03, 04 |
| Thu ngân | Nhận đặt bàn qua điện thoại/Zalo. Lập hóa đơn, áp giảm giá theo chương trình và phụ thu, thu tiền, in hóa đơn. Chốt ca tiền. | 01, 03 |
| Phục vụ | Đón khách, xếp bàn, ghi món, chuyển phiếu cho bếp và bar, bưng món, thêm món, xử lý trả lại đồ uống. Báo thu ngân khi khách gọi thanh toán, dọn bàn. | 01 |
| Bếp trưởng | Chế biến, kiểm soát chất lượng, lập định mức nguyên liệu cho món để chủ quán duyệt. Báo hết món, đề nghị nhập nguyên liệu. | 01, 02 |
| Phụ bếp | Sơ chế, chế biến theo phiếu, rửa dụng cụ. | 01 |
| Pha chế quầy bar | Lấy bia, rượu, nước ngọt, đá theo phiếu. Theo dõi bia trong tủ mát quầy, nhận lại chai khách trả. | 01, 02 |
| Thủ kho kiêm mua hàng | Đặt hàng nhà cung cấp, nhận hàng, nhập kho, xuất hủy, kiểm kê cuối ngày và cuối tuần. | 02 |
| Bảo vệ kiêm giữ xe | Giữ xe, hướng dẫn khách, hỗ trợ ghép bàn ngoài sân. | — (ngoài phạm vi hệ thống) |

## 6. Một ngày vận hành điển hình (hiện trạng)

| Thời điểm | Hoạt động | Người thực hiện |
| --- | --- | --- |
| 07:00–09:30 | Nhận hàng tươi từ nhà cung cấp theo danh sách bếp trưởng dặn từ tối trước, cân, xem chất lượng, ghi Excel kho. Để sẵn nguyên liệu theo phiếu lĩnh, phụ bếp ca A lấy khi vào ca lúc 10:00. | Thủ kho |
| 09:45 | Nhân viên ca A ký sổ chấm công. Quản lý ca ghi sơ đồ bàn đặt trước lên bảng trắng. | Ca A |
| 10:00–15:59 | Phục vụ khách trưa, chủ yếu khách lẻ và khách văn phòng. Trước 14:00 bếp trưởng chưa vào ca, một phụ bếp nấu, nên chỉ bán thực đơn rút gọn: các món nhanh, đã sơ chế sẵn *(giả định)*. Từ 14:00 bếp trưởng vào ca thì bán đủ thực đơn. | Ca A |
| 15:45–16:15 | Giao ca: thu ngân ca A đếm tiền, ghi sổ bàn giao. Bàn còn khách được chuyển phiếu cho ca B. | Thu ngân, quản lý ca |
| 16:00–24:00 | Ca chính. Cao điểm 18:00–21:30, nhiều thao tác chuyển bàn, ghép bàn, thêm món. | Ca B |
| 23:30 | Bếp ngừng nhận món mới. Bếp trưởng xem hàng còn lại, nhắn thủ kho danh sách hàng cần cho sáng hôm sau. | Bếp |
| 24:00–00:45 | Thanh toán các bàn cuối, chốt ca, đếm tiền. Pha chế và thủ kho (sáng hôm sau) đếm bia tồn. | Thu ngân, quản lý ca |
| Sáng hôm sau | Chủ quán xem sổ doanh thu và tin nhắn báo cáo của quản lý ca. | Chủ quán |

## 7. Công cụ đang dùng

| Công cụ | Dùng cho | Vấn đề |
| --- | --- | --- |
| Phiếu order giấy ba liên | Gọi món: liên 1 cho bếp hoặc bar, liên 2 phục vụ giữ, liên 3 cho thu ngân | Thất lạc liên, ghi sai số bàn, chữ khó đọc, phiếu thêm món không ghim chung phiếu gốc |
| Bảng trắng sơ đồ bàn | Trạng thái bàn, bàn đặt trước | Không cập nhật kịp giờ cao điểm |
| Máy tính tiền đơn giản | Nhập món, in hóa đơn | Thu ngân nhập lại từ phiếu giấy, không liên kết kho |
| Excel kho | Nhập, xuất, tồn | Cập nhật cuối ngày, không biết thời điểm lệch |
| Sổ chấm công | Ký giờ vào và ra | Dễ ghi bù, ghi hộ |
| Zalo, điện thoại | Đặt bàn, nhận báo hàng từ nhà cung cấp, báo cáo cho chủ quán | Thông tin phân tán, khó tra lại |

## 8. Vấn đề tổng hợp và mong muốn của chủ quán

| Vấn đề | Ảnh hưởng | Mong muốn |
| --- | --- | --- |
| Order giấy thất lạc, sai bàn | Khách phàn nàn, thu thiếu tiền | Order điện tử theo bàn, bếp và bar nhận ngay |
| Hủy món, giảm giá không kiểm soát | Thất thoát không phát hiện được | Mọi hủy và giảm giá có người duyệt, có báo cáo |
| Kho lệch | Mất bia, mồi, không biết do đâu | Trừ kho theo bán, kiểm kê hằng ngày đồ uống và hàng giá trị cao |
| Doanh thu cộng tay | Báo cáo chậm, sai | Báo cáo tự động theo ngày kinh doanh, theo ca |
| Chấm công giấy | Tranh chấp giờ công | Chấm công có giờ hệ thống, sửa phải có lý do |

**Câu hỏi xác minh khi phỏng vấn chủ quán**

- Quán có chia ca cố định hay linh hoạt theo lượng khách? Bao nhiêu nhân viên làm bán thời gian?
- Chủ quán ủy quyền những việc gì cho quản lý ca, đến mức tiền nào?
- Ngày nghỉ tuần của quản lý ca, thu ngân, pha chế, bếp trưởng, thủ kho thì ai làm thay?
- Buổi trưa, khi bếp trưởng chưa vào ca, quán bán những món nào? Ai nấu?
- Có kế hoạch mở thêm chi nhánh, bán mang về hoặc giao hàng trong 1–2 năm tới không?
- Quán đang thực hiện nghĩa vụ hóa đơn, thuế theo hình thức nào? Có cần in hóa đơn theo mẫu quy định không?
