import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-1-5.html */
export const meta = { screen: "F1.1.5", persona: "qlA", day: "Thứ Năm 12/11/2026", time: "10:15" };

export default function ScreenF1_1_5() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Đặt phòng VIP › <b>DP-20261110-07</b>
          </div>
          <h1 className="mt-2">Phòng P02 · Chủ nhật 15/11/2026 · 19:00</h1>
          <p className="ctx">Tiếp nhận 14:20 ngày 10/11/2026 qua điện thoại · yêu cầu decor YCD-20261110-07</p>
        </div>
        <div className="acts">
          <span className="tag s-info">Đặt phòng · Chờ đến</span>
          <span className="tag s-info">Decor · Đã xác nhận</span>
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="stack-lg">
            <div className="card">
              <div className="card-b">
                <div className="fs">
                  <div className="fs-t">Đặt phòng</div>
                </div>
                <div className="form-grid">
                  <div className="field c4">
                    <label>
                      Khách <span className="req">*</span>
                    </label>
                    <div className="input">Anh Huy</div>
                  </div>
                  <div className="field c4">
                    <label>
                      Số điện thoại <span className="req">*</span>
                    </label>
                    <div className="input">09xx xxx 512</div>
                  </div>
                  <div className="field c4">
                    <label>
                      Phòng <span className="req">*</span>
                    </label>
                    <div className="select">P02 · 12 chỗ</div>
                  </div>
                  <div className="field c4">
                    <label>
                      Ngày hẹn <span className="req">*</span>
                    </label>
                    <div className="input">15/11/2026</div>
                  </div>
                  <div className="field c4">
                    <label>
                      Giờ hẹn <span className="req">*</span>
                    </label>
                    <div className="select">19:00</div>
                  </div>
                  <div className="field c4">
                    <label>
                      Số khách <span className="req">*</span>
                    </label>
                    <span className="stepper">
                      <span>−</span>
                      <b>12</b>
                      <span>+</span>
                    </span>
                  </div>
                </div>
                <p className="hint mt-2">
                  P02 bị chặn đặt trùng từ 17:30 (bắt đầu chuẩn bị decor) đến 21:00 (giờ hẹn + 2 giờ).
                </p>
              </div>
            </div>
            <div className="card">
              <div className="card-b">
                <div className="row between">
                  <div className="fs" style={{ margin: "0" }}>
                    <div className="fs-t">Yêu cầu decor</div>
                  </div>
                  <span className="row sm">
                    <span className="toggle on" />
                    Có decor
                  </span>
                </div>
                <div className="form-grid mt-3">
                  <div className="field c12">
                    <label>
                      Gói decor <span className="req">*</span>
                    </label>
                    <div className="opt-row" style={{ flexDirection: "column", alignItems: "flex-start" }}>
                      <span className="chip">Cơ bản · 300.000 đ · trước 4 giờ</span>
                      <span className="chip on">Sinh nhật · 800.000 đ · trước 24 giờ</span>
                      <span className="chip">Sự kiện · 1.500.000 đ · trước 48 giờ</span>
                    </div>
                    <span className="hint success-t">Đặt trước hơn 5 ngày, đủ tối thiểu 24 giờ của gói Sinh nhật.</span>
                  </div>
                  <div className="field c6">
                    <label>Dịp</label>
                    <div className="input">Sinh nhật 30 tuổi</div>
                  </div>
                  <div className="field c6">
                    <label>Màu chủ đạo</label>
                    <div className="input focus">Xanh dương và trắng</div>
                  </div>
                  <div className="field c12">
                    <label>Chữ thể hiện</label>
                    <div className="input">HAPPY BIRTHDAY MINH ANH</div>
                  </div>
                  <div className="field c12">
                    <label>Ghi chú</label>
                    <div className="textarea">
                      Khách mang bánh kem tới lúc 18:45, quán bảo quản tủ mát và mang ra lúc 20:00 kèm nến.
                    </div>
                  </div>
                </div>
                <div className="row between mt-4">
                  <h4>Phụ kiện thêm</h4>
                  <button className="btn btn-secondary btn-sm">
                    <Icon name="plus" />
                    Thêm phụ kiện
                  </button>
                </div>
                <div className="tbl-wrap mt-2">
                  <table className="tbl">
                    <thead>
                      <tr>
                        <th>Phụ kiện</th>
                        <th className="num">SL</th>
                        <th className="num">Đơn giá</th>
                        <th>Nguồn giá</th>
                        <th className="num">Thành tiền</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr>
                        <td className="b">Bóng số "30" cỡ lớn</td>
                        <td className="num">1</td>
                        <td className="num">100.000 đ</td>
                        <td>
                          <span className="tag s-success">Bảng giá</span>
                        </td>
                        <td className="num">100.000 đ</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
                <p className="hint mt-2">
                  Phụ kiện ngoài bảng giá chuyển sang hàng chờ chủ quán duyệt; yêu cầu chỉ xác nhận được khi không còn
                  dòng chờ.
                </p>
              </div>
            </div>
          </div>
          <div className="stack-lg">
            <div className="card">
              <div className="card-b">
                <h3>Phí và cọc</h3>
                <div className="totals mt-3">
                  <div className="ln">
                    <span>Gói Sinh nhật</span>
                    <span>800.000 đ</span>
                  </div>
                  <div className="ln">
                    <span>Phụ kiện thêm</span>
                    <span>100.000 đ</span>
                  </div>
                  <div className="ln sum">
                    <span>Phí decor</span>
                    <span>900.000 đ</span>
                  </div>
                  <div className="ln">
                    <span>Tiền cọc 50%</span>
                    <b>450.000 đ</b>
                  </div>
                  <div className="ln">
                    <span>Hạn cọc</span>
                    <span>14:20 11/11/2026</span>
                  </div>
                  <div className="ln">
                    <span>Phiếu thu cọc</span>
                    <span>
                      TC-20261110-01 <span className="tag s-info">Đang giữ</span>
                    </span>
                  </div>
                </div>
                <div className="banner mt-3">
                  <Icon name="info" />
                  <div className="grow">
                    Hủy từ 19:00 14/11 trở về trước: hoàn đủ cọc. Sau mốc đó hoặc khách không đến: quán giữ cọc.
                  </div>
                </div>
              </div>
            </div>
            <div className="card">
              <div className="card-b">
                <h3>Lịch sử thay đổi</h3>
                <div className="history mt-3">
                  <div className="ev">
                    <div className="t">12/11/2026 10:15 · Bùi Thanh Sơn</div>
                    Đổi màu chủ đạo từ hồng sang xanh dương và trắng · phí không đổi
                  </div>
                  <div className="ev">
                    <div className="t">10/11/2026 15:05 · Vũ Thị Ngân</div>
                    Thu cọc 450.000 đ chuyển khoản · decor Đã xác nhận
                  </div>
                  <div className="ev">
                    <div className="t">10/11/2026 14:20 · Bùi Thanh Sơn</div>
                    Lập đặt phòng, decor Chờ cọc
                  </div>
                </div>
              </div>
            </div>
            <div className="card">
              <div className="card-b stack">
                <button className="btn btn-primary btn-block">Lưu thay đổi</button>{" "}
                <button className="btn btn-secondary btn-block">
                  <Icon name="phone-off" />
                  Ghi nhận khách hủy
                </button>{" "}
                <button className="btn btn-danger-o btn-block is-disabled" title="Mở sau 20:00 15/11">
                  Xác nhận Không đến
                </button>
                <p className="hint">
                  "Không đến" chỉ bấm được sau giờ hẹn + 60 phút (20:00 15/11) và sau khi đã liên hệ khách.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
