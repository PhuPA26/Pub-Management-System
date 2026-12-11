import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { Icon, store } from "../shell";
import "./F1-8-1.css";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-1.html */
export const meta = { screen: "F1.8.1", frame: "site" };

export default function ScreenF1_8_1() {
  const { hash } = useLocation();
  const navigate = useNavigate();
  const [tab, setTab] = useState(hash === "#dang-nhap" ? "login" : "reg");
  const [forgot, setForgot] = useState(false);
  useEffect(() => { if (hash === "#dang-nhap") setTab("login"); }, [hash]);
  const segProps = (t) => ({ className: tab === t ? "on" : undefined, onClick: () => setTab(t) });
  /* Bản mô phỏng: đăng ký hoặc đăng nhập xong thì vào tài khoản của khách mẫu */
  const enter = () => { store.set("sq-member", "Anh Huy"); navigate("/man-hinh/F1-8-2"); };
  return (
    <>
      <div className={"site-in join" + (tab === "login" ? " is-login" : "")}>
        <div className="join-art">
          <div className="eyebrow" style={{ color: "var(--accent-500)" }}>
            Sông Quê Club
          </div>
          <h1>
            Thành viên quán <em>ưu đãi mỗi lần ghé</em>
          </h1>
          <ul>
            <li>
              <Icon name="coins" />
              10.000 đ được 1 điểm, đổi voucher ngay trên điện thoại
            </li>
            <li>
              <Icon name="cake" />
              Voucher sinh nhật giảm 15% trong cả tháng sinh
            </li>
            <li>
              <Icon name="key-round" />
              Đăng ký bằng số điện thoại và mật khẩu, không cần tải ứng dụng
            </li>
          </ul>
        </div>
        <div className="panel">
          <div className="panel-b" style={{ padding: "32px" }}>
            <div className="seg seg-full" id="tabs">
              <span {...segProps("reg")}>
                Đăng ký
              </span>
              <span {...segProps("login")}>Đăng nhập</span>
            </div>
            <div className="tab-reg">
              <h2 className="mt-6">Tạo tài khoản thành viên</h2>
              <p className="muted sm mt-2">
                Chỉ cần khi bạn muốn tích điểm và nhận voucher. Đặt bàn thì{" "}
                <Link to="/man-hinh/F1-8-4">không cần tài khoản</Link>.
              </p>
              <div className="stack mt-4">
                <div className="field">
                  <label>
                    Số điện thoại <span className="req">*</span>
                  </label>
                  <div className="row">
                    <div className="input grow">0987 654 321</div>
                    <button className="btn btn-secondary" type="button">
                      Gửi mã
                    </button>
                  </div>
                  <span className="hint">Mỗi số điện thoại chỉ có một tài khoản. Mã xác nhận gửi qua SMS.</span>
                </div>
                <div className="field">
                  <label>
                    Mã xác nhận <span className="req">*</span>
                  </label>
                  <div className="otp">
                    <span>4</span>
                    <span>8</span>
                    <span>2</span>
                    <span>0</span>
                    <span>1</span>
                    <span className="focus" />
                  </div>
                </div>
                <div className="banner b-info">
                  <Icon name="gift" />
                  <div className="grow">
                    Số này đã được tích <b>58 điểm</b> khi bạn thanh toán ngày 07/11. Tạo tài khoản xong là dùng được
                    ngay.
                  </div>
                </div>
                <div className="form-grid">
                  <div className="field c7">
                    <label>
                      Họ tên <span className="req">*</span>
                    </label>
                    <div className="input">Trần Minh Đức</div>
                  </div>
                  <div className="field c5">
                    <label>Ngày sinh</label>
                    <div className="input">05/09/1990</div>
                  </div>
                </div>
                <div className="field">
                  <label>
                    Mật khẩu <span className="req">*</span>
                  </label>
                  <div className="input">••••••••••</div>
                  <span className="hint">Ít nhất 8 ký tự, có cả chữ và số.</span>
                </div>
                <div className="field">
                  <label>
                    Nhập lại mật khẩu <span className="req">*</span>
                  </label>
                  <div className="input">••••••••••</div>
                </div>
                <span className="check on">Tôi đồng ý điều khoản thành viên và chính sách dữ liệu của quán</span>{" "}
                <button className="btn btn-primary btn-block btn-lg" type="button" onClick={enter}>
                  Tạo tài khoản
                </button>
              </div>
            </div>
            <div className="tab-login" id="dang-nhap">
              <h2 className="mt-6">Chào mừng bạn quay lại</h2>
              <p className="muted sm mt-2">Đăng nhập bằng số điện thoại và mật khẩu đã đăng ký.</p>
              <div className="stack mt-4">
                <div className="field">
                  <label>Số điện thoại</label>
                  <div className="input focus">0912 345 678</div>
                </div>
                <div className="field">
                  <label>Mật khẩu</label>
                  <div className="input">••••••••</div>
                </div>
                <div className="row between sm">
                  <span className="check on">Ghi nhớ đăng nhập</span>
                  <a href="#" id="forgot" onClick={(e) => { e.preventDefault(); setForgot(true); }}>
                    Quên mật khẩu?
                  </a>
                </div>
                <p className="hint" id="forgot-msg" style={{ display: forgot ? "block" : "none" }}>
                  Nhập số điện thoại, quán gửi mã xác nhận qua SMS để bạn đặt mật khẩu mới.
                </p>
                <button className="btn btn-primary btn-block btn-lg" type="button" onClick={enter}>
                  Đăng nhập
                </button>
                <p className="hint center">
                  Chưa có tài khoản?{" "}
                  <a href="#" onClick={(e) => { e.preventDefault(); setTab("reg"); }}>
                    Đăng ký thành viên
                  </a>{" "}
                  · Nhân viên quán? <Link to="/man-hinh/F1-0-1">Đăng nhập hệ thống</Link>
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
