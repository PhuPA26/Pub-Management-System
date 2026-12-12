import { Link } from "react-router-dom";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-13.html */
export const meta = { screen: "F1.4.13", time: "07:15" };

export default function ScreenF1_4_13() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Lô cận hạn và hết hạn</h1>
          <p className="ctx">Cập nhật lúc 07:15 đầu ngày kinh doanh 14/11/2026</p>
        </div>
        <div className="acts">
          <Link className="btn btn-primary" to="/man-hinh/F1-4-7">
            <Icon name="trash-2" />
            Lập phiếu hủy lô hết hạn
          </Link>
        </div>
      </header>
      <div className="toolbar">
        <div className="chips">
          <span className="chip on">
            Tất cả <span className="n">2</span>
          </span>
          <span className="chip">
            Hết hạn <span className="n">1</span>
          </span>
          <span className="chip">
            Cận hạn <span className="n">1</span>
          </span>
        </div>
      </div>
      <div className="content stack-lg">
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th>Nguyên liệu</th>
                <th>Mã lô</th>
                <th>Hạn sử dụng</th>
                <th className="num">Còn lại</th>
                <th className="num">Ngưỡng cảnh báo</th>
                <th className="num">Lượng còn</th>
                <th>Trạng thái</th>
                <th>Việc cần làm</th>
              </tr>
            </thead>
            <tbody>
              <tr className="bad">
                <td className="b">Đậu phộng rang túi 500 g</td>
                <td>DP-260813</td>
                <td>13/11/2026</td>
                <td className="num danger-t b">Quá 1 ngày</td>
                <td className="num">15 ngày</td>
                <td className="num">2 túi</td>
                <td>
                  <span className="tag s-danger">
                    <Icon name="lock" className="ic-sm" />
                    Hết hạn
                  </span>
                </td>
                <td className="sm">Lô đã khóa, không bán. Lập phiếu hủy.</td>
              </tr>
              <tr className="warn">
                <td className="b">Coca-Cola lon</td>
                <td>COC-261020</td>
                <td>05/12/2026</td>
                <td className="num warning-t b">21 ngày</td>
                <td className="num">30 ngày</td>
                <td className="num">60 lon</td>
                <td>
                  <span className="tag s-warning">Cận hạn</span>
                </td>
                <td className="sm">Pha chế bán lô này trước; sau 7 ngày chưa hết thì báo chủ quán.</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div className="card">
          <div className="card-b">
            <h3>Lô bình thường sắp vào ngưỡng</h3>
            <div className="tbl-wrap mt-2">
              <table className="tbl compact">
                <thead>
                  <tr>
                    <th>Nguyên liệu</th>
                    <th>Mã lô</th>
                    <th>Hạn sử dụng</th>
                    <th className="num">Còn lại</th>
                    <th className="num">Ngưỡng</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>Ngô ngọt hạt đông lạnh</td>
                    <td>NGO-261030</td>
                    <td>30/11/2026</td>
                    <td className="num">16 ngày</td>
                    <td className="num">7 ngày</td>
                  </tr>
                  <tr>
                    <td>Tôm sú đông lạnh</td>
                    <td>TOM-261110</td>
                    <td>10/12/2026</td>
                    <td className="num">26 ngày</td>
                    <td className="num">7 ngày</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
