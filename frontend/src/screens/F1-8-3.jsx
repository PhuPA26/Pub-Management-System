import { Link } from "react-router-dom";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-3.html */
export const meta = { screen: "F1.8.3", frame: "site", member: "Anh Huy" };

export default function ScreenF1_8_3() {
  return (
    <>
      <div className="site-in acc">
        <aside className="acc-side">
          <div className="member">
            <div className="row between">
              <span className="logo-word" style={{ fontSize: "20px" }}>
                Sông Quê Club
              </span>
              <Icon name="coins" />
            </div>
            <div className="lv mt-4">270 điểm</div>
            <div className="sm" style={{ opacity: ".85" }}>
              Hạng Bạc · 40 điểm hết hạn 30/11
            </div>
          </div>
          <nav className="acc-nav">
            <Link to="/man-hinh/F1-8-2">
              <Icon name="id-card" />
              Tài khoản của tôi
            </Link>{" "}
            <Link className="on" to="/man-hinh/F1-8-3">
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
            </a>
          </nav>
        </aside>
        <div>
          <div className="acc-h">
            <div>
              <div className="eyebrow">Ưu đãi của bạn</div>
              <h1>Ví voucher</h1>
            </div>
          </div>
          <div className="tabs">
            <span className="tab on">
              Còn hạn <span className="n">3</span>
            </span>
            <span className="tab">
              Đã dùng <span className="n">1</span>
            </span>
            <span className="tab">
              Hết hạn <span className="n">0</span>
            </span>
          </div>
          <div className="grid g2 mt-4">
            <div className="voucher">
              <div className="val">
                50.000
                <small>đổi điểm</small>
              </div>
              <div className="bd">
                <div className="b">Giảm 50.000 đ</div>
                <div className="cap muted">Hóa đơn từ 300.000 đ · hạn 10/12/2026</div>
              </div>
            </div>
            <div className="voucher">
              <div className="val">
                10%
                <small>khách quen</small>
              </div>
              <div className="bd">
                <div className="b">Giảm 10%, tối đa 100.000 đ</div>
                <div className="cap muted">Hóa đơn từ 500.000 đ · hạn 30/11/2026</div>
                <div className="cap mt-2">Quà cảm ơn khách hạng Bạc, Vàng tháng 11</div>
              </div>
            </div>
            <div className="voucher">
              <div className="val">
                1 đĩa
                <small>lên hạng</small>
              </div>
              <div className="bd">
                <div className="b">Tặng 1 Nem chua rán</div>
                <div className="cap muted">Hóa đơn từ 200.000 đ · hạn 31/12/2026</div>
              </div>
            </div>
          </div>
          <div className="banner mt-4">
            <Icon name="info" />
            <div className="grow">
              Mỗi hóa đơn dùng một ưu đãi: một voucher <b>hoặc</b> chương trình giảm giá của quán. Nếu cả hai cùng áp
              được, thu ngân áp mức có lợi hơn cho bạn; voucher chưa dùng vẫn ở trong ví.
            </div>
          </div>
          <h2 className="mt-6">Đổi điểm lấy voucher</h2>
          <div className="grid g2 mt-4">
            <div className="card">
              <div className="card-b row">
                <div className="voucher" style={{ gridTemplateColumns: "90px 1fr", border: "0", flex: "1" }}>
                  <div className="val" style={{ fontSize: "16px" }}>
                    50.000
                  </div>
                  <div className="bd">
                    <div className="b">Voucher 50.000 đ</div>
                    <div className="cap muted">100 điểm · hóa đơn từ 300.000 đ · dùng trong 30 ngày</div>
                  </div>
                </div>
                <button className="btn btn-primary btn-sm">Đổi ngay</button>
              </div>
            </div>
            <div className="card">
              <div className="card-b row">
                <div className="voucher" style={{ gridTemplateColumns: "90px 1fr", border: "0", flex: "1" }}>
                  <div className="val" style={{ fontSize: "16px" }}>
                    150.000
                  </div>
                  <div className="bd">
                    <div className="b">Voucher 150.000 đ</div>
                    <div className="cap muted">300 điểm · hóa đơn từ 800.000 đ</div>
                    <div className="errmsg mt-2">
                      <Icon name="alert-circle" />
                      Còn thiếu 30 điểm
                    </div>
                  </div>
                </div>
                <button className="btn btn-secondary btn-sm" disabled>
                  Đổi
                </button>
              </div>
            </div>
          </div>
          <p className="hint mt-3">
            Điểm bị trừ ngay khi đổi. Voucher gắn với tài khoản của bạn, dùng một lần, không chuyển cho người khác.
          </p>
        </div>
      </div>
    </>
  );
}
