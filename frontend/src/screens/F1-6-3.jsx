import { CtxLine } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-6-3.html */
export const meta = { screen: "F1.6.3", time: "20:10" };

export default function ScreenF1_6_3() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Điều chuyển vai và khu vực trong ca</h1>
          <p className="ctx">
            <CtxLine extra="Chỉ ca đang diễn ra" />
          </p>
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="stack-lg">
            <div className="tbl-wrap">
              <table className="tbl">
                <thead>
                  <tr>
                    <th>Nhân viên</th>
                    <th>Vị trí</th>
                    <th>Vai trong ca / khu vực hiện tại</th>
                    <th>Từ</th>
                    <th />
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td className="b">Đặng Thu Hằng</td>
                    <td>Thu ngân</td>
                    <td>
                      <span className="tag s-brand nodot">Phụ trách bàn</span>
                    </td>
                    <td>16:00</td>
                    <td className="num">
                      <button className="btn btn-text btn-sm">Điều chuyển</button>
                    </td>
                  </tr>
                  <tr>
                    <td className="b">Lê Thị Hoa</td>
                    <td>Thu ngân</td>
                    <td>
                      <span className="tag s-brand nodot">Thanh toán</span>
                    </td>
                    <td>16:00</td>
                    <td className="num">
                      <button className="btn btn-text btn-sm">Điều chuyển</button>
                    </td>
                  </tr>
                  <tr>
                    <td className="b">Trần Văn Nam</td>
                    <td>Phục vụ</td>
                    <td>Tầng 1</td>
                    <td>16:00</td>
                    <td className="num">
                      <button className="btn btn-text btn-sm">Điều chuyển</button>
                    </td>
                  </tr>
                  <tr>
                    <td className="b">Phạm Thu Trang</td>
                    <td>Phục vụ</td>
                    <td>Tầng 1</td>
                    <td>16:00</td>
                    <td className="num">
                      <button className="btn btn-text btn-sm">Điều chuyển</button>
                    </td>
                  </tr>
                  <tr>
                    <td className="b">Nguyễn Thị Mai</td>
                    <td>Phục vụ</td>
                    <td>Sân</td>
                    <td>16:00</td>
                    <td className="num">
                      <button className="btn btn-text btn-sm">Điều chuyển</button>
                    </td>
                  </tr>
                  <tr className="sel">
                    <td className="b">
                      Đinh Thu Hà
                      <span className="sub">bán thời gian</span>
                    </td>
                    <td>Phục vụ</td>
                    <td>Tầng 2</td>
                    <td>16:00</td>
                    <td className="num">
                      <span className="tag s-warning">Đang sửa</span>
                    </td>
                  </tr>
                  <tr className="off">
                    <td colSpan="5" className="center sm">
                      … 3 phục vụ ca B khác
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            <div className="card">
              <div className="card-h">
                <h3>Đã điều chuyển trong ca</h3>
              </div>
              <div className="card-b">
                <div className="empty" style={{ padding: "16px" }}>
                  <p>Chưa có điều chuyển nào trong ca B.</p>
                </div>
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Đinh Thu Hà · phục vụ</h3>
            </div>
            <div className="card-b stack">
              <div className="field">
                <label>Khu vực hiện tại</label>
                <div className="input" style={{ background: "var(--bg)" }}>
                  Tầng 2
                </div>
              </div>
              <div className="field">
                <label>
                  Khu vực mới <span className="req">*</span>
                </label>
                <div className="seg">
                  <span>Tầng 1</span>
                  <span className="on">Sân</span>
                  <span>Tầng 2</span>
                </div>
              </div>
              <div className="field">
                <label>
                  Hiệu lực từ <span className="req">*</span>
                </label>
                <div className="select">20:15</div>
              </div>
              <div className="field">
                <label>
                  Lý do <span className="req">*</span>
                </label>
                <div className="textarea">Tầng 2 chỉ còn 1 phòng có khách, sân đang đông</div>
              </div>
              <p className="hint">
                Từ 20:15, app của Hà chỉ hiện bàn khu Sân và nhận thông báo của sân. Phòng tầng 2 còn khách cần giao cho
                người khác bằng một lần điều chuyển nữa, ví dụ thêm Tầng 2 cho Phạm Thu Trang.
              </p>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Hủy</button>
              <button className="btn btn-primary">Lưu điều chuyển</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
