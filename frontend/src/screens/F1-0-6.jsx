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
                  <div className="select">23:00</div>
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
                    <div className="input num" style={{ width: "90px" }}>
                      15
                    </div>
                    <span className="sm muted">phút</span>
                  </div>
                  <span className="hint">Quá hạn thì tự nhả bàn.</span>
                </div>
                <div className="field c6">
                  <label>
                    Giữ phòng VIP có cọc <span className="req">*</span>
                  </label>
                  <div className="row">
                    <div className="input num" style={{ width: "90px" }}>
                      60
                    </div>
                    <span className="sm muted">phút</span>
                  </div>
                  <span className="hint">Sau mốc này báo quản lý ca, không tự nhả.</span>
                </div>
                <div className="field c6">
                  <label>
                    Cảnh báo đặt trước <span className="req">*</span>
                  </label>
                  <div className="row">
                    <div className="input num" style={{ width: "90px" }}>
                      60
                    </div>
                    <span className="sm muted">phút</span>
                  </div>
                </div>
                <div className="field c6">
                  <label>
                    Khung chặn đặt trùng bàn <span className="req">*</span>
                  </label>
                  <div className="row">
                    <div className="input num" style={{ width: "90px" }}>
                      2
                    </div>
                    <span className="sm muted">giờ</span>
                  </div>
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
                    <div className="input num" style={{ width: "90px" }}>
                      20
                    </div>
                    <span className="sm muted">% hóa đơn</span>
                  </div>
                  <span className="hint">Trên mức này chủ quán duyệt.</span>
                </div>
                <div className="field c6">
                  <label>
                    Ngưỡng chênh lệch chốt ca <span className="req">*</span>
                  </label>
                  <div className="row">
                    <div className="input num" style={{ width: "120px" }}>
                      50.000
                    </div>
                    <span className="sm muted">đ</span>
                  </div>
                  <span className="hint">Vượt thì báo chủ quán.</span>
                </div>
                <div className="field c12">
                  <label>
                    Ngưỡng chênh lệch kiểm kê cần chủ quán duyệt <span className="req">*</span>
                  </label>
                  <div className="row">
                    <div className="input num" style={{ width: "90px" }}>
                      2
                    </div>
                    <span className="sm muted">% hoặc</span>
                    <div className="input num" style={{ width: "120px" }}>
                      200.000
                    </div>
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
                    <div className="input num" style={{ width: "90px" }}>
                      15
                    </div>
                    <span className="sm muted">phút</span>
                  </div>
                  <span className="hint">Không áp dụng màn bếp và bar.</span>
                </div>
                <div className="field c6">
                  <label>Báo khi QR chờ xác nhận quá</label>
                  <div className="row">
                    <div className="input num" style={{ width: "90px" }}>
                      5
                    </div>
                    <span className="sm muted">phút</span>
                  </div>
                  <span className="hint">Món khách gọi qua QR chờ quá thời gian này thì báo quản lý ca.</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
