import { Link } from "react-router-dom";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-12.html */
export const meta = { screen: "F1.4.12", day: "Chủ nhật 15/11/2026", time: "07:30" };

export default function ScreenF1_4_12() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Thẻ kho</h1>
          <p className="ctx">Nhập, xuất, tồn của một nguyên liệu theo từng chứng từ phát sinh</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="printer" />
            In
          </button>
          <button className="btn btn-primary">
            <Icon name="file-spreadsheet" />
            Xuất Excel
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="select" style={{ minWidth: "280px" }}>
          Bia Hà Nội chai 450 ml
        </div>
        <div className="select">Từ 14/11/2026</div>
        <div className="select">Đến 14/11/2026</div>
        <div className="chips">
          <span className="chip on">Mọi lô</span>
          <span className="chip">BHN-260926</span>
          <span className="chip">BHN-261114</span>
        </div>
      </div>
      <div className="content stack-lg">
        <div className="grid g4">
          <div className="card kpi">
            <div className="k">Tồn đầu</div>
            <div className="v">240</div>
            <div className="d muted">chai</div>
          </div>
          <div className="card kpi">
            <div className="k">Nhập</div>
            <div className="v">+120</div>
            <div className="d muted">1 phiếu nhập</div>
          </div>
          <div className="card kpi">
            <div className="k">Xuất</div>
            <div className="v">−188</div>
            <div className="d muted">bán 186 · điều chỉnh 2</div>
          </div>
          <div className="card kpi">
            <div className="k">Tồn cuối</div>
            <div className="v">172</div>
            <div className="d muted">khớp kiểm kê</div>
          </div>
        </div>
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th>Thời điểm</th>
                <th>Chứng từ</th>
                <th>Diễn giải</th>
                <th>Lô</th>
                <th className="num">Nhập</th>
                <th className="num">Xuất</th>
                <th className="num">Tồn</th>
              </tr>
            </thead>
            <tbody>
              <tr className="off">
                <td>14/11 06:00</td>
                <td>—</td>
                <td>Tồn đầu ngày kinh doanh</td>
                <td />
                <td className="num" />
                <td className="num" />
                <td className="num b">240</td>
              </tr>
              <tr>
                <td>14/11 08:10</td>
                <td>
                  <Link to="/man-hinh/F1-4-4">PN-20261114-02</Link>
                </td>
                <td>Nhập Đại lý bia Minh Phát</td>
                <td>BHN-261114</td>
                <td className="num">120</td>
                <td className="num" />
                <td className="num">360</td>
              </tr>
              <tr>
                <td>14/11 11:42</td>
                <td>HD-20261114-0003</td>
                <td>Xuất bán theo định mức</td>
                <td>BHN-260926</td>
                <td className="num" />
                <td className="num">6</td>
                <td className="num">354</td>
              </tr>
              <tr className="off">
                <td colSpan="7" className="center sm">
                  … 58 hóa đơn khác, xuất bán 159 chai …
                </td>
              </tr>
              <tr>
                <td>14/11 21:50</td>
                <td>
                  <Link to="/man-hinh/F1-5-3">HD-20261114-0047</Link>
                </td>
                <td>Xuất bán B05 (24 gọi, 3 trả lại)</td>
                <td>BHN-260926</td>
                <td className="num" />
                <td className="num">21</td>
                <td className="num">174</td>
              </tr>
              <tr>
                <td>15/11 00:55</td>
                <td>
                  <Link to="/man-hinh/F1-4-15">ĐC-20261114-01</Link>
                </td>
                <td>Điều chỉnh sau kiểm kê: vỡ 2 chai</td>
                <td>BHN-260926</td>
                <td className="num" />
                <td className="num">2</td>
                <td className="num">172</td>
              </tr>
            </tbody>
            <tfoot>
              <tr>
                <td colSpan="4">Cộng kỳ</td>
                <td className="num">120</td>
                <td className="num">188</td>
                <td className="num">172</td>
              </tr>
            </tfoot>
          </table>
        </div>
        <p className="hint">Xuất bán trừ lô hết hạn trước: 186 chai đều trừ vào BHN-260926, lô mới chưa động tới.</p>
      </div>
    </>
  );
}
