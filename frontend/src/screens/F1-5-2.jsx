import { Link } from "react-router-dom";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-5-2.html */
export const meta = { screen: "F1.5.2", time: "21:48" };

export default function ScreenF1_5_2() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Hóa đơn B05 › <b>Tách hóa đơn</b>
          </div>
          <h1 className="mt-2">Tách hóa đơn bàn B05</h1>
          <p className="ctx">Trường hợp khách B05 xin trả riêng làm 2 hóa đơn. Hôm 14/11 khách B05 trả chung 1.018.000 đ (mẫu 03), không tách</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary btn-sm">
            <Icon name="plus" />
            Thêm hóa đơn
          </button>
        </div>
      </header>
      <div className="content stack-lg">
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th>Món</th>
                <th className="num">SL tính tiền</th>
                <th className="num">Thành tiền</th>
                <th className="num">Hóa đơn 1</th>
                <th className="num">Hóa đơn 2</th>
                <th>Kiểm tra</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="b">Lẩu thái hải sản</td>
                <td className="num">1</td>
                <td className="num">280.000</td>
                <td className="num">
                  <span className="stepper sm">
                    <span>−</span>
                    <b>1</b>
                    <span>+</span>
                  </span>
                </td>
                <td className="num">
                  <span className="stepper sm">
                    <span>−</span>
                    <b>0</b>
                    <span>+</span>
                  </span>
                </td>
                <td>
                  <Icon name="check" className="success-t" />
                </td>
              </tr>
              <tr>
                <td className="b">Gà rang muối (nửa con)</td>
                <td className="num">1</td>
                <td className="num">180.000</td>
                <td className="num">
                  <span className="stepper sm">
                    <span>−</span>
                    <b>1</b>
                    <span>+</span>
                  </span>
                </td>
                <td className="num">
                  <span className="stepper sm">
                    <span>−</span>
                    <b>0</b>
                    <span>+</span>
                  </span>
                </td>
                <td>
                  <Icon name="check" className="success-t" />
                </td>
              </tr>
              <tr>
                <td className="b">Nem chua rán</td>
                <td className="num">2</td>
                <td className="num">130.000</td>
                <td className="num">
                  <span className="stepper sm">
                    <span>−</span>
                    <b>0</b>
                    <span>+</span>
                  </span>
                </td>
                <td className="num">
                  <span className="stepper sm">
                    <span>−</span>
                    <b>2</b>
                    <span>+</span>
                  </span>
                </td>
                <td>
                  <Icon name="check" className="success-t" />
                </td>
              </tr>
              <tr>
                <td className="b">Ngô chiên bơ</td>
                <td className="num">1</td>
                <td className="num">50.000</td>
                <td className="num">
                  <span className="stepper sm">
                    <span>−</span>
                    <b>0</b>
                    <span>+</span>
                  </span>
                </td>
                <td className="num">
                  <span className="stepper sm">
                    <span>−</span>
                    <b>1</b>
                    <span>+</span>
                  </span>
                </td>
                <td>
                  <Icon name="check" className="success-t" />
                </td>
              </tr>
              <tr>
                <td className="b">Bia Hà Nội chai 450 ml</td>
                <td className="num">21</td>
                <td className="num">378.000</td>
                <td className="num">
                  <span className="stepper sm">
                    <span>−</span>
                    <b>0</b>
                    <span>+</span>
                  </span>
                </td>
                <td className="num">
                  <span className="stepper sm">
                    <span>−</span>
                    <b>21</b>
                    <span>+</span>
                  </span>
                </td>
                <td>
                  <Icon name="check" className="success-t" />
                </td>
              </tr>
              <tr>
                <td className="b">Khăn lạnh</td>
                <td className="num">4</td>
                <td className="num">12.000</td>
                <td className="num">0</td>
                <td className="num">4</td>
                <td>
                  <Icon name="check" className="success-t" />
                </td>
              </tr>
              <tr>
                <td className="b">Đá viên</td>
                <td className="num">2</td>
                <td className="num">20.000</td>
                <td className="num">0</td>
                <td className="num">2</td>
                <td>
                  <Icon name="check" className="success-t" />
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <p className="hint">
          Mỗi đơn vị món vào đúng một hóa đơn; tổng số lượng các hóa đơn bằng số lượng tính tiền của order.
        </p>
        <div className="grid g2">
          <div className="card">
            <div className="card-h">
              <h3>Hóa đơn 1</h3>
              <span className="tag s-warning">Tạm</span>
            </div>
            <div className="card-b totals">
              <div className="ln">
                <span>Tiền món (món ăn 460.000)</span>
                <span>460.000 đ</span>
              </div>
              <div className="ln">
                <span>KM-11 phân bổ theo món ăn</span>
                <span>−23.000 đ</span>
              </div>
              <div className="ln">
                <span>Phụ thu</span>
                <span>0 đ</span>
              </div>
              <div className="ln">
                <span>Nhận phí decor và trừ cọc</span>
                <span className="muted">Bàn không có decor</span>
              </div>
              <div className="ln sum">
                <span>Tổng phải trả</span>
                <span>437.000 đ</span>
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Hóa đơn 2</h3>
              <span className="tag s-warning">Tạm</span>
            </div>
            <div className="card-b totals">
              <div className="ln">
                <span>Tiền món (món ăn 180.000)</span>
                <span>590.000 đ</span>
              </div>
              <div className="ln">
                <span>KM-11 phân bổ · nhận phần lẻ làm tròn</span>
                <span>−9.000 đ</span>
              </div>
              <div className="ln">
                <span>Phụ thu</span>
                <span>0 đ</span>
              </div>
              <div className="ln">
                <span>Nhận phí decor và trừ cọc</span>
                <span className="muted">—</span>
              </div>
              <div className="ln sum">
                <span>Tổng phải trả</span>
                <span>581.000 đ</span>
              </div>
            </div>
          </div>
        </div>
        <div className="banner b-success">
          <Icon name="check-circle-2" />
          <div className="grow">
            <b>437.000 + 581.000 = 1.018.000 đ</b>, bằng hóa đơn không tách. Điều kiện KM-11 xét trên cả order 1.050.000
            đ. Order chỉ đóng khi cả hai hóa đơn đã thanh toán.
          </div>
        </div>
        <div className="row" style={{ justifyContent: "flex-end" }}>
          <Link className="btn btn-text" to="/man-hinh/F1-5-1">Hủy tách</Link>
          <button className="btn btn-primary">
            <Icon name="split" />
            Tách thành 2 hóa đơn
          </button>
        </div>
      </div>
    </>
  );
}
