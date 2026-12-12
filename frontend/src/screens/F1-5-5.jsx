import { Link } from "react-router-dom";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-5-5.html */
export const meta = { screen: "F1.5.5", time: "21:12" };

export default function ScreenF1_5_5() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Tra cứu và in lại hóa đơn</h1>
          <p className="ctx">Hóa đơn đã thanh toán không sửa, không xóa; sai sót xử lý bằng phiếu hoàn tiền</p>
        </div>
      </header>
      <div className="toolbar">
        <div className="search">
          <Icon name="search" />
          <input className="input" placeholder="Số hóa đơn" />
        </div>
        <div className="select">Bàn: S07</div>
        <div className="select">Ngày KD 14/11/2026</div>
        <div className="select">Ca: Tất cả</div>
        <div className="chips">
          <span className="chip on">Đã thanh toán</span>
          <span className="chip">Tạm</span>
          <span className="chip">Đã hủy</span>
        </div>
      </div>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="li on">
              <div className="t1">
                HD-20261114-0039 <span className="tag s-success">Đã thanh toán</span>
              </div>
              <div className="t2">S07 · 20:58 · 1.234.000 đ · Lê Thị Hoa</div>
            </div>
            <div className="li">
              <div className="t1">
                HD-20261114-0012 <span className="tag s-success">Đã thanh toán</span>
              </div>
              <div className="t2">S07 · 14:20 · ca A · 486.000 đ</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <div>
                <h2>HD-20261114-0039 · S07</h2>
                <div className="muted sm">Ngày KD 14/11/2026 · ca B · thanh toán 20:58 · 6 khách</div>
              </div>
              <span className="tag s-success">Đã thanh toán</span>
            </div>
            <div className="card-b">
              <div className="tbl-wrap">
                <table className="tbl compact">
                  <thead>
                    <tr>
                      <th>Món</th>
                      <th className="num">SL</th>
                      <th className="num">Đơn giá</th>
                      <th className="num">Thành tiền</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>Mực nướng sa tế</td>
                      <td className="num">1</td>
                      <td className="num">150.000</td>
                      <td className="num">150.000</td>
                    </tr>
                    <tr>
                      <td>Lẩu thái hải sản</td>
                      <td className="num">1</td>
                      <td className="num">280.000</td>
                      <td className="num">280.000</td>
                    </tr>
                    <tr>
                      <td>Ba chỉ nướng</td>
                      <td className="num">2</td>
                      <td className="num">120.000</td>
                      <td className="num">240.000</td>
                    </tr>
                    <tr>
                      <td>Bia hơi</td>
                      <td className="num">30</td>
                      <td className="num">15.000</td>
                      <td className="num">450.000</td>
                    </tr>
                    <tr>
                      <td>Khăn lạnh · đá viên</td>
                      <td className="num">—</td>
                      <td className="num" />
                      <td className="num">148.000</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <div className="grid g2 mt-4">
                <div className="totals">
                  <div className="ln">
                    <span>Tiền món</span>
                    <span>1.268.000 đ</span>
                  </div>
                  <div className="ln">
                    <span>KM-11 (5% × 670.000)</span>
                    <span>−34.000 đ</span>
                  </div>
                  <div className="ln sum">
                    <span>Tổng</span>
                    <span>1.234.000 đ</span>
                  </div>
                </div>
                <div className="totals">
                  <div className="ln">
                    <span>Chuyển khoản · FT26318-0039</span>
                    <span>1.234.000 đ</span>
                  </div>
                  <div className="ln">
                    <span>Phiếu hoàn liên quan</span>
                    <span>
                      <Link to="/man-hinh/F1-5-6">HT-20261114-01</Link>
                    </span>
                  </div>
                </div>
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-secondary">
                <Icon name="printer" />
                In lại 80 mm
              </button>
              <span className="grow" />
              <Link className="btn btn-primary" to="/man-hinh/F1-5-6" state={{ hoaDonGoc: "HD-20261114-0039" }}>
                <Icon name="undo-2" />
                Lập phiếu hoàn tiền
              </Link>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
