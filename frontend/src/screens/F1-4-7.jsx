import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-7.html */
export const meta = { screen: "F1.4.7", time: "07:20" };

export default function ScreenF1_4_7() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Phiếu hủy lô hết hạn › <b>HH-20261114-01</b>
          </div>
          <h1 className="mt-2">Phiếu hủy lô hết hạn</h1>
          <p className="ctx">
            Chỉ chọn được lô đã chuyển Hết hạn; lô đã tự khóa từ đầu ngày nên chờ xác nhận không làm lô bị bán
          </p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Chờ xác nhận</span>
        </div>
      </header>
      <div className="content">
        <div className="card">
          <div className="doc-meta">
            <div>
              <div className="k">Số phiếu</div>
              <div className="v">HH-20261114-01</div>
            </div>
            <div>
              <div className="k">Lập lúc</div>
              <div className="v">14/11/2026 07:20</div>
            </div>
            <div>
              <div className="k">Người lập</div>
              <div className="v">Vũ Văn Hải (ca kho)</div>
            </div>
            <div>
              <div className="k">Người xác nhận</div>
              <div className="v muted">Quản lý ca A khi vào ca</div>
            </div>
          </div>
          <div className="card-b" style={{ paddingTop: "0" }}>
            <div className="row between">
              <h3>Lô hết hạn</h3>
              <button className="btn btn-secondary btn-sm">
                <Icon name="plus" />
                Chọn lô Hết hạn
              </button>
            </div>
            <div className="tbl-wrap mt-2">
              <table className="tbl">
                <thead>
                  <tr>
                    <th>Nguyên liệu</th>
                    <th>Mã lô</th>
                    <th>Hạn sử dụng</th>
                    <th>Trạng thái lô</th>
                    <th className="num">Tồn lô</th>
                    <th className="num">Lượng hủy</th>
                    <th className="num">Giá trị hủy</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td className="b">Đậu phộng rang túi 500 g</td>
                    <td>DP-260813</td>
                    <td>13/11/2026</td>
                    <td>
                      <span className="tag s-danger">
                        <Icon name="lock" className="ic-sm" />
                        Hết hạn
                      </span>
                    </td>
                    <td className="num">2 túi</td>
                    <td className="num edit">2 túi</td>
                    <td className="num">70.000 đ</td>
                  </tr>
                </tbody>
                <tfoot>
                  <tr>
                    <td colSpan="6">Tổng giá trị hủy</td>
                    <td className="num">70.000 đ</td>
                  </tr>
                </tfoot>
              </table>
            </div>
            <div className="field mt-4">
              <label>Ghi chú</label>
              <div className="textarea">Hủy toàn bộ lô, đã tách khỏi kệ.</div>
            </div>
          </div>
          <div className="card-f">
            <button className="btn btn-text">Hủy phiếu</button>
            <button className="btn btn-primary">
              <Icon name="send" />
              Gửi quản lý ca xác nhận
            </button>
          </div>
        </div>
      </div>
    </>
  );
}
