import { Link } from "react-router-dom";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-2.html */
export const meta = { screen: "F1.8.2", frame: "site", member: "Anh Huy" };

const confirmDelete = (e) => {
  e.preventDefault();
  window.alert(
    "Xóa tài khoản sẽ hủy toàn bộ điểm và voucher. Hóa đơn cũ được giữ nhưng không còn gắn với số điện thoại của bạn. Nhập mật khẩu để xác nhận.",
  );
};

export default function ScreenF1_8_2() {
  return (
    <>
      <div className="site-in acc">
        <aside className="acc-side">
          <div className="member">
            <div className="row between">
              <span className="logo-word" style={{ fontSize: "20px" }}>
                Sông Quê Club
              </span>
              <Icon name="qr-code" />
            </div>
            <div className="lv mt-4">Hạng Bạc</div>
            <div className="sm" style={{ opacity: ".85" }}>
              Nguyễn Quang Huy · 0912 345 678
            </div>
            <div className="qr mt-4" style={{ width: "120px", height: "120px", borderWidth: "6px" }} />
            <div className="cap mt-2" style={{ opacity: ".8" }}>
              Đưa mã này cho thu ngân để tích điểm và dùng voucher
            </div>
          </div>
          <nav className="acc-nav">
            <Link className="on" to="/man-hinh/F1-8-2">
              <Icon name="id-card" />
              Tài khoản của tôi
            </Link>{" "}
            <Link to="/man-hinh/F1-8-3">
              <Icon name="ticket" />
              Ví voucher và đổi điểm
            </Link>{" "}
            <Link to="/man-hinh/F1-8-4">
              <Icon name="calendar-check" />
              Đặt bàn của tôi
            </Link>{" "}
            <a href="#">
              <Icon name="key-round" />
              Đổi mật khẩu
            </a>{" "}
            <a href="#" id="del-acc" style={{ color: "var(--danger)" }} onClick={confirmDelete}>
              <Icon name="user-x" />
              Xóa tài khoản
            </a>
          </nav>
        </aside>
        <div>
          <div className="acc-h">
            <div>
              <div className="eyebrow">Xin chào, anh Huy</div>
              <h1>Tài khoản của tôi</h1>
            </div>
            <Link className="btn btn-primary" to="/man-hinh/F1-8-4">
              <Icon name="calendar-check" />
              Đặt bàn
            </Link>
          </div>
          <div className="grid g3">
            <div className="card kpi">
              <div className="k">Điểm hiện có</div>
              <div className="v">270</div>
              <div className="d warning-t">40 điểm hết hạn ngày 30/11</div>
            </div>
            <div className="card kpi">
              <div className="k">Voucher còn hạn</div>
              <div className="v">3</div>
              <div className="d">
                <Link to="/man-hinh/F1-8-3">Xem ví voucher</Link>
              </div>
            </div>
            <div className="card kpi">
              <div className="k">Lần ghé</div>
              <div className="v">9</div>
              <div className="d muted">Gần nhất 14/11/2026</div>
            </div>
          </div>
          <div className="card mt-4">
            <div className="card-b">
              <div className="row wrap between">
                <h3>Hạng thành viên</h3>
                <span className="tag s-brand">Khách quen từ 01/11/2026</span>
              </div>
              <div className="row between sm mt-4">
                <span>
                  Chi tiêu 12 tháng: <b>7.850.000 đ</b>
                </span>
                <span className="muted">Hạng Vàng từ 20.000.000 đ</span>
              </div>
              <div className="progress mt-2" style={{ height: "10px" }}>
                <i style={{ width: "39%" }} />
              </div>
              <p className="sm muted mt-2">
                Còn <b style={{ color: "var(--text)" }}>12.150.000 đ</b> để lên Vàng. Hạng xét lại vào ngày 01 hằng
                tháng.
              </p>
            </div>
          </div>
          <div className="card mt-4">
            <div className="card-h">
              <div className="tabs" style={{ border: "0" }}>
                <span className="tab on">Sổ điểm</span>
                <span className="tab">Hóa đơn</span>
              </div>
            </div>
            <div className="card-b">
              <div className="tbl-wrap">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Ngày</th>
                      <th>Nội dung</th>
                      <th className="num">Số tiền</th>
                      <th className="num">Điểm</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>14/11/2026</td>
                      <td>Hóa đơn HD-20261114-0012 · Sân</td>
                      <td className="num">642.000 đ</td>
                      <td className="num success-t b">+64</td>
                    </tr>
                    <tr>
                      <td>10/11/2026</td>
                      <td>Đổi voucher giảm 50.000 đ</td>
                      <td className="num muted">—</td>
                      <td className="num danger-t b">−100</td>
                    </tr>
                    <tr>
                      <td>07/11/2026</td>
                      <td>Hóa đơn HD-20261107-0031 · Tầng 1</td>
                      <td className="num">1.036.000 đ</td>
                      <td className="num success-t b">+103</td>
                    </tr>
                    <tr>
                      <td>24/10/2026</td>
                      <td>
                        Hóa đơn HD-20261024-0018 · Phòng P03{" "}
                        <span className="cap muted">(không tính phí trang trí)</span>
                      </td>
                      <td className="num">1.630.000 đ</td>
                      <td className="num success-t b">+163</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <div className="center mt-3">
                <a href="#">Xem toàn bộ sổ điểm 12 tháng</a>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
