import { useState } from "react";
import { Link } from "react-router-dom";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-2.html */
export const meta = { screen: "F1.8.2", frame: "site", member: "Anh Huy" };

/* Hóa đơn gắn tài khoản, khớp sổ điểm (1 điểm / 10.000 đ) */
const HOA_DON = [
  { so: "HD-20261114-0028", ngay: "14/11/2026", cho: "Sân", tien: "642.000 đ", diem: "+64" },
  { so: "HD-20261107-0031", ngay: "07/11/2026", cho: "Tầng 1", tien: "1.036.000 đ", diem: "+103" },
  { so: "HD-20261024-0018", ngay: "24/10/2026", cho: "Phòng P03", tien: "1.630.000 đ", diem: "+163", ghi: "kèm phí trang trí, không tính điểm phần này" },
];

function DoiMatKhau({ onXong }) {
  const [cu, setCu] = useState("");
  const [moi, setMoi] = useState("");
  const [lai, setLai] = useState("");
  const loi = !moi ? "" : moi.length < 8 ? "Mật khẩu mới cần ít nhất 8 ký tự." : lai && lai !== moi ? "Nhập lại không khớp." : moi === cu ? "Mật khẩu mới phải khác mật khẩu hiện tại." : "";
  const [xong, setXong] = useState(false);
  if (xong)
    return (
      <div className="banner b-success">
        <Icon name="check-circle-2" />
        <div className="grow">Đã đổi mật khẩu. Lần đăng nhập sau dùng mật khẩu mới.</div>
        <button className="btn btn-text btn-sm" onClick={onXong}>Đóng</button>
      </div>
    );
  return (
    <div className="form-grid">
      <div className="field c4">
        <label>Mật khẩu hiện tại <span className="req">*</span></label>
        <input className="input" type="password" value={cu} onChange={(e) => setCu(e.target.value)} />
      </div>
      <div className="field c4">
        <label>Mật khẩu mới <span className="req">*</span></label>
        <input className="input" type="password" value={moi} onChange={(e) => setMoi(e.target.value)} />
      </div>
      <div className="field c4">
        <label>Nhập lại mật khẩu mới <span className="req">*</span></label>
        <input className="input" type="password" value={lai} onChange={(e) => setLai(e.target.value)} />
      </div>
      {loi && (
        <p className="errmsg c12">
          <Icon name="alert-circle" />
          {loi}
        </p>
      )}
      <div className="c12 row">
        <span className="grow" />
        <button className="btn btn-text" onClick={onXong}>Hủy</button>
        <button className="btn btn-primary" disabled={!cu || !moi || lai !== moi || !!loi} onClick={() => setXong(true)}>
          Đổi mật khẩu
        </button>
      </div>
    </div>
  );
}

function XoaTaiKhoan({ onXong }) {
  const [mk, setMk] = useState("");
  const [hieu, setHieu] = useState(false);
  const [xong, setXong] = useState(false);
  if (xong)
    return (
      <div className="banner b-danger">
        <Icon name="user-x" />
        <div className="grow">Đã gửi yêu cầu xóa tài khoản. Điểm và voucher bị hủy; hóa đơn cũ được giữ nhưng bỏ gắn số điện thoại.</div>
      </div>
    );
  return (
    <div>
      <div className="banner b-warning">
        <Icon name="alert-triangle" />
        <div className="grow">
          Xóa tài khoản sẽ hủy toàn bộ <b>270 điểm</b> và <b>3 voucher</b>. Hóa đơn cũ được giữ nhưng không còn gắn với
          số điện thoại của bạn.
        </div>
      </div>
      <div className="form-grid mt-3">
        <div className="field c6">
          <label>Nhập mật khẩu để xác nhận <span className="req">*</span></label>
          <input className="input" type="password" value={mk} onChange={(e) => setMk(e.target.value)} />
        </div>
        <label className="c12 row sm">
          <input type="checkbox" checked={hieu} onChange={(e) => setHieu(e.target.checked)} /> Tôi hiểu điểm và voucher sẽ mất, không khôi phục được
        </label>
        <div className="c12 row">
          <span className="grow" />
          <button className="btn btn-text" onClick={onXong}>Giữ tài khoản</button>
          <button className="btn btn-danger" disabled={!mk || !hieu} onClick={() => setXong(true)}>
            Xóa tài khoản
          </button>
        </div>
      </div>
    </div>
  );
}

export default function ScreenF1_8_2() {
  const [tab, setTab] = useState("diem");
  const [mo, setMo] = useState("");
  const chon = (k) => (e) => {
    e.preventDefault();
    setMo(k);
  };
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
            <a href="#doi-mat-khau" className={mo === "doi-mk" ? "on" : undefined} onClick={chon("doi-mk")}>
              <Icon name="key-round" />
              Đổi mật khẩu
            </a>{" "}
            <a href="#xoa-tai-khoan" style={{ color: "var(--danger)" }} onClick={chon("xoa")}>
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
          {mo && (
            <div className="card mb-4" style={{ marginBottom: "16px" }}>
              <div className="card-h">
                <h3>{mo === "doi-mk" ? "Đổi mật khẩu" : "Xóa tài khoản"}</h3>
              </div>
              <div className="card-b">
                {mo === "doi-mk" ? <DoiMatKhau onXong={() => setMo("")} /> : <XoaTaiKhoan onXong={() => setMo("")} />}
              </div>
            </div>
          )}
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
                <button className={"tab" + (tab === "diem" ? " on" : "")} onClick={() => setTab("diem")}>Sổ điểm</button>
                <button className={"tab" + (tab === "hd" ? " on" : "")} onClick={() => setTab("hd")}>Hóa đơn</button>
              </div>
            </div>
            {tab === "hd" ? (
              <div className="card-b">
                <div className="tbl-wrap">
                  <table className="tbl">
                    <thead>
                      <tr>
                        <th>Ngày</th>
                        <th>Số hóa đơn</th>
                        <th>Chỗ ngồi</th>
                        <th className="num">Thanh toán</th>
                        <th className="num">Điểm</th>
                      </tr>
                    </thead>
                    <tbody>
                      {HOA_DON.map((h) => (
                        <tr key={h.so}>
                          <td>{h.ngay}</td>
                          <td className="b">
                            {h.so} {h.ghi && <div className="cap muted">{h.ghi}</div>}
                          </td>
                          <td>{h.cho}</td>
                          <td className="num">{h.tien}</td>
                          <td className="num success-t b">{h.diem}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <p className="hint mt-3">Chỉ hiện hóa đơn đã gắn số điện thoại của bạn trong 12 tháng.</p>
              </div>
            ) : (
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
                      <td>Hóa đơn HD-20261114-0028 · Sân</td>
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
            )}
          </div>
        </div>
      </div>
    </>
  );
}
