import { useState } from "react";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-5-3.html */
export const meta = { screen: "F1.5.3", time: "21:50" };

export default function ScreenF1_5_3() {
  const [daTT, setDaTT] = useState(false);
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Hóa đơn › <b>HD-20261114-0047</b> › Thanh toán
          </div>
          <h1 className="mt-2">Thanh toán B05</h1>
          <p className="ctx">Thu ngân Lê Thị Hoa · ca B</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Tạm</span>
        </div>
      </header>
      <div className="content">
        <div className="split-r" style={{ gridTemplateColumns: "minmax(0,1fr) 420px" }}>
          <div className="stack-lg">
            <div className="card">
              <div className="card-b">
                <div className="row between">
                  <h3>Các khoản thanh toán</h3>
                  <div className="chips">
                    <span className="chip">+ Tiền mặt</span>
                    <span className="chip">+ Chuyển khoản</span>
                    <span className="chip">+ Thẻ</span>
                  </div>
                </div>
                <div className="tbl-wrap mt-3">
                  <table className="tbl">
                    <thead>
                      <tr>
                        <th>Phương thức</th>
                        <th className="num">Số tiền</th>
                        <th>Chi tiết</th>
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
                        <td className="num">
                          <input className="input sm num" style={{ width: "140px", marginLeft: "auto" }} defaultValue="500.000" />
                        </td>
                        <td className="sm">
                          Khách đưa <b>500.000</b> · tiền thừa <b>0</b>
                        </td>
                        <td className="num">
                          <Icon name="x" className="ic-sm" />
                        </td>
                      </tr>
                      <tr className="sel">
                        <td className="b">
                          <span className="row">
                            <Icon name="qr-code" />
                            Chuyển khoản
                          </span>
                        </td>
                        <td className="num">
                          <input className="input sm num" style={{ width: "140px", marginLeft: "auto" }} defaultValue="518.000" />
                        </td>
                        <td className="sm">
                          Mã giao dịch{" "}
                          <input className="input sm" style={{ display: "inline-flex", width: "160px" }} defaultValue="FT26318-0047" />
                        </td>
                        <td className="num">
                          <Icon name="x" className="ic-sm" />
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
            <div className="card">
              <div className="card-b row" style={{ gap: "24px" }}>
                <div className="qr" />
                <div className="sm">
                  <h3>QR chuyển khoản theo số hóa đơn</h3>
                  <dl className="kv mt-2">
                    <dt>Số tiền</dt>
                    <dd>518.000 đ</dd>
                    <dt>Nội dung</dt>
                    <dd>HD20261114-0047</dd>
                    <dt>Tài khoản</dt>
                    <dd>0123 456 789 · ngân hàng nhận tiền của quán</dd>
                  </dl>
                  <p className="hint mt-2">
                    Khách quét QR trên màn hình phụ hoặc hóa đơn tạm. Thu ngân nhập mã giao dịch khi đối chiếu.
                  </p>
                </div>
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <div className="totals">
                <div className="ln">
                  <span>Tiền món</span>
                  <span>1.050.000 đ</span>
                </div>
                <div className="ln">
                  <span>Giảm giá KM-11</span>
                  <span>−32.000 đ</span>
                </div>
                <div className="ln">
                  <span>Phụ thu</span>
                  <span>0 đ</span>
                </div>
                <div className="ln big">
                  <span>Phải trả</span>
                  <span>1.018.000 đ</span>
                </div>
                <div className="divider" />
                <div className="ln">
                  <span>Tiền mặt</span>
                  <span>500.000 đ</span>
                </div>
                <div className="ln">
                  <span>Chuyển khoản</span>
                  <span>518.000 đ</span>
                </div>
                <div className="ln sum">
                  <span>Còn lại</span>
                  <span className="success-t">0 đ</span>
                </div>
              </div>
              <div className="banner b-success mt-3">
                <Icon name="check-circle-2" />
                <div className="grow">Tổng các khoản bằng tổng phải trả. Nút Thanh toán đã bật.</div>
              </div>
              <button className="btn btn-primary btn-block btn-lg mt-4" disabled={daTT} onClick={() => setDaTT(true)}>
                <Icon name="check" />
                Thanh toán và in hóa đơn 80 mm
              </button>
              <p className="hint mt-3">
                Xác nhận là một giao dịch: hóa đơn Đã thanh toán, đóng order, trừ kho theo định mức, bàn B05 Chờ dọn.
                Lỗi ở bất kỳ bước nào thì hoàn tác toàn bộ.
              </p>
            </div>
          </div>
        </div>
      </div>
      {daTT && (<div className="toast" role="status" style={{ position: "static", margin: "0 32px 24px", display: "inline-flex" }}>
        <Icon name="check-circle-2" />
        Đã thanh toán B05 · 1.018.000 đ ·{" "}
        <button className="btn btn-text btn-sm">In lại</button>
      </div>)}
    </>
  );
}
