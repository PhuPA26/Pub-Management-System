import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-0-6.html */
export const meta = { screen: "F1.0.6", time: "10:50" };

export default function ScreenF1_0_6() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Tham số hệ thống</h1>
          <p className="ctx">Thay đổi có hiệu lực từ ngày kinh doanh kế tiếp; mỗi lần sửa được ghi nhật ký</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="history" />
            Nhật ký thay đổi
          </button>
          <button className="btn btn-primary">Lưu tham số</button>
        </div>
      </header>
      <div className="content">
        <div className="grid g2">
          <div className="card">
            <div className="card-b">
              <div className="fs">
                <div className="fs-t">Giờ hoạt động</div>
              </div>
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Giờ mở cửa <span className="req">*</span>
                  </label>
                  <div className="select">10:00</div>
                </div>
                <div className="field c6">
                  <label>
                    Giờ đóng bếp <span className="req">*</span>
                  </label>
                  <div className="select">23:30</div>
                </div>
                <div className="field c6">
                  <label>
                    Giờ đóng cửa <span className="req">*</span>
                  </label>
                  <div className="select">24:00</div>
                </div>
                <div className="field c6">
                  <label>
                    Mốc bắt đầu ngày kinh doanh <span className="req">*</span>
                  </label>
                  <div className="select">06:00</div>
                  <span className="hint">Ngày 14/11 tính từ 06:00 14/11 đến 05:59 15/11.</span>
                </div>
                <div className="field c6">
                  <label>
                    Giờ khóa danh sách đóng quán <span className="req">*</span>
                  </label>
                  <div className="select">02:00</div>
                  <span className="hint">
                    Sau giờ này, quyền tạm của danh sách đóng quán tự khóa nếu chưa chốt báo cáo ngày.
                  </span>
                </div>
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <div className="fs">
                <div className="fs-t">Đặt bàn</div>
              </div>
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Thời gian giữ bàn sau giờ hẹn <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="15" />
                    <span className="sm muted">phút</span>
                  </div>
                  <span className="hint">Quá hạn thì tự nhả bàn.</span>
                </div>
                <div className="field c6">
                  <label>
                    Giữ phòng VIP có cọc <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="60" />
                    <span className="sm muted">phút</span>
                  </div>
                  <span className="hint">Sau mốc này báo quản lý ca, không tự nhả.</span>
                </div>
                <div className="field c6">
                  <label>
                    Cảnh báo đặt trước <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="60" />
                    <span className="sm muted">phút</span>
                  </div>
                </div>
                <div className="field c6">
                  <label>
                    Khung chặn đặt trùng bàn <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="2" />
                    <span className="sm muted">giờ</span>
                  </div>
                </div>
                <div className="field c6">
                  <label>
                    Khách đặt online trước giờ hẹn tối thiểu <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="60" />
                    <span className="sm muted">phút</span>
                  </div>
                  <span className="hint">Đặt online sát giờ hơn mốc này thì app khách không cho gửi.</span>
                </div>
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <div className="fs">
                <div className="fs-t">Ngưỡng duyệt</div>
              </div>
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Quản lý ca duyệt giảm giá đến <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="20" />
                    <span className="sm muted">% hóa đơn</span>
                  </div>
                  <span className="hint">Trên mức này chủ quán duyệt.</span>
                </div>
                <div className="field c6">
                  <label>
                    Ngưỡng chênh lệch chốt ca <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "120px" }} defaultValue="50.000" />
                    <span className="sm muted">đ</span>
                  </div>
                  <span className="hint">Vượt thì báo chủ quán.</span>
                </div>
                <div className="field c12">
                  <label>
                    Ngưỡng chênh lệch kiểm kê cần chủ quán duyệt <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="2" />
                    <span className="sm muted">% hoặc</span>
                    <input className="input num" style={{ width: "120px" }} defaultValue="200.000" />
                    <span className="sm muted">đ giá vốn</span>
                  </div>
                  <span className="hint">Dưới ngưỡng thì quản lý ca duyệt.</span>
                </div>
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <div className="fs">
                <div className="fs-t">Phiên làm việc</div>
              </div>
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Tự khóa máy dùng chung <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="15" />
                    <span className="sm muted">phút</span>
                  </div>
                  <span className="hint">Không áp dụng màn bếp và bar. Lưu vào từng tài khoản máy dùng chung (xem F1.0.2).</span>
                </div>
                <div className="field c6">
                  <label>Báo khi QR chờ xác nhận quá</label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="5" />
                    <span className="sm muted">phút</span>
                  </div>
                  <span className="hint">Món khách gọi qua QR chờ quá thời gian này thì báo quản lý ca.</span>
                </div>
                <div className="field c6">
                  <label>
                    Tính đi muộn khi vào ca trễ quá <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="10" />
                    <span className="sm muted">phút</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <div className="fs">
                <div className="fs-t">Ra món và thanh toán</div>
              </div>
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Dòng món chuyển vàng khi đã dùng <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="80" />
                    <span className="sm muted">% thời gian chuẩn</span>
                  </div>
                  <span className="hint">Quá thời gian chuẩn thì chuyển đỏ.</span>
                </div>
                <div className="field c6">
                  <label>
                    Làm tròn tiền giảm, phụ thu đến <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "120px" }} defaultValue="1.000" />
                    <span className="sm muted">đ</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <div className="fs">
                <div className="fs-t">Decor phòng VIP</div>
              </div>
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Tiền cọc decor <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="50" />
                    <span className="sm muted">% phí decor</span>
                  </div>
                </div>
                <div className="field c6">
                  <label>
                    Hủy trước giờ hẹn từ <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="24" />
                    <span className="sm muted">giờ</span>
                  </div>
                  <span className="hint">Hủy sớm hơn mốc này thì hoàn đủ cọc; muộn hơn thì quán giữ cọc.</span>
                </div>
                <div className="field c6">
                  <label>
                    Decor xong trước giờ khách đến <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" style={{ width: "90px" }} defaultValue="30" />
                    <span className="sm muted">phút</span>
                  </div>
                  <span className="hint">Quản lý ca xác nhận hoàn tất trước mốc này.</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
