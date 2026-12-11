/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-6-7.html */
export const meta = { screen: "F1.6.7", day: "15/11/2026 (ngày KD 14/11)", time: "00:58" };

export default function ScreenF1_6_7() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Bổ sung chấm công và xác nhận làm thêm</h1>
          <p className="ctx">Ca B · 14/11/2026 · mọi sửa đổi ghi lý do và người sửa</p>
        </div>
      </header>
      <div className="toolbar">
        <div className="chips">
          <span className="chip on">
            Cần xử lý <span className="n">2</span>
          </span>
          <span className="chip">
            Tất cả ca B <span className="n">21</span>
          </span>
        </div>
      </div>
      <div className="content">
        <div className="split-r">
          <div className="tbl-wrap">
            <table className="tbl">
              <thead>
                <tr>
                  <th>Nhân viên</th>
                  <th>Vào</th>
                  <th>Ra</th>
                  <th>Giờ công tính</th>
                  <th>Cần xử lý</th>
                </tr>
              </thead>
              <tbody>
                <tr className="sel">
                  <td className="b">Nguyễn Thị Mai</td>
                  <td className="danger-t b">—</td>
                  <td>00:02</td>
                  <td className="muted">Chưa tính</td>
                  <td>
                    <span className="tag s-danger">Thiếu giờ vào</span>
                  </td>
                </tr>
                <tr className="warn">
                  <td className="b">Trần Văn Nam</td>
                  <td>16:12</td>
                  <td>00:14</td>
                  <td>7 giờ 48 phút</td>
                  <td>
                    <span className="tag s-warning">14 phút sau 24:00</span>
                  </td>
                </tr>
                <tr>
                  <td className="b">Lê Thị Hoa</td>
                  <td>15:50</td>
                  <td>00:45</td>
                  <td>8 giờ 40 phút</td>
                  <td>
                    <span className="tag s-success">Làm thêm đến 00:40 · đóng quán</span>
                  </td>
                </tr>
                <tr>
                  <td className="b">Phạm Thu Trang</td>
                  <td>15:55</td>
                  <td>00:05</td>
                  <td>8 giờ 00 phút</td>
                  <td className="muted sm">—</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div className="stack-lg">
            <div className="card">
              <div className="card-h">
                <h3>Bổ sung giờ vào · Nguyễn Thị Mai</h3>
              </div>
              <div className="card-b stack">
                <div className="field">
                  <label>
                    Giờ vào bổ sung <span className="req">*</span>
                  </label>
                  <div className="select">16:00</div>
                </div>
                <div className="field">
                  <label>
                    Lý do <span className="req">*</span>
                  </label>
                  <div className="textarea">Có mặt từ đầu ca, có camera</div>
                </div>
                <p className="hint">Lưu lại người sửa (Đỗ Minh Tuấn) và giờ sửa; bảng công tháng đếm 1 lần bổ sung.</p>
              </div>
              <div className="card-f">
                <button className="btn btn-primary">Lưu bổ sung</button>
              </div>
            </div>
            <div className="card">
              <div className="card-h">
                <h3>Làm thêm · Trần Văn Nam</h3>
              </div>
              <div className="card-b stack">
                <p className="sm">
                  Chấm ra 00:14, sau giờ kết thúc ca 14 phút. Không có tên trong danh sách đóng quán.
                </p>
                <div className="opt-row" style={{ flexDirection: "column", alignItems: "flex-start" }}>
                  <span className="radio on">Không tính làm thêm</span>
                  <span className="radio">Xác nhận làm thêm 14 phút</span>
                </div>
                <div className="field">
                  <label>Ghi chú</label>
                  <div className="input">
                    <span className="ph-t">Ví dụ: ở lại dọn bàn theo yêu cầu</span>
                  </div>
                </div>
              </div>
              <div className="card-f">
                <button className="btn btn-secondary">Lưu quyết định</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
