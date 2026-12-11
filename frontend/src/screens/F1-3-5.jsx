import { Icon, CtxLine } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-3-5.html */
export const meta = { screen: "F1.3.5", time: "20:45" };

export default function ScreenF1_3_5() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Tình trạng bán của món</h1>
          <p className="ctx">
            <CtxLine extra="52 đang bán · 3 tạm ngưng" />
          </p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="printer" />
            In thực đơn đang bán
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="search">
          <Icon name="search" />
          <div className="input">
            <span className="ph-t">Tìm món</span>
          </div>
        </div>
        <div className="chips">
          <span className="chip">
            Tất cả <span className="n">55</span>
          </span>
          <span className="chip on">
            Tạm ngưng <span className="n">3</span>
          </span>
          <span className="chip">
            Sắp hết (≤ 5 phần) <span className="n">4</span>
          </span>
        </div>
      </div>
      <div className="content has-overlay" style={{ minHeight: "720px" }}>
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th>Món</th>
                <th>Trạm</th>
                <th className="num">Số phần còn bán</th>
                <th>Tình trạng</th>
                <th>Lý do tạm ngưng</th>
                <th>Từ</th>
                <th />
              </tr>
            </thead>
            <tbody>
              <tr className="bad">
                <td className="b">Mực nướng sa tế</td>
                <td>Bếp nướng</td>
                <td className="num">0</td>
                <td>
                  <span className="tag s-danger">Tạm ngưng</span>
                </td>
                <td>Hết tồn · tự mở bán khi nhập thêm mực</td>
                <td>20:31</td>
                <td className="num sm muted">Tự động</td>
              </tr>
              <tr>
                <td className="b">Rau muống xào tỏi</td>
                <td>Bếp</td>
                <td className="num">9</td>
                <td>
                  <span className="tag s-danger">Tạm ngưng</span>
                </td>
                <td>Bếp báo hết · rau dập</td>
                <td>19:40</td>
                <td className="num">
                  <button className="btn btn-secondary btn-sm">Mở bán lại</button>
                </td>
              </tr>
              <tr>
                <td className="b">Lẩu riêu cua</td>
                <td>Bếp</td>
                <td className="num">6</td>
                <td>
                  <span className="tag s-danger">Tạm ngưng</span>
                </td>
                <td>Quản lý ca tạm ngưng · hỏng 1 bếp lẩu</td>
                <td>20:05</td>
                <td className="num">
                  <button className="btn btn-secondary btn-sm">Mở bán lại</button>
                </td>
              </tr>
              <tr>
                <td className="b">Gà rang muối (nửa con)</td>
                <td>Bếp</td>
                <td className="num warning-t b">3</td>
                <td>
                  <span className="tag s-success nodot">Đang bán</span>
                </td>
                <td className="muted">—</td>
                <td />
                <td className="num">
                  <button className="btn btn-text btn-sm">Tạm ngưng</button>
                </td>
              </tr>
              <tr>
                <td className="b">Lẩu thái hải sản</td>
                <td>Bếp</td>
                <td className="num warning-t b">4</td>
                <td>
                  <span className="tag s-success nodot">Đang bán</span>
                </td>
                <td className="muted">—</td>
                <td />
                <td className="num">
                  <button className="btn btn-text btn-sm">Tạm ngưng</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <p className="hint mt-3">
          Số phần còn bán = tồn khả dụng ÷ định mức. Món tạm ngưng do hết tồn hoặc lô hết hạn không mở bán tay được.
        </p>
        <div className="overlay">
          <div className="modal">
            <div className="modal-h">
              <h3>Tạm ngưng Gà rang muối trong ca?</h3>
              <Icon name="x" aria-label="Đóng" />
            </div>
            <div className="modal-b stack">
              <p className="sm">Phục vụ và khách sẽ thấy nhãn HẾT ngay. Các dòng đã gửi vẫn được làm tiếp.</p>
              <div className="field">
                <label>
                  Lý do <span className="req">*</span>
                </label>
                <div className="textarea err">
                  <span className="ph-t">Ví dụ: bếp quá tải giờ cao điểm</span>
                </div>
                <span className="errmsg">
                  <Icon name="alert-circle" />
                  Nhập lý do để phục vụ báo khách.
                </span>
              </div>
            </div>
            <div className="modal-f">
              <button className="btn btn-text">Giữ bán</button>
              <button className="btn btn-danger">Tạm ngưng món</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
