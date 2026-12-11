import { useState } from "react";
import { Link } from "react-router-dom";
import { Icon, store, useSessionVersion } from "../shell";
import "./F1-8-4.css";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-4.html */
export const meta = { screen: "F1.8.4", frame: "site" };

export default function ScreenF1_8_4() {
  useSessionVersion();
  const member = store.get("sq-member");
  const [kind, setKind] = useState("vip");
  const [pk, setPk] = useState("sinh-nhat");
  const kindProps = (k) => ({ className: "opt-card" + (kind === k ? " on" : ""), onClick: () => setKind(k) });
  const pkProps = (k) => ({ className: "pk" + (pk === k ? " on" : ""), onClick: () => setPk(k) });
  return (
    <>
      <section
        className="page-hero"
        style={{
          backgroundImage:
            "url('https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=1800&q=70&auto=format&fit=crop')",
        }}
      >
        <div className="site-in" style={{ paddingBottom: "96px" }}>
          <div className="eyebrow" style={{ color: "var(--accent-500)" }}>
            Đặt bàn
          </div>
          <h1>Giữ chỗ trước, đến là có bàn</h1>
          <p>
            Không cần đăng nhập. Quán xác nhận qua điện thoại trong 15 phút trong giờ mở cửa; yêu cầu gửi ngoài giờ được
            xử lý lúc 10:00 hôm sau.
          </p>
        </div>
      </section>
      <div className={"site-in bk" + (kind === "vip" ? " is-vip" : "")} id="bk">
        <div className="panel">
          <div className="panel-b" style={{ padding: "28px" }}>
            <div className="banner b-info" id="who-guest" style={member ? { display: "none" } : undefined}>
              <Icon name="user-round" />
              <div className="grow">
                Bạn đang đặt bàn với tư cách <b>khách</b>.{" "}
                <Link to="/man-hinh/F1-8-1#dang-nhap">Đăng nhập thành viên</Link> để tự điền thông tin và tích điểm khi
                thanh toán.
              </div>
            </div>
            <div className="banner b-success" id="who-member" style={{ display: member ? "flex" : "none" }}>
              <Icon name="badge-check" />
              <div className="grow">
                Đặt bằng tài khoản <b>Nguyễn Quang Huy</b> · Hạng Bạc. Thông tin liên hệ đã được điền sẵn.
              </div>
            </div>
            <h2 className="sec-h mt-6">
              <span>1</span>
              Chọn loại chỗ
            </h2>
            <div className="grid g2 mt-3" id="kind">
              <div {...kindProps("thuong")}>
                <Icon name="armchair" />
                <div>
                  <b>Bàn thường</b>
                  <small>Tầng 1 hoặc sân vườn, 2–12 khách</small>
                </div>
              </div>
              <div {...kindProps("vip")}>
                <Icon name="door-open" />
                <div>
                  <b>Phòng VIP tầng 2</b>
                  <small>10–20 khách, nhận trang trí tiệc</small>
                </div>
              </div>
            </div>
            <h2 className="sec-h mt-6">
              <span>2</span>
              Thời gian và số khách
            </h2>
            <div className="form-grid mt-3">
              <div className="field c5">
                <label>
                  Ngày <span className="req">*</span>
                </label>
                <div className="select">T7 · 28/11/2026</div>
              </div>
              <div className="field c3">
                <label>
                  Giờ đến <span className="req">*</span>
                </label>
                <div className="select">19:00</div>
              </div>
              <div className="field c4">
                <label>
                  Số khách <span className="req">*</span>
                </label>
                <span className="stepper" style={{ width: "100%", justifyContent: "space-between" }}>
                  <span>−</span>
                  <b>10</b>
                  <span>+</span>
                </span>
              </div>
              <div className="field c12" id="zone">
                <label>Khu vực mong muốn</label>
                <div className="opt-row">
                  <span className="chip">Tầng 1</span>
                  <span className="chip">Sân vườn</span>
                  <span className="chip on">Phòng VIP</span>
                  <span className="chip">Quán xếp giúp</span>
                </div>
                <span className="hint">Quán chọn bàn cụ thể khi xác nhận. Giờ đến phải sau lúc gửi ít nhất 1 giờ.</span>
              </div>
            </div>
            <div className="vip-only">
              <h2 className="sec-h mt-6">
                <span>3</span>
                Trang trí phòng{" "}
                <span
                  className="cap muted"
                  style={{ background: "none", color: "var(--text-muted)", width: "auto", fontWeight: "500" }}
                >
                  không bắt buộc
                </span>
              </h2>
              <div className="grid g3 mt-3" id="pk">
                <div {...pkProps("co-ban")}>
                  <b>Cơ bản</b>
                  <div className="p">300.000 đ</div>
                  <small>Đặt trước ít nhất 4 giờ</small>
                </div>
                <div {...pkProps("sinh-nhat")}>
                  <b>Sinh nhật</b>
                  <div className="p">800.000 đ</div>
                  <small>Bóng, chữ, bàn bánh · đặt trước 24 giờ</small>
                </div>
                <div {...pkProps("su-kien")}>
                  <b>Sự kiện</b>
                  <div className="p">1.500.000 đ</div>
                  <small>Backdrop, âm thanh · đặt trước 48 giờ</small>
                </div>
              </div>
              <div className="field mt-3">
                <label>Yêu cầu trang trí</label>
                <div className="textarea">Chữ "Happy Birthday Linh", bóng màu hồng và trắng</div>
              </div>
              <div className="banner b-warning mt-3">
                <Icon name="wallet" />
                <div className="grow">
                  Đặt cọc <b>400.000 đ</b> (50% phí trang trí) tại quầy hoặc chuyển khoản sau khi quán xác nhận. Hủy
                  trước giờ hẹn từ 24 giờ được hoàn đủ cọc; hủy muộn hơn hoặc không đến thì quán giữ cọc.
                </div>
              </div>
            </div>
            <h2 className="sec-h mt-6">
              <span id="n4">{kind === "vip" ? "4" : "3"}</span>
              Thông tin liên hệ
            </h2>
            <div className="form-grid mt-3">
              <div className="field c6">
                <label>
                  Họ tên <span className="req">*</span>
                </label>
                <div className="input">Nguyễn Quang Huy</div>
              </div>
              <div className="field c6">
                <label>
                  Số điện thoại <span className="req">*</span>
                </label>
                <div className="input">0912 345 678</div>
              </div>
              <div className="field c12">
                <label>Ghi chú cho quán</label>
                <div className="textarea">
                  <span className="ph-t">Ví dụ: có người già, cần chỗ để xe ô tô</span>
                </div>
              </div>
            </div>
            <button className="btn btn-primary btn-block btn-xl mt-6">
              <Icon name="send" />
              Gửi yêu cầu đặt bàn
            </button>
            <p className="hint center mt-2">Bấm gửi là bạn đồng ý để quán gọi điện xác nhận theo số điện thoại trên.</p>
          </div>
        </div>
        <aside className="stack-lg">
          <div className="panel">
            <div className="panel-b">
              <h3>Đặt bàn của bạn</h3>
              <p className="sm muted mt-2">
                Nhập số điện thoại đã dùng khi đặt để xem trạng thái. Hủy cần mã xác nhận gửi về số đó.
              </p>
              <div className="row mt-3">
                <div className="input grow">0912 345 678</div>
                <button className="btn btn-secondary">Tra cứu</button>
              </div>
              <div className="list mt-4">
                <div className="li">
                  <div className="t1">
                    <span>28/11 · 19:00 · 10 khách</span>
                    <span className="tag s-warning">Chờ xác nhận</span>
                  </div>
                  <div className="t2">
                    Phòng VIP · trang trí Sinh nhật · <a href="#">Hủy yêu cầu</a>
                  </div>
                </div>
                <div className="li">
                  <div className="t1">
                    <span>21/11 · 19:30 · 6 khách</span>
                    <span className="tag s-success">Đã xác nhận</span>
                  </div>
                  <div className="t2">
                    Sân vườn · bàn S04 · <a href="#">Hủy đặt</a>
                  </div>
                </div>
                <div className="li">
                  <div className="t1 muted">
                    <span>07/11 · 18:30 · 4 khách</span>
                    <span className="tag s-neutral">Đã đến</span>
                  </div>
                  <div className="t2">Tầng 1</div>
                </div>
              </div>
            </div>
          </div>
          <div className="panel">
            <div className="panel-b stack">
              <div className="row">
                <Icon name="clock-3" className="success-t" />
                <div>
                  <b>Mở cửa 10:00 – 24:00</b>
                  <div className="sm muted">Tất cả các ngày trong tuần</div>
                </div>
              </div>
              <div className="row">
                <Icon name="phone-call" className="success-t" />
                <div>
                  <b>0123 456 789</b>
                  <div className="sm muted">Gọi đặt bàn gấp trong vòng 1 giờ</div>
                </div>
              </div>
              <div className="row">
                <Icon name="hourglass" className="success-t" />
                <div>
                  <b>Giữ bàn 15 phút</b>
                  <div className="sm muted">Quá giờ hẹn 15 phút bàn được nhường cho khách khác</div>
                </div>
              </div>
            </div>
          </div>
        </aside>
      </div>
    </>
  );
}
