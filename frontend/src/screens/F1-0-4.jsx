import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-0-4.html */
export const meta = { screen: "F1.0.4", time: "10:40" };

export default function ScreenF1_0_4() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Ca làm việc và định biên</h1>
          <p className="ctx">Ca dùng cho lịch ca tuần, chấm công và kiểm tra quyền thao tác theo ca</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="plus" />
            Thêm ca
          </button>
        </div>
      </header>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="list-h">Ca làm việc</div>
            <div className="li">
              <div className="t1">
                Ca A <span className="muted sm">10:00–16:00</span>
              </div>
              <div className="t2">Ca ngày</div>
            </div>
            <div className="li on">
              <div className="t1">
                Ca B <span className="muted sm">16:00–24:00</span>
              </div>
              <div className="t2">Ca chính, cao điểm 18:00–21:30</div>
            </div>
            <div className="li">
              <div className="t1">
                Ca kho <span className="muted sm">07:00–15:00</span>
              </div>
              <div className="t2">Thủ kho nhận hàng</div>
            </div>
            <div className="li">
              <div className="t1">
                Ca bếp trưởng <span className="muted sm">09:00–22:00</span>
              </div>
              <div className="t2">Bếp trưởng</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h2>Ca B</h2>
              <span className="tag s-success">Đang dùng</span>
            </div>
            <div className="card-b">
              <div className="form-grid">
                <div className="field c4">
                  <label>
                    Tên ca <span className="req">*</span>
                  </label>
                  <div className="input">Ca B</div>
                </div>
                <div className="field c4">
                  <label>
                    Giờ bắt đầu <span className="req">*</span>
                  </label>
                  <div className="select">16:00</div>
                </div>
                <div className="field c4">
                  <label>
                    Giờ kết thúc <span className="req">*</span>
                  </label>
                  <div className="select">24:00</div>
                </div>
              </div>
              <div className="row between mt-6">
                <div className="fs" style={{ margin: "0" }}>
                  <div className="fs-t">Định biên tối thiểu theo vị trí</div>
                </div>
                <div className="seg">
                  <span className="on">Thứ Hai – thứ Năm</span>
                  <span>Thứ Sáu – Chủ nhật</span>
                  <span>Ngày lễ</span>
                </div>
              </div>
              <div className="tbl-wrap mt-3">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Vị trí</th>
                      <th className="num">Ngày thường</th>
                      <th className="num">Thứ Sáu – Chủ nhật</th>
                      <th>Ghi chú</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td className="b">Quản lý ca</td>
                      <td className="num">1</td>
                      <td className="num">1</td>
                      <td className="sm muted" />
                    </tr>
                    <tr>
                      <td className="b">Thu ngân</td>
                      <td className="num">2</td>
                      <td className="num">2</td>
                      <td className="sm muted">Một phụ trách bàn, một thanh toán</td>
                    </tr>
                    <tr className="sel">
                      <td className="b">Phục vụ</td>
                      <td className="num">
                        <div className="input sm num" style={{ width: "70px", marginLeft: "auto" }}>
                          5
                        </div>
                      </td>
                      <td className="num">
                        <div className="input sm num" style={{ width: "70px", marginLeft: "auto" }}>
                          7
                        </div>
                      </td>
                      <td className="sm muted">Chỗ thiếu bù bằng phục vụ bán thời gian</td>
                    </tr>
                    <tr>
                      <td className="b">Phụ bếp</td>
                      <td className="num">2</td>
                      <td className="num">2</td>
                      <td />
                    </tr>
                    <tr>
                      <td className="b">Pha chế</td>
                      <td className="num">1</td>
                      <td className="num">1</td>
                      <td />
                    </tr>
                  </tbody>
                </table>
              </div>
              <div className="fs mt-6">
                <div className="fs-t">Đóng quán</div>
              </div>
              <div className="form-grid">
                <div className="field c6">
                  <label>Ca có danh sách đóng quán</label>
                  <div className="row">
                    <span className="toggle on" />
                    <span className="sm">Có – quản lý ca B lập trên màn Danh sách đóng quán</span>
                  </div>
                </div>
                <div className="field c6">
                  <label>Giờ khóa quyền tạm</label>
                  <div className="input">02:00</div>
                  <span className="hint">Lấy từ Tham số hệ thống.</span>
                </div>
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Hủy thay đổi</button>
              <button className="btn btn-primary">Lưu ca</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
