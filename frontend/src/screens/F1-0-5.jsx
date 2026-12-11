import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-0-5.html */
export const meta = { screen: "F1.0.5", time: "10:45" };

export default function ScreenF1_0_5() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Phương thức thanh toán</h1>
          <p className="ctx">Một hóa đơn được trả bằng nhiều phương thức; tổng các khoản phải bằng tổng phải trả</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="plus" />
            Thêm phương thức
          </button>
        </div>
      </header>
      <div className="content has-overlay" style={{ minHeight: "700px" }}>
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th>Phương thức</th>
                <th>Cần mã giao dịch</th>
                <th>Tài khoản nhận / thiết bị</th>
                <th>Hiện trên màn thanh toán</th>
                <th>Trạng thái</th>
                <th />
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="b">
                  <span className="row">
                    <Icon name="banknote" />
                    Tiền mặt
                  </span>
                </td>
                <td>Không</td>
                <td className="sm">Két quầy thu ngân · tính tiền thừa</td>
                <td>
                  <span className="toggle on" />
                </td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="num">
                  <button className="btn btn-text btn-sm">Sửa</button>
                </td>
              </tr>
              <tr className="sel">
                <td className="b">
                  <span className="row">
                    <Icon name="qr-code" />
                    Chuyển khoản
                  </span>
                </td>
                <td>Có</td>
                <td className="sm">Ngân hàng giả lập · STK 0123 456 789 · sinh QR theo số hóa đơn</td>
                <td>
                  <span className="toggle on" />
                </td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="num">
                  <button className="btn btn-text btn-sm">Sửa</button>
                </td>
              </tr>
              <tr>
                <td className="b">
                  <span className="row">
                    <Icon name="credit-card" />
                    Thẻ
                  </span>
                </td>
                <td>Có</td>
                <td className="sm">Máy POS quầy</td>
                <td>
                  <span className="toggle on" />
                </td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="num">
                  <button className="btn btn-text btn-sm">Sửa</button>
                </td>
              </tr>
              <tr className="off">
                <td className="b">
                  <span className="row">
                    <Icon name="wallet" />
                    Ví điện tử
                  </span>
                </td>
                <td>Có</td>
                <td className="sm">Chưa cấu hình</td>
                <td>
                  <span className="toggle" />
                </td>
                <td>
                  <span className="tag s-neutral">Ngừng dùng</span>
                </td>
                <td className="num">
                  <button className="btn btn-text btn-sm">Sửa</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <p className="hint mt-3">Ngừng dùng một phương thức không xóa các khoản đã thu trước đó.</p>
        <div className="overlay">
          <div className="modal">
            <div className="modal-h">
              <h3>Sửa phương thức: Chuyển khoản</h3>
              <Icon name="x" aria-label="Đóng" />
            </div>
            <div className="modal-b stack">
              <div className="field">
                <label>
                  Tên hiển thị <span className="req">*</span>
                </label>
                <div className="input">Chuyển khoản</div>
              </div>
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Ngân hàng <span className="req">*</span>
                  </label>
                  <div className="select">Ngân hàng giả lập</div>
                </div>
                <div className="field c6">
                  <label>
                    Số tài khoản <span className="req">*</span>
                  </label>
                  <div className="input">0123 456 789</div>
                </div>
              </div>
              <div className="field">
                <label>Mẫu nội dung chuyển khoản</label>
                <div className="input">HD&#123;số hóa đơn&#125;</div>
                <span className="hint">Ví dụ: HD20261114-0047. QR sinh theo số tiền còn lại của hóa đơn.</span>
              </div>
              <label className="check on">Bắt buộc nhập mã giao dịch khi xác nhận khoản</label>
            </div>
            <div className="modal-f">
              <button className="btn btn-text">Đóng</button>
              <button className="btn btn-primary">Lưu phương thức</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
