# 01. Quản lý bàn và gọi món

> Hiện trạng mô phỏng tại Quán nhậu Sông Quê (tên giả định) theo kịch bản ở [README §1](README.md#1-thông-tin-khảo-sát). Mục 3 mô tả cách quán đang làm trong kịch bản. Mục 4 là quy trình thiết kế lại cho hệ thống mới. Cột **Loại** ở mục 8 ghi `Hiện trạng` khi quán đang làm như vậy, `Hiện trạng có bổ sung` khi quán đang làm và hệ thống mới thêm kiểm tra, lưu vết hoặc tự động hóa, `Đề xuất` khi quy tắc chỉ có ở hệ thống mới. Con số đánh dấu *(giả định)* trong một quy tắc là giá trị nhóm đặt cho kịch bản, chưa xác minh với chủ quán; câu hỏi tương ứng nằm ở mục "Câu hỏi xác minh" của nghiệp vụ đó. Quy ước này áp dụng cho cả NV02–NV04. Phụ trách: TV1.

## 1. Mục đích nghiệp vụ

Quản lý chỗ ngồi của khách từ khi khách đến hoặc đặt trước cho tới khi rời đi, và ghi nhận chính xác các món khách gọi trong lượt ngồi đó. Order của bàn là căn cứ duy nhất để bếp và quầy bar chế biến, để thu ngân lập hóa đơn (NV03) và để kho trừ nguyên liệu (NV02).

Trong hệ thống mới, nghiệp vụ được thiết kế lại theo bốn ý chính:

1. **Đăng ký bàn tại quầy thu ngân, mỗi loại bàn có một người xếp.** Khách đăng ký tại quầy (hoặc đặt trước qua điện thoại). Bàn thường (tầng 1 và sân) do **thu ngân phụ trách bàn** xếp trực tiếp trên hệ thống từ danh sách bàn còn trống. Phòng VIP (phòng riêng tầng 2) do **quản lý ca** xếp. Trong ca B có hai thu ngân: một người chỉ lo đặt và xếp bàn, một người chỉ lo thanh toán, nên không có chuyện hai thu ngân cùng chọn một bàn.
2. **Phục vụ gọi món trên app.** Phục vụ nhập món trực tiếp trên app (điện thoại hoặc máy tính bảng). Hệ thống kiểm tra tồn kho có đủ cho số lượng gọi không trước khi nhận món.
3. **Món đã gọi lên thẳng màn hình bếp và bar.** Mỗi món có hạn ra món, bếp theo dõi thời gian để khách không phải chờ quá lâu.
4. **Đặt phòng VIP kèm yêu cầu decor.** Khi đặt phòng VIP cho tiệc (sinh nhật, liên hoan, sự kiện công ty), khách có thể chọn gói decor. Quản lý ca ghi yêu cầu decor ngay trên đặt phòng, hệ thống tạo việc chuẩn bị, tính phí decor và tiền cọc để phòng được trang trí đúng yêu cầu trước giờ khách đến.

## 2. Đối tượng tham gia

Bảng dưới mô tả công việc của từng đối tượng trong hệ thống mới *(đề xuất)*. Cách các đối tượng đang làm theo hiện trạng nằm ở mục 3.

| Đối tượng | Công việc trong hệ thống mới |
| --- | --- |
| Khách hàng | Đăng ký bàn tại quầy thu ngân hoặc đặt trước, gọi món qua phục vụ, yêu cầu đổi chỗ. Khi đặt phòng VIP có thể nêu yêu cầu decor và đặt cọc. Khách có tài khoản có thể tự gửi yêu cầu đặt bàn và gọi món qua mã QR tại bàn (NV05). |
| Thu ngân phụ trách bàn | Nhận đăng ký và đặt bàn thường, xem số bàn trống, xếp bàn cho khách trên hệ thống, chuyển, gộp và tách bàn theo yêu cầu. Ca A vắng khách nên một thu ngân kiêm cả việc thanh toán. |
| Thu ngân thanh toán | Chỉ lập hóa đơn và thu tiền (NV03), gồm cả thu tiền cọc decor phòng VIP. Không xếp bàn. Khi khách hỏi bàn thì chuyển sang thu ngân phụ trách bàn. |
| Phục vụ | Dẫn khách tới bàn đã xếp, gọi món và thêm món trên app, nhận thông báo món xong để bưng ra, đề nghị hủy món, báo khách gọi thanh toán, dọn bàn. Trang trí phòng VIP theo việc decor được quản lý ca giao. |
| Bếp và quầy bar | Nhận món trên màn hình bếp hoặc bar, cập nhật trạng thái, ra món trong hạn, báo hết món. |
| Quản lý ca | Nhận đặt và xếp phòng VIP (P01–P04) kèm yêu cầu decor, giao việc trang trí và kiểm tra phòng trước giờ khách đến, theo dõi bàn và món quá hạn, điều phối bếp giờ cao điểm, duyệt hủy món đã chế biến, xử lý khiếu nại. |

## 3. Quy trình nghiệp vụ hiện tại

### 3.1. Đặt bàn và xếp bàn

| Bước | Ai, ở đâu và khi nào | Công việc và cách thực hiện | Kết quả |
| --- | --- | --- | --- |
| 1. Đặt trước | Thu ngân, qua điện thoại hoặc Zalo | Hỏi tên, số điện thoại, số khách, giờ đến. Ghi sổ đặt bàn. Quản lý ca chép lên bảng trắng trước ca. | Bàn được giữ. |
| 2. Khách đến | Phục vụ đứng ở cửa | Nhìn bảng trắng và nhìn quanh quán để tìm bàn trống, tự xếp khách vào bàn. | Khách ngồi bàn. Thu ngân không biết bàn nào vừa có khách. |

### 3.2. Gọi món

| Bước | Ai, ở đâu và khi nào | Công việc và cách thực hiện | Kết quả |
| --- | --- | --- | --- |
| 1. Ghi món | Phục vụ tại bàn | Ghi món, số lượng, ghi chú lên phiếu order giấy ba liên. | Phiếu order. |
| 2. Chuyển phiếu | Phục vụ | Liên 1 cắm vào giá phiếu ở bếp hoặc đưa ra bar, liên 3 kẹp tại quầy thu ngân. | Bếp và bar có phiếu. |
| 3. Chế biến | Bếp, bar | Làm theo thứ tự cắm phiếu. Khi hết nguyên liệu, bếp báo miệng cho phục vụ, phục vụ quay lại bàn xin khách đổi món. | Món ra hoặc báo hết. |
| 4. Thêm món, hủy món | Phục vụ | Viết phiếu thêm. Hủy thì gạch phiếu, báo bếp. Hủy món đã làm do quản lý ca quyết định miệng. | Phiếu rời rạc. |

```mermaid
flowchart LR
    A["Khách đến"] --> B["Phục vụ tự tìm bàn trống"]
    B --> C["Ghi phiếu giấy ba liên"]
    C --> D["Cắm phiếu ở bếp / bar"]
    D --> E{"Còn nguyên liệu?"}
    E -- "Hết, báo miệng" --> F["Quay lại bàn xin đổi món"]
    E -- "Còn" --> G["Chế biến theo thứ tự phiếu"]
    G --> H["Khách chờ, không ai biết đã chờ bao lâu"]
```

### 3.3. Yêu cầu decor phòng VIP

| Bước | Ai, ở đâu và khi nào | Công việc và cách thực hiện | Kết quả |
| --- | --- | --- | --- |
| 1. Nhận yêu cầu | Quản lý ca hoặc chủ quán, qua điện thoại hoặc Zalo khi khách đặt phòng | Khách nói dịp tiệc, số khách và muốn trang trí gì (bóng bay, chữ tên, hoa, màu chủ đạo). Quản lý ghi vào sổ đặt bàn hoặc nhớ trong tin nhắn Zalo. | Ghi chú decor rời rạc. |
| 2. Báo giá, nhận cọc | Quản lý ca | Báo giá miệng theo kinh nghiệm. Có khách chuyển khoản cọc vào tài khoản chủ quán, có khách không cọc. | Không có phiếu cọc. |
| 3. Chuẩn bị | Quản lý ca nhờ phục vụ rảnh tay, chiều ngày tiệc | Mua thêm bóng bay, nến nếu thiếu, trang trí theo trí nhớ hoặc theo tin nhắn. | Phòng được trang trí. |
| 4. Tính tiền | Thu ngân khi khách thanh toán | Quản lý ca dặn miệng số tiền decor, thu ngân cộng tay vào hóa đơn và trừ cọc nếu nhớ. | Hóa đơn tiệc. |

### 3.4. Hạn chế của quy trình hiện tại

| # | Hạn chế | Hậu quả |
| ---: | --- | --- |
| H1 | Xếp bàn do phục vụ tự nhìn bảng trắng, không có nơi nắm số bàn trống | Khách đứng chờ trong khi vẫn có bàn trống. Hai phục vụ xếp hai nhóm khách vào cùng một bàn. Bàn đặt trước bị xếp cho khách vãng lai. |
| H2 | Gọi món trên phiếu giấy, không biết tồn kho | Phiếu thất lạc, ghi sai bàn. Nhận món đã hết nguyên liệu rồi mới báo khách, khách đã chờ mà vẫn phải đổi món. |
| H3 | Bếp làm theo phiếu cắm, không theo dõi thời gian | Món lên chậm, phiếu bị kẹp sót, không biết bàn nào đã chờ quá lâu. Khách phải nhắc nhiều lần. |
| H4 | Yêu cầu decor phòng VIP ghi tay hoặc nằm trong tin nhắn, không có giá và cọc rõ ràng | Phòng trang trí sai chữ, sai màu hoặc chưa xong khi khách đến. Quên cộng phí decor hoặc quên trừ cọc khi tính tiền. Khách hủy sát giờ thì quán mất tiền vật tư. |

**Câu hỏi xác minh khi phỏng vấn quản lý ca, thu ngân và bếp trưởng**

- Giờ cao điểm thu ngân có đủ thời gian vừa xếp bàn vừa tính tiền không? Có cần một nhân viên đón khách đứng cạnh quầy không?
- Thời gian chế biến chuẩn của từng món là bao lâu? Khách thường chấp nhận chờ tối đa bao lâu?
- Món nào cần ra trước (đồ uống, khai vị) và món nào ra sau (lẩu, nướng)?
- Quán có sẵn sàng trang bị điện thoại hoặc máy tính bảng cho phục vụ và màn hình cho bếp, bar không?
- Quán đang nhận những kiểu decor nào cho phòng VIP? Có muốn chuẩn hóa thành gói có giá cố định không? Hạng mục nào phải đặt ngoài (in backdrop, hoa tươi) và cần báo trước bao lâu?
- Có thu cọc decor không, bao nhiêu phần trăm? Khách hủy sát giờ thì xử lý cọc thế nào?
- Khách đặt phòng VIP đã cọc mà đến muộn thì quán giữ phòng bao lâu trước khi coi là không đến?
- Ai trang trí phòng, mất bao lâu, phải xong trước giờ khách đến bao nhiêu phút?
- Khi mất mạng, mất điện hoặc hỏng máy tại quầy, app phục vụ hay màn hình bếp, quán có quay lại phiếu giấy không? Ai nhập bù lên hệ thống sau khi có lại, và giờ gọi món ghi theo giờ nào?
- Khách bỏ về không trả tiền (bàn đang phục vụ hoặc đang chờ thanh toán) thì bàn và order xử lý thế nào, ai xác nhận?

## 4. Quy trình thiết kế lại cho hệ thống mới *(đề xuất)*

### 4.1. Đăng ký và xếp bàn tại thu ngân

| Bước | Ai | Công việc trên hệ thống | Kết quả |
| --- | --- | --- | --- |
| 1. Tiếp nhận | Thu ngân phụ trách bàn tại quầy (khách đến trực tiếp) hoặc qua điện thoại (đặt trước) | Nhập số khách, khu vực mong muốn. Đặt trước thì nhập thêm tên, số điện thoại, giờ đến. Nếu khách muốn **phòng VIP**, thu ngân chuyển yêu cầu cho quản lý ca trên hệ thống (xem bước 3b). | Yêu cầu đăng ký bàn. |
| 2. Xem bàn trống | Hệ thống | Hiện sơ đồ bàn theo khu vực và **số lượng bàn còn trống**, lọc những bàn đủ chỗ cho số khách. Bàn đã có đặt trước trong 60 phút tới được đánh dấu để tránh xếp nhầm. | Danh sách bàn phù hợp. |
| 3a. Xếp bàn thường | Thu ngân phụ trách bàn | Chọn bàn trong khu tầng 1 hoặc sân (hoặc ghép hai bàn liền kề khi đông khách). Hệ thống đổi trạng thái bàn ngay. | Bàn `Đang phục vụ` (khách vào luôn) hoặc `Đã đặt` (đặt trước). |
| 3b. Xếp phòng VIP | Quản lý ca | Xem các phòng P01–P04 còn trống, xếp phòng, báo khách mức phụ thu phòng riêng (NV03). | Phòng `Đang phục vụ` hoặc `Đã đặt`. |
| 4. Báo phục vụ | Hệ thống | Gửi thông báo lên app của phục vụ phụ trách khu vực: bàn, số khách. Phục vụ dẫn khách tới bàn. | Khách ngồi đúng bàn đã xếp. |
| 5. Hết chỗ | Thu ngân | Nếu không còn bàn phù hợp, ghi khách vào danh sách chờ, hệ thống báo khi có bàn chuyển `Trống`. | Danh sách chờ. |

Chuyển, gộp và tách bàn cũng do người xếp loại bàn đó làm trên hệ thống khi phục vụ báo yêu cầu của khách: thu ngân phụ trách bàn với bàn thường, quản lý ca khi có phòng VIP. Như vậy sơ đồ bàn luôn đúng và mỗi bàn chỉ có một người được quyền xếp.

**Vì sao không xảy ra hai người cùng chọn một bàn.** Quyền xếp bàn được chia theo người và theo loại bàn, không chia theo máy:

| Ca | Bàn thường (B, S) | Phòng VIP (P) | Thanh toán |
| --- | --- | --- | --- |
| Ca A 10:00–16:00 | Thu ngân ca A | Quản lý ca | Thu ngân ca A (kiêm, vì chỉ có một người) |
| Ca B 16:00–24:00 | Thu ngân phụ trách bàn | Quản lý ca | Thu ngân thanh toán |

Mỗi bàn chỉ có đúng một người được xếp trong ca, nên hai người không thể chọn cùng một bàn. Hệ thống vẫn kiểm tra trạng thái bàn ngay lúc lưu như một lớp chặn cuối, ví dụ khi quản lý ca phải tạm đứng quầy thay.

### 4.2. Gọi món trên app và kiểm tra tồn kho

| Bước | Ai | Công việc trên hệ thống | Kết quả |
| --- | --- | --- | --- |
| 1. Chọn bàn | Phục vụ trên app | App hiện các bàn thuộc khu vực của mình; gọi món được ở bàn `Đang phục vụ` hoặc `Chờ thanh toán`. Gọi thêm khi bàn `Chờ thanh toán` thì hóa đơn tạm bị hủy (QT-BG-07). | Order của bàn. |
| 2. Chọn món | Phục vụ | Chọn món theo nhóm hoặc tìm theo tên, nhập số lượng và ghi chú. Bên cạnh mỗi món, app hiện **số phần còn có thể bán** tính từ tồn kho khả dụng và định mức. Món không còn đủ nguyên liệu hiện màu xám, không chọn được. | Danh sách món chờ gửi. |
| 3. Kiểm tra tồn | Hệ thống, khi phục vụ bấm gửi | Với mỗi dòng: tồn khả dụng của từng nguyên liệu phải ≥ số lượng × định mức. Nếu đủ, hệ thống **giữ tồn** cho dòng đó. Nếu không đủ, dòng bị chặn kèm số phần còn lại để phục vụ tư vấn khách giảm số lượng hoặc đổi món ngay tại bàn. | Dòng được nhận hoặc bị chặn có lý do. |
| 4. Gửi bếp và bar | Hệ thống | Các dòng được nhận **lên thẳng màn hình bếp** (món ăn) hoặc **bar** (đồ uống) cùng giờ gọi và hạn ra món. Không còn phiếu giấy. | Phiếu chế biến điện tử. |
| 5. Thêm món | Phục vụ | Lặp lại bước 2–4 trên cùng order. Món thêm nối vào order của bàn, không tách phiếu. | Order đầy đủ. |

### 4.3. Bếp quản lý thời gian ra món

| Bước | Ai | Công việc trên hệ thống | Kết quả |
| --- | --- | --- | --- |
| 1. Nhận món | Bếp, bar | Màn hình xếp món theo thứ tự giờ gọi. Mỗi dòng hiện bàn, món, số lượng, ghi chú, **hạn ra món** = giờ gọi + thời gian chế biến chuẩn của món (NV02) và thời gian còn lại. | Hàng đợi chế biến. |
| 2. Chế biến | Bếp, bar | Bấm `Đang làm` khi bắt đầu, `Đã xong` khi món ra cửa lấy món. | Trạng thái dòng cập nhật. |
| 3. Cảnh báo | Hệ thống | Dòng chuyển **vàng** khi đã dùng 80% thời gian chuẩn, **đỏ** khi quá hạn. Dòng đỏ hiện trên màn hình của quản lý ca để điều phối thêm người. | Món chậm được phát hiện ngay. |
| 4. Bưng món | Phục vụ | App báo "món đã xong" kèm số bàn, phục vụ mang ra và xác nhận `Đã phục vụ`. | Thời gian ra món được lưu cho báo cáo (NV04). |
| 5. Hết nguyên liệu bất thường | Bếp | Nếu thực tế hết sớm hơn sổ sách (hỏng, rơi vỡ), bếp bấm `Báo hết` để chuyển món sang `Tạm ngưng`. Hệ thống báo phục vụ từng khu các bàn đang chờ món đó; phục vụ hỏi khách để đổi món hoặc hủy. Thủ kho xử lý chênh lệch ở NV02. | Món không nhận thêm, bàn đang chờ được báo ngay. |

```mermaid
flowchart LR
    K["Khách đến quầy thu ngân"] --> TN["Thu ngân xem số bàn trống, xếp bàn"]
    TN --> PV["App báo phục vụ, dẫn khách tới bàn"]
    PV --> GM["Phục vụ gọi món trên app"]
    GM --> KT{"Tồn kho đủ?"}
    KT -- "Không" --> DM["Chặn dòng, báo số phần còn lại, khách đổi món"]
    DM --> GM
    KT -- "Đủ, giữ tồn" --> BEP["Lên thẳng màn hình bếp / bar kèm hạn ra món"]
    BEP --> CB["Bếp làm, cảnh báo vàng / đỏ nếu sắp trễ"]
    CB --> XONG["Báo phục vụ, bưng món"]
    XONG --> TT["Khách gọi thanh toán, chuyển NV03"]
```

### 4.4. Đặt phòng VIP kèm yêu cầu decor

Decor chỉ áp dụng cho phòng VIP P01–P04 và chỉ khi đặt trước. Quán chuẩn hóa thành các gói có giá niêm yết do chủ quán ban hành (giá mô phỏng):

| Gói | Nội dung chính | Giá (đồng) | Đặt trước tối thiểu |
| --- | --- | ---: | --- |
| Cơ bản | Bóng bay theo màu chủ đạo, khăn trải bàn màu, nến bàn | 300.000 | 4 giờ |
| Sinh nhật | Gói cơ bản, cổng bóng, bộ chữ dán tên theo yêu cầu, bánh kem do khách mang tới được bảo quản và mang ra theo giờ hẹn | 800.000 | 24 giờ |
| Sự kiện | Backdrop in chữ hoặc logo theo yêu cầu, hoa tươi trên bàn, loa và màn chiếu | 1.500.000 | 48 giờ |

Phụ kiện thêm ngoài gói (bóng số, hoa thêm, chữ thêm) lấy giá từ bảng giá phụ kiện. Yêu cầu không có trong bảng giá phải được chủ quán báo giá và duyệt.

| Bước | Ai | Công việc trên hệ thống | Kết quả |
| --- | --- | --- | --- |
| 1. Nhận yêu cầu | Quản lý ca (thu ngân phụ trách bàn chuyển yêu cầu phòng VIP sang) | Trên đặt phòng VIP, ghi **yêu cầu decor**: dịp tiệc, gói, phụ kiện thêm, chữ hoặc tên cần thể hiện, màu chủ đạo, ghi chú (bánh kem, nhạc), giờ phải xong. Hệ thống kiểm tra thời gian đặt trước tối thiểu của gói (QT-BG-10). | Yêu cầu decor `Chờ cọc`. |
| 2. Báo giá và cọc | Hệ thống tính, thu ngân thanh toán thu | Phí decor = giá gói + phụ kiện. Tiền cọc = 50% phí decor. Thu ngân thanh toán lập phiếu thu cọc (NV03). Chưa có cọc thì phòng chỉ giữ tới hạn cọc: 24 giờ sau khi đặt hoặc giờ bắt đầu chuẩn bị decor, mốc nào đến trước (QT-BG-11). | Yêu cầu `Đã xác nhận`, phòng `Đã đặt`. |
| 3. Giao việc | Hệ thống, quản lý ca | Ngày tiệc, hệ thống tạo **việc decor** cho ca có giờ tiệc: danh sách hạng mục, giờ bắt đầu = giờ phải xong − thời gian chuẩn bị của gói. Quản lý ca giao cho phục vụ; vật tư tiêu hao (bóng bay, nến, băng dính) xuất kho theo danh mục vật tư của gói (NV02, QT-KH-12). | Việc decor `Đang làm`. |
| 4. Kiểm tra | Quản lý ca | Đối chiếu từng hạng mục trong danh sách, chụp ảnh phòng, xác nhận `Hoàn tất` chậm nhất 30 phút trước giờ khách đến. Quá giờ chưa hoàn tất thì hệ thống báo đỏ cho quản lý ca (QT-BG-12). | Phòng sẵn sàng đón khách. |
| 5. Tính tiền | Thu ngân thanh toán | Hóa đơn của phòng tự có dòng **Phí decor** và dòng **Trừ tiền cọc** (QT-HD-09). | Không quên phí, không quên cọc. |

Khách đổi yêu cầu decor sau khi đã xác nhận: quản lý ca sửa trên hệ thống nếu còn trước giờ bắt đầu chuẩn bị, hệ thống tính lại phí và lưu lịch sử thay đổi. Khách hủy: hoàn cọc theo QT-BG-11.

### 4.5. Thiết kế mới giải quyết các hạn chế như thế nào

| Hạn chế | Cách hệ thống mới giải quyết |
| --- | --- |
| H1. Xếp bàn không có đầu mối, không biết số bàn trống | Mỗi loại bàn có đúng một người xếp trong ca (thu ngân phụ trách bàn với bàn thường, quản lý ca với phòng VIP), nhìn số bàn trống theo thời gian thực, nên không xếp trùng (QT-BG-01). Bàn sắp có khách đặt được cảnh báo (QT-BG-02). |
| H2. Phiếu giấy thất lạc, nhận món đã hết nguyên liệu | Order điện tử gắn với bàn, không thất lạc, không sai bàn. Tồn kho được kiểm tra **trước khi** nhận món, món không đủ nguyên liệu bị chặn ngay tại bàn (QT-BG-03). |
| H3. Bếp không theo dõi thời gian, khách chờ lâu | Món lên thẳng màn hình bếp với hạn ra món, cảnh báo vàng và đỏ, quản lý ca thấy món trễ để điều phối (QT-BG-09). |
| H4. Yêu cầu decor phòng VIP ghi tay, giá và cọc không rõ | Yêu cầu decor gắn với đặt phòng, theo gói có giá niêm yết, có phiếu cọc, có việc chuẩn bị và kiểm tra theo danh sách hạng mục trước giờ khách đến. Phí decor và tiền cọc tự vào hóa đơn (QT-BG-10 đến QT-BG-12, QT-HD-09). |

## 5. Dữ liệu đầu vào

| Nhóm dữ liệu | Trường cần khảo sát | Nguồn |
| --- | --- | --- |
| Danh mục bàn | Mã bàn, khu vực, số chỗ tiêu chuẩn, bàn liền kề ghép được, phục vụ phụ trách khu vực theo ca | Quản lý (F1.0), NV04 |
| Đăng ký, đặt bàn | Số khách, khu vực, tên và số điện thoại (đặt trước), giờ hẹn, bàn được xếp, thu ngân xếp | Khách qua thu ngân |
| Gói decor và bảng giá phụ kiện | Mã gói, nội dung, giá, thời gian đặt trước tối thiểu, thời gian chuẩn bị, danh mục vật tư tiêu hao | Chủ quán ban hành |
| Yêu cầu decor | Đặt phòng, dịp tiệc, gói, phụ kiện, chữ hoặc tên, màu chủ đạo, ghi chú, giờ phải xong, phí, tiền cọc, trạng thái | Khách qua quản lý ca |
| Thực đơn đang bán | Mã món, nhóm, nơi chế biến, giá hiện hành, thời gian chế biến chuẩn, trạng thái | NV02, chỉ đọc |
| Định mức và tồn khả dụng | Nguyên liệu của món, lượng dùng, tồn sổ sách, lượng đang giữ | NV02, chỉ đọc |
| Gọi món | Bàn, món, số lượng, ghi chú, giờ gọi, phục vụ gọi | Phục vụ trên app |
| Trạng thái chế biến | Dòng order, `Chờ làm`/`Đang làm`/`Đã xong`/`Đã phục vụ`, giờ từng mốc | Bếp, bar, phục vụ |
| Ca làm việc | Nhân viên đang trong ca và đã chấm công vào, vai trong ca của thu ngân (phụ trách bàn, thanh toán), khu vực phụ trách của phục vụ (QT-NV-06) | NV04, chỉ đọc |

## 6. Dữ liệu đầu ra

| Đầu ra | Nội dung chính | Nơi sử dụng |
| --- | --- | --- |
| Sơ đồ bàn và số bàn trống | Theo khu vực: trạng thái, số khách, giờ vào, phục vụ, tạm tính; tổng số bàn trống theo số chỗ | Thu ngân, phục vụ, quản lý ca |
| Danh sách đặt bàn và danh sách chờ | Theo ngày và khung giờ | Thu ngân |
| Lịch decor phòng VIP | Theo ngày: phòng, giờ khách đến, gói, giờ bắt đầu chuẩn bị, người được giao, trạng thái, ảnh xác nhận | Quản lý ca, phục vụ |
| Phí decor và tiền cọc của đặt phòng | Phí decor, tiền cọc đã thu, phiếu thu cọc | Thu ngân thanh toán (NV03) |
| Order của bàn | Các dòng món, số lượng, giá, trạng thái, dòng đã hủy kèm lý do | Thu ngân (NV03), kho (NV02) |
| Màn hình bếp và bar | Hàng đợi theo giờ gọi, hạn ra món, cảnh báo vàng và đỏ | Bếp, bar, quản lý ca |
| Nhật ký gọi món bị chặn | Món, số lượng gọi, số phần còn lại, thời điểm | Thủ kho đặt hàng, chủ quán (NV04) |
| Thời gian ra món | Theo dòng: giờ gọi, giờ xong, giờ phục vụ, đúng hay trễ hạn | Báo cáo (NV04) |
| Nhật ký hủy món | Món, số lượng, giai đoạn hủy, lý do, người đề nghị, người duyệt | Báo cáo thất thoát (NV04) |

## 7. Biểu mẫu và hồ sơ sử dụng

Phụ lục mô phỏng: [Mẫu 01 · Phiếu order và màn hình bếp](forms/mau-01-phieu-order.md), [Mẫu 06 · Đặt phòng VIP và yêu cầu decor](forms/mau-06-dat-phong-vip-decor.md).

| Mã tham chiếu | Biểu mẫu hoặc hồ sơ | Nội dung cần đối chiếu |
| --- | --- | --- |
| BG-01 | Sổ đặt bàn | Cột thông tin khách, giờ hẹn, bàn, cách ghi hủy. |
| BG-02 | Phiếu order ba liên | Số bàn, giờ, món, số lượng, ghi chú, cách ghi phiếu thêm. |
| BG-03 | Sơ đồ bàn trên bảng trắng | Ký hiệu trạng thái bàn. |
| BG-04 | Bảng thời gian chế biến của bếp (nếu có) | Thời gian chuẩn từng món. |
| BG-05 | Ghi chú hoặc tin nhắn yêu cầu decor, ảnh phòng đã trang trí | Hạng mục khách hay yêu cầu, cách báo giá, cách ghi cọc. |

## 8. Quy tắc nghiệp vụ

| Mã | Loại | Quy tắc | Trường hợp cần thử |
| --- | --- | --- | --- |
| QT-BG-01 | Đề xuất | Bàn thường (tầng 1, sân) chỉ do thu ngân được giao vai **phụ trách bàn** trong ca xếp. Phòng VIP (P01–P04) chỉ do quản lý ca xếp. Mỗi ca có đúng một người phụ trách bàn; ca B tách riêng thu ngân phụ trách bàn và thu ngân thanh toán, thu ngân thanh toán không có quyền xếp bàn. Bàn chỉ xếp được khi ở trạng thái `Trống`, hoặc `Đã đặt` cho đúng khách đã đặt. Mỗi bàn có tối đa một order đang mở. | Thu ngân thanh toán ca B thử xếp bàn B05: bị từ chối. Thu ngân phụ trách bàn thử xếp phòng P02: bị từ chối, yêu cầu được chuyển cho quản lý ca. |
| QT-BG-02 | Hiện trạng có bổ sung | Đặt bàn giữ đến giờ hẹn + 15 phút, quá hạn thì chuyển `Không đến` và bàn về `Trống`. Riêng đặt phòng VIP đã có cọc decor được giữ đến giờ hẹn + 60 phút *(giả định)* và không tự nhả: hệ thống báo quản lý ca, quản lý ca liên hệ khách rồi mới xác nhận `Không đến`; cọc xử lý như hủy muộn (QT-BG-11). Không nhận hai đặt bàn cho cùng một bàn trong khung 2 giờ; với phòng VIP có decor, khung chặn trùng tính từ giờ bắt đầu chuẩn bị decor đến giờ hẹn + 2 giờ. Khi xếp khách vãng lai vào bàn có đặt trước trong 60 phút tới, hệ thống cảnh báo thu ngân. | Xếp khách vãng lai vào B09 lúc 18:40 khi B09 đã đặt lúc 19:15. Tiệc P02 hẹn 19:00 đã cọc, 19:20 khách chưa tới: phòng vẫn giữ. Nhận đặt P02 lúc 16:00–18:00 cùng ngày khi decor P02 bắt đầu 17:30: bị chặn. |
| QT-BG-03 | Đề xuất | Chỉ gọi được món `Đang bán`. Khi gửi món, mỗi nguyên liệu phải có tồn khả dụng ≥ số lượng × định mức (QT-KH-06). Đủ thì giữ tồn, không đủ thì chặn dòng và báo số phần còn lại. Khi số phần còn lại về 0, món tự chuyển `Tạm ngưng`. | Mực còn 0,3 kg khả dụng, bàn B05 gọi 2 mực nướng sa tế (định mức 0,3 kg). |
| QT-BG-04 | Hiện trạng có bổ sung | Hủy món: dòng `Chờ làm` thì phục vụ tự hủy, ghi lý do, tồn đang giữ được trả lại. Dòng `Đang làm` hoặc `Đã xong` thì phục vụ đề nghị, quản lý ca duyệt, không tính tiền, nguyên liệu ghi hao hụt theo định mức (NV02). Bếp hoặc bar được báo ngay ở mọi trường hợp *(đề xuất)*: dòng `Chờ làm` bị hủy thì báo bỏ món, dòng `Đang làm` có đề nghị hủy thì báo tạm dừng chờ duyệt, duyệt thì dừng hẳn, từ chối thì làm tiếp. Món đã bưng ra bàn theo QT-BG-14. | Khách hủy ngô chiên bơ khi bếp đã làm xong. |
| QT-BG-05 | Hiện trạng có bổ sung | Người có quyền xếp loại bàn đó (QT-BG-01) chuyển, gộp, tách bàn trên hệ thống. Chuyển giữa bàn thường và phòng VIP cần quản lý ca. Chuyển bàn: bàn đích phải `Trống`, toàn bộ dòng order chuyển sang và giữ giờ gọi gốc, bàn nguồn về `Chờ dọn`. Gộp: hai order thành một, thu ngân chọn một trong hai cách *(đề xuất)*: **Khách dồn sang** thì bàn bị gộp về `Chờ dọn`; **Kê chung hai bàn** thì hai bàn liền kề được kê sát, bàn bị gộp thành bàn ghép của bàn nhận và vẫn `Đang phục vụ`, không xếp khách khác vào được. Màn hình bếp tự đổi số bàn của các món chưa ra. Nếu bàn đã in hóa đơn tạm thì hóa đơn tạm bị hủy (NV03), chỉ sau khi đã kiểm tra bàn đích hợp lệ. Hệ thống báo phục vụ khu cũ, phục vụ khu mới và thu ngân thanh toán *(đề xuất)*. | Chuyển S03 vào B07 khi bếp đang làm gà rang muối của S03. B06 và B05 mỗi bàn 6 khách, kê chung: B06 vẫn `Đang phục vụ`. |
| QT-BG-06 | Hiện trạng | Đồ uống đóng chai chưa mở được trả lại trước khi thanh toán. Số lượng dòng giảm, không cần duyệt, không ghi hao hụt, tồn giữ được trả lại. | Bàn B05 gọi 24 chai, trả 3 chai. |
| QT-BG-07 | Đề xuất | Bàn chuyển `Chờ thanh toán` khi phục vụ yêu cầu thanh toán; nếu order còn món chưa ra thì báo thu ngân kèm tên, lượng và trạng thái nhưng không chặn yêu cầu tính tiền. `Chờ dọn` chỉ khi hóa đơn đã thanh toán đủ (NV03) hoặc order đóng mà không thu tiền theo QT-HD-12; `Trống` khi phục vụ xác nhận dọn xong. Khi bàn `Chờ thanh toán`, gọi thêm món sẽ hủy hóa đơn tạm. | Bàn B05 còn 2 bia đang làm khi phục vụ yêu cầu tính tiền: thu ngân nhận cảnh báo và hỏi lại phục vụ. |
| QT-BG-08 | Đề xuất | Chỉ nhân viên có ca đang hiệu lực và đã chấm công vào mới xếp bàn, gọi món, hủy món (QT-NV-04). Vai phụ trách bàn hoặc thanh toán của thu ngân và khu vực của phục vụ được gán theo lịch ca (QT-NV-06). Phục vụ chỉ gọi món cho bàn thuộc khu vực mình trong ca, trừ khi quản lý ca điều chuyển trên hệ thống. | Phục vụ khu sân gọi món cho bàn B05 trong nhà. |
| QT-BG-09 | Đề xuất | Hạn ra món = giờ gọi + thời gian chế biến chuẩn của món. Màn hình bếp và bar xếp theo giờ gọi. Dòng chuyển vàng khi đã dùng 80% thời gian chuẩn, đỏ khi quá hạn. Dòng đỏ báo lên màn hình quản lý ca. Món ra trễ được ghi nhận cho báo cáo (QT-BC-05). | Gà rang muối chuẩn 20 phút, gọi 18:45, 19:01 chưa xong. |
| QT-BG-10 | Đề xuất | Yêu cầu decor chỉ gắn với đặt trước phòng VIP (P01–P04), không áp dụng cho bàn thường hay khách đến không đặt trước. Giờ đặt phải sớm hơn giờ khách đến ít nhất thời gian đặt trước tối thiểu của gói (Cơ bản 4 giờ, Sinh nhật 24 giờ, Sự kiện 48 giờ). Phụ kiện ngoài bảng giá cần chủ quán duyệt giá trước khi xác nhận. | Khách gọi lúc 15:00 đặt gói Sự kiện cho 19:00 cùng ngày: bị chặn, quản lý ca tư vấn gói Cơ bản. |
| QT-BG-11 | Đề xuất | Tiền cọc decor = 50% phí decor. Hạn cọc là 24 giờ sau khi đặt hoặc giờ bắt đầu chuẩn bị decor, mốc nào đến trước (đặt gói Cơ bản sát giờ thì phải cọc trước khi bắt đầu chuẩn bị); quá hạn chưa cọc thì yêu cầu decor và đặt phòng tự hủy. Khách hủy từ 24 giờ trở lên trước giờ đến (tính cả đúng mốc 24 giờ) được hoàn đủ cọc; hủy muộn hơn, hoặc khách không đến (QT-BG-02), thì quán giữ cọc để bù vật tư và công chuẩn bị. **Quán hủy** (hỏng phòng, mất điện, trùng lịch…) thì luôn hoàn đủ cọc, bất kể còn bao lâu; quán được hủy cả khi việc decor đang làm, người được giao decor được báo dừng. Hoàn cọc theo QT-HD-11. Khách **đổi giờ hẹn** được tới giờ bắt đầu chuẩn bị decor: hệ thống kiểm tra lại phòng và tính lại giờ chuẩn bị (dời sớm hơn thì xét lại cả thời gian đặt trước tối thiểu), giữ nguyên gói, phí và cọc. Dời giờ khi đã qua mốc 24 giờ của giờ hẹn cũ thì khách hủy sau đó vẫn bị giữ cọc. Khách đổi gói sau khi đã cọc, trước giờ bắt đầu chuẩn bị của cả gói cũ và gói mới: tính lại phí và cọc 50% theo gói mới, gói mới vẫn phải đủ thời gian đặt trước. Cọc đang giữ chưa đủ thì thu bù phần thiếu trước giờ bắt đầu chuẩn bị, yêu cầu về `Chờ cọc` cho tới khi thu đủ và không tự hủy; cọc dư thì giữ nguyên, phần dư trừ vào hóa đơn của tiệc, kể cả khi cọc lớn hơn phí gói mới (QT-HD-09). *(đề xuất)* | Khách hủy tiệc sinh nhật lúc 10:00 cho giờ hẹn 19:00 cùng ngày. Khách đặt gói Cơ bản lúc 13:00 cho 19:00 cùng ngày (chuẩn bị từ 17:30): hạn cọc 17:30, không phải 13:00 hôm sau. Tiệc 19:00 ngày 15/11: hủy lúc 19:00 ngày 14/11 được hoàn, hủy lúc 19:01 bị giữ cọc. Quán báo hỏng điều hòa P02 lúc 15:00 ngày 15/11 và hủy tiệc: vẫn hoàn đủ cọc. Khách xin lùi tiệc từ 19:00 sang 19:30 lúc 12:00 cùng ngày: đổi được, giữ cọc. |
| QT-BG-12 | Đề xuất | Việc decor phải `Hoàn tất` chậm nhất 30 phút trước giờ khách đến, có quản lý ca xác nhận theo danh sách hạng mục và ảnh chụp phòng. Chưa hoàn tất khi đến mốc thì báo đỏ cho quản lý ca. Vật tư tiêu hao xuất kho theo danh mục của gói khi việc decor bắt đầu (QT-KH-12). Đổi yêu cầu và đổi giờ hẹn chỉ được trước giờ bắt đầu chuẩn bị (QT-BG-11). | Tiệc 19:00, đến 18:30 cổng bóng chưa dựng xong. |
| QT-BG-13 | Đề xuất | Tách bàn là khi một nhóm khách trong bàn chuyển sang ngồi bàn khác và gọi món riêng; khách cùng bàn chỉ muốn trả riêng thì là tách hóa đơn (QT-HD-10), không tách bàn. Người có quyền xếp loại bàn đó (QT-BG-01) chọn bàn đích `Trống`; tách giữa bàn thường và phòng VIP, cả hai chiều, do quản lý ca làm như QT-BG-05. Người tách chọn các dòng order, hoặc một phần số lượng của dòng, chuyển theo. Hệ thống mở order mới cho bàn đích; dòng chuyển giữ giờ gọi, giá lúc gọi, trạng thái chế biến và lượng giữ tồn. Dòng đã hủy và phần đồ uống đã trả lại ở lại order cũ. Order nguồn phải còn ít nhất một dòng chưa hủy, nếu chuyển hết thì là chuyển bàn (QT-BG-05). Màn hình bếp đổi số bàn của các món chưa ra. Hóa đơn tạm của bàn nguồn bị hủy (NV03). Phục vụ hai khu và thu ngân thanh toán được báo như QT-BG-05. Tất cả trong một giao dịch. | Bàn B05 có 24 chai bia và 2 nem chua rán, 2 khách sang B06 mang theo 6 chai: B06 mở order mới có dòng bia 6 chai, giờ gọi 18:44; B05 còn dòng bia 18 chai và 2 nem. |
| QT-BG-14 | Đề xuất | Khách trả món đã bưng ra (mặn, có dị vật, làm nhầm món): phục vụ báo số lượng, lý do và chọn cách xử lý **Làm lại** hoặc **Bỏ khỏi hóa đơn**, quản lý ca duyệt. Duyệt thì phần bị trả ghi `Hủy sau chế biến`, không tính tiền, nguyên liệu ghi hao hụt theo định mức (NV02). Làm lại thì bếp nhận một dòng mới cùng món, giá như lúc gọi. Khi khách đã trả tiền thì xử lý bằng hoàn tiền (QT-HD-05). | Nếu B05 trả đĩa gà rang muối vì quá mặn và chọn làm lại: hóa đơn vẫn chỉ tính 1 đĩa, báo cáo thất thoát có 1 đĩa hao hụt. |

## 9. Yêu cầu đối với hệ thống mới

| Mã | Yêu cầu đề xuất |
| --- | --- |
| YC-BG-01 | Màn hình xếp bàn cho thu ngân phụ trách bàn và quản lý ca: sơ đồ theo khu vực, màu theo trạng thái, đếm số bàn trống theo số chỗ, lọc bàn phù hợp số khách, xếp bàn một chạm. Mỗi người chỉ thao tác được loại bàn của mình; yêu cầu phòng VIP được chuyển cho quản lý ca (QT-BG-01). |
| YC-BG-02 | Quản lý đặt bàn và danh sách chờ, cảnh báo trùng, tự nhả bàn quá hạn (QT-BG-02). |
| YC-BG-03 | App gọi món cho phục vụ trên điện thoại hoặc máy tính bảng: chọn món theo nhóm, tìm kiếm, ghi chú, hiện số phần còn có thể bán, gửi nhiều món trong một lần xác nhận. |
| YC-BG-04 | Kiểm tra và giữ tồn kho khi gửi món theo QT-BG-03. Các dòng được nhận và giữ tồn trong một giao dịch. |
| YC-BG-05 | Màn hình bếp và bar: món lên ngay sau khi gửi (≤ 3 giây), hạn ra món, cảnh báo vàng và đỏ, cập nhật trạng thái một chạm, báo hết món (QT-BG-09). |
| YC-BG-06 | Thông báo trên app phục vụ khi có bàn mới được xếp, khi món đã xong, khi bàn được chuyển, gộp, tách và khi bếp báo hết món mà bàn đang chờ. |
| YC-BG-07 | Hủy món, trả lại đồ uống, khách trả món đã bưng ra theo QT-BG-04, QT-BG-06 và QT-BG-14, có lý do, có duyệt, báo bếp hoặc bar, lưu nhật ký, trả lại tồn giữ. |
| YC-BG-08 | Chuyển, gộp, tách bàn trong một giao dịch theo QT-BG-05 và QT-BG-13, không mất dòng order, tách được một phần số lượng của dòng, màn hình bếp cập nhật số bàn. |
| YC-BG-09 | Phục vụ không thấy giá vốn, doanh thu. Bếp và bar không thấy giá bán. |
| YC-BG-10 | Ghi yêu cầu decor trên đặt phòng VIP: chọn gói và phụ kiện, nhập chữ, màu, ghi chú, tự tính phí decor và tiền cọc, kiểm tra thời gian đặt trước tối thiểu, lưu lịch sử thay đổi (QT-BG-10, QT-BG-11). |
| YC-BG-11 | Lịch decor theo ngày, giao việc decor cho phục vụ, danh sách hạng mục để đánh dấu, tải ảnh xác nhận, cảnh báo chưa hoàn tất trước 30 phút (QT-BG-12). |
| YC-BG-12 | Nhận việc từ kênh tự phục vụ của khách (NV05): yêu cầu đặt bàn online hiện trong danh sách đặt bàn để người có quyền xếp loại bàn đó xác nhận và chọn bàn (QT-KQ-07); dòng món khách gọi qua QR hiện trên order của bàn ở trạng thái `Chờ xác nhận` để phục vụ khu vực xác nhận hoặc từ chối (QT-KQ-08). |
