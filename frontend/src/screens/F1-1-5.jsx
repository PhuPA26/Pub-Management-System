import { useState } from "react";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-1-5.html */
export const meta = { screen: "F1.1.5", persona: "qlA", day: "Thứ Năm 12/11/2026", time: "10:15" };

/* Danh sách đặt phòng VIP sắp tới; dòng "online" là yêu cầu khách gửi từ F1.8.4 (QT-KQ-07) */
const DANH_SACH = [
  { ma: "DP-20261110-07", t: "P02 · CN 15/11 · 19:00", d: "Anh Huy · 12 khách · decor Sinh nhật", tag: ["s-info", "Chờ đến"] },
  { ma: "DP-20261109-03", t: "P03 · T7 14/11 · 19:00", d: "Tiệc lớp 12A · 12 khách · decor Sinh nhật YCD-20261112-09", tag: ["s-info", "Chờ đến"] },
  { ma: "online", t: "Phòng VIP · T7 28/11 · 19:00", d: "Nguyễn Quang Huy · 10 khách · decor Sinh nhật · gửi online", tag: ["s-warning", "Chờ xác nhận"] },
];
/* Sức chứa phòng VIP 10–12 chỗ (tổng quan §2; P02 12 chỗ như mẫu 06) */
const PHONG = [["P01", 12], ["P02", 12], ["P03", 12], ["P04", 12]];

function XacNhanOnline() {
  const [phong, setPhong] = useState("P01");
  const [lyDo, setLyDo] = useState("");
  const [tuChoi, setTuChoi] = useState(false);
  const [kq, setKq] = useState("");
  if (kq)
    return (
      <div className={"banner " + (kq.startsWith("Đã xác nhận") ? "b-success" : "b-warning")}>
        <Icon name={kq.startsWith("Đã xác nhận") ? "check-circle-2" : "alert-triangle"} />
        <div className="grow">{kq}</div>
      </div>
    );
  return (
    <div className="card">
      <div className="card-h">
        <div>
          <h2>Yêu cầu phòng VIP gửi online</h2>
          <div className="sm muted">Nguyễn Quang Huy · 0912 345 678 · thành viên Bạc · gửi 20:05 11/11</div>
        </div>
        <span className="tag s-warning">Chờ xác nhận</span>
      </div>
      <div className="card-b stack">
        <dl className="kv">
          <dt>Giờ hẹn</dt><dd>19:00 Thứ Bảy 28/11/2026</dd>
          <dt>Số khách</dt><dd>10</dd>
          <dt>Decor</dt><dd>Gói Sinh nhật 800.000 đ · cọc 400.000 đ sau khi xác nhận</dd>
        </dl>
        <div className="field">
          <label htmlFor="xn-phong">Chọn phòng <span className="req">*</span></label>
          <select id="xn-phong" className="input" value={phong} onChange={(e) => setPhong(e.target.value)}>
            {PHONG.map(([p, n]) => <option key={p} value={p}>{p} · {n} chỗ</option>)}
          </select>
          <span className="hint">Phòng trùng khung chuẩn bị decor đến giờ hẹn + 2 giờ thì máy chủ chặn khi lưu.</span>
        </div>
        {tuChoi && (
          <div className="field">
            <label htmlFor="xn-ly-do">Lý do từ chối <span className="req">*</span></label>
            <textarea id="xn-ly-do" className="textarea" value={lyDo} onChange={(e) => setLyDo(e.target.value)} placeholder="Ví dụ: cả 4 phòng đã kín tối 28/11" />
          </div>
        )}
      </div>
      <div className="card-f">
        {tuChoi ? (
          <>
            <button className="btn btn-text" onClick={() => setTuChoi(false)}>Thôi</button>
            <button className="btn btn-danger" disabled={!lyDo.trim()} onClick={() => setKq(`Đã từ chối yêu cầu: ${lyDo.trim()}. Khách nhận thông báo qua số điện thoại và trên trang đặt bàn.`)}>Gửi từ chối</button>
          </>
        ) : (
          <>
            <button className="btn btn-danger-o" onClick={() => setTuChoi(true)}>Từ chối</button>
            <button className="btn btn-primary" onClick={() => setKq(`Đã xác nhận ${phong} lúc 19:00 28/11 cho Nguyễn Quang Huy. Lập yêu cầu decor chờ cọc 400.000 đ, hạn cọc theo gói.`)}>
              <Icon name="check" />
              Xác nhận, giữ {phong}
            </button>
          </>
        )}
      </div>
    </div>
  );
}

function PhieuMoi() {
  const [f, setF] = useState({ ten: "", sdt: "", phong: "P01", ngay: "", gio: "19:00", soKhach: 10 });
  const [xong, setXong] = useState(false);
  const set = (k) => (e) => setF((x) => ({ ...x, [k]: e.target.value }));
  const sucChua = Object.fromEntries(PHONG)[f.phong];
  const hopLe = f.ten.trim() && /^0\d{9}$/.test(f.sdt.replace(/\D/g, "")) && f.ngay && f.soKhach > 0 && f.soKhach <= sucChua;
  if (xong)
    return (
      <div className="banner b-success">
        <Icon name="check-circle-2" />
        <div className="grow">Đã lập đặt phòng {f.phong} cho {f.ten} lúc {f.gio} {f.ngay.split("-").reverse().join("/")}. Thêm decor trên phiếu nếu khách cần.</div>
      </div>
    );
  return (
    <div className="card">
      <div className="card-h"><h2>Lập đặt phòng VIP mới</h2></div>
      <div className="card-b form-grid">
        <div className="field c4"><label>Khách <span className="req">*</span></label><input className="input" value={f.ten} onChange={set("ten")} /></div>
        <div className="field c4"><label>Số điện thoại <span className="req">*</span></label><input className="input" inputMode="tel" value={f.sdt} onChange={set("sdt")} /></div>
        <div className="field c4">
          <label>Phòng <span className="req">*</span></label>
          <select className="input" value={f.phong} onChange={set("phong")}>{PHONG.map(([p, n]) => <option key={p} value={p}>{p} · {n} chỗ</option>)}</select>
        </div>
        <div className="field c4"><label>Ngày hẹn <span className="req">*</span></label><input className="input" type="date" min="2026-11-12" value={f.ngay} onChange={set("ngay")} /></div>
        <div className="field c4"><label>Giờ hẹn <span className="req">*</span></label><input className="input" type="time" value={f.gio} onChange={set("gio")} /></div>
        <div className="field c4">
          <label>Số khách <span className="req">*</span></label>
          <input className="input num" type="number" min="1" value={f.soKhach} onChange={(e) => setF((x) => ({ ...x, soKhach: +e.target.value }))} />
          {f.soKhach > sucChua && <span className="errmsg"><Icon name="alert-circle" />{f.phong} chỉ có {sucChua} chỗ.</span>}
        </div>
      </div>
      <div className="card-f">
        <span className="grow" />
        <button className="btn btn-primary" disabled={!hopLe} onClick={() => setXong(true)}>Lập đặt phòng</button>
      </div>
    </div>
  );
}

export default function ScreenF1_1_5() {
  const [xem, setXem] = useState(DANH_SACH[0].ma);
  const danhSach = (
    <div className="card">
      <div className="card-h">
        <h3>Đặt phòng VIP sắp tới</h3>
        <button className="btn btn-secondary btn-sm" onClick={() => setXem("moi")}>
          <Icon name="plus" />
          Lập đặt phòng mới
        </button>
      </div>
      <div className="list">
        {DANH_SACH.map((x) => (
          <button type="button" key={x.ma} className={"li" + (xem === x.ma ? " on" : "")} style={{ textAlign: "left", width: "100%", border: 0, background: "none", font: "inherit", cursor: "pointer" }} onClick={() => setXem(x.ma)}>
            <div className="t1"><span>{x.t}</span><span className={"tag " + x.tag[0]}>{x.tag[1]}</span></div>
            <div className="t2">{x.ma === "online" ? "" : x.ma + " · "}{x.d}</div>
          </button>
        ))}
      </div>
    </div>
  );
  if (xem !== DANH_SACH[0].ma)
    return (
      <>
        <header className="ph">
          <div>
            <h1>Đặt phòng VIP và yêu cầu decor</h1>
            <p className="ctx">Quản lý ca lập, sửa đặt phòng P01–P04 và xác nhận yêu cầu phòng VIP gửi online</p>
          </div>
        </header>
        <div className="content">
          <div className="split-r">
            {xem === "online" ? <XacNhanOnline /> : xem === "moi" ? <PhieuMoi /> : (
              <div className="card"><div className="card-b sm muted">Phiếu {xem}: mở chi tiết cần dữ liệu từ máy chủ; bản mô phỏng có chi tiết của DP-20261110-07.</div></div>
            )}
            {danhSach}
          </div>
        </div>
      </>
    );
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Đặt phòng VIP › <b>DP-20261110-07</b>
          </div>
          <h1 className="mt-2">Phòng P02 · Chủ nhật 15/11/2026 · 19:00</h1>
          <p className="ctx">Tiếp nhận 14:20 ngày 10/11/2026 qua điện thoại · yêu cầu decor YCD-20261110-07</p>
        </div>
        <div className="acts">
          <span className="tag s-info">Đặt phòng · Chờ đến</span>
          <span className="tag s-info">Decor · Đã xác nhận</span>
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="stack-lg">
            <div className="card">
              <div className="card-b">
                <div className="fs">
                  <div className="fs-t">Đặt phòng</div>
                </div>
                <div className="form-grid">
                  <div className="field c4">
                    <label>
                      Khách <span className="req">*</span>
                    </label>
                    <input className="input" defaultValue="Anh Huy" />
                  </div>
                  <div className="field c4">
                    <label>
                      Số điện thoại <span className="req">*</span>
                    </label>
                    <input className="input" defaultValue="0912 345 678" />
                  </div>
                  <div className="field c4">
                    <label>
                      Phòng <span className="req">*</span>
                    </label>
                    <div className="select">P02 · 12 chỗ</div>
                  </div>
                  <div className="field c4">
                    <label>
                      Ngày hẹn <span className="req">*</span>
                    </label>
                    <input className="input" defaultValue="15/11/2026" />
                  </div>
                  <div className="field c4">
                    <label>
                      Giờ hẹn <span className="req">*</span>
                    </label>
                    <div className="select">19:00</div>
                  </div>
                  <div className="field c4">
                    <label>
                      Số khách <span className="req">*</span>
                    </label>
                    <span className="stepper">
                      <span>−</span>
                      <b>12</b>
                      <span>+</span>
                    </span>
                  </div>
                </div>
                <p className="hint mt-2">
                  P02 bị chặn đặt trùng từ 17:30 (bắt đầu chuẩn bị decor) đến 21:00 (giờ hẹn + 2 giờ).
                </p>
              </div>
            </div>
            <div className="card">
              <div className="card-b">
                <div className="row between">
                  <div className="fs" style={{ margin: "0" }}>
                    <div className="fs-t">Yêu cầu decor</div>
                  </div>
                  <span className="row sm">
                    <span className="toggle on" />
                    Có decor
                  </span>
                </div>
                <div className="form-grid mt-3">
                  <div className="field c12">
                    <label>
                      Gói decor <span className="req">*</span>
                    </label>
                    <div className="opt-row" style={{ flexDirection: "column", alignItems: "flex-start" }}>
                      <span className="chip">Cơ bản · 300.000 đ · trước 4 giờ</span>
                      <span className="chip on">Sinh nhật · 800.000 đ · trước 24 giờ</span>
                      <span className="chip">Sự kiện · 1.500.000 đ · trước 48 giờ</span>
                    </div>
                    <span className="hint success-t">Đặt trước hơn 5 ngày, đủ tối thiểu 24 giờ của gói Sinh nhật.</span>
                  </div>
                  <div className="field c6">
                    <label>Dịp</label>
                    <input className="input" defaultValue="Sinh nhật 30 tuổi" />
                  </div>
                  <div className="field c6">
                    <label>Màu chủ đạo</label>
                    <input className="input" defaultValue="Xanh dương và trắng" />
                  </div>
                  <div className="field c12">
                    <label>Chữ thể hiện</label>
                    <input className="input" defaultValue="HAPPY BIRTHDAY MINH ANH" />
                  </div>
                  <div className="field c12">
                    <label>Ghi chú</label>
                    <textarea className="textarea" defaultValue="Khách mang bánh kem tới lúc 18:45, quán bảo quản tủ mát và mang ra lúc 20:00 kèm nến." />
                  </div>
                </div>
                <div className="row between mt-4">
                  <h4>Phụ kiện thêm</h4>
                  <button className="btn btn-secondary btn-sm">
                    <Icon name="plus" />
                    Thêm phụ kiện
                  </button>
                </div>
                <div className="tbl-wrap mt-2">
                  <table className="tbl">
                    <thead>
                      <tr>
                        <th>Phụ kiện</th>
                        <th className="num">SL</th>
                        <th className="num">Đơn giá</th>
                        <th>Nguồn giá</th>
                        <th className="num">Thành tiền</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr>
                        <td className="b">Bóng số "30" cỡ lớn</td>
                        <td className="num">1</td>
                        <td className="num">100.000 đ</td>
                        <td>
                          <span className="tag s-success">Bảng giá</span>
                        </td>
                        <td className="num">100.000 đ</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
                <p className="hint mt-2">
                  Phụ kiện ngoài bảng giá chuyển sang hàng chờ chủ quán duyệt; yêu cầu chỉ xác nhận được khi không còn
                  dòng chờ.
                </p>
              </div>
            </div>
          </div>
          <div className="stack-lg">
            <div className="card">
              <div className="card-b">
                <h3>Phí và cọc</h3>
                <div className="totals mt-3">
                  <div className="ln">
                    <span>Gói Sinh nhật</span>
                    <span>800.000 đ</span>
                  </div>
                  <div className="ln">
                    <span>Phụ kiện thêm</span>
                    <span>100.000 đ</span>
                  </div>
                  <div className="ln sum">
                    <span>Phí decor</span>
                    <span>900.000 đ</span>
                  </div>
                  <div className="ln">
                    <span>Tiền cọc 50%</span>
                    <b>450.000 đ</b>
                  </div>
                  <div className="ln">
                    <span>Hạn cọc</span>
                    <span>14:20 11/11/2026</span>
                  </div>
                  <div className="ln">
                    <span>Phiếu thu cọc</span>
                    <span>
                      TC-20261110-01 <span className="tag s-info">Đang giữ</span>
                    </span>
                  </div>
                </div>
                <div className="banner mt-3">
                  <Icon name="info" />
                  <div className="grow">
                    Hủy từ 19:00 14/11 trở về trước: hoàn đủ cọc. Sau mốc đó hoặc khách không đến: quán giữ cọc.
                  </div>
                </div>
              </div>
            </div>
            <div className="card">
              <div className="card-b">
                <h3>Lịch sử thay đổi</h3>
                <div className="history mt-3">
                  <div className="ev">
                    <div className="t">12/11/2026 10:15 · Bùi Thanh Sơn</div>
                    Đổi màu chủ đạo từ hồng sang xanh dương và trắng · phí không đổi
                  </div>
                  <div className="ev">
                    <div className="t">10/11/2026 15:05 · Vũ Thị Ngân</div>
                    Thu cọc 450.000 đ chuyển khoản · decor Đã xác nhận
                  </div>
                  <div className="ev">
                    <div className="t">10/11/2026 14:20 · Bùi Thanh Sơn</div>
                    Lập đặt phòng, decor Chờ cọc
                  </div>
                </div>
              </div>
            </div>
            <div className="card">
              <div className="card-b stack">
                <button className="btn btn-primary btn-block">Lưu thay đổi</button>{" "}
                <button className="btn btn-secondary btn-block">
                  <Icon name="phone-off" />
                  Ghi nhận khách hủy
                </button>{" "}
                <button className="btn btn-danger-o btn-block is-disabled" disabled title="Mở sau 20:00 15/11">
                  Xác nhận Không đến
                </button>
                <p className="hint">
                  "Không đến" chỉ bấm được sau giờ hẹn + 60 phút (20:00 15/11) và sau khi đã liên hệ khách.
                </p>
              </div>
            </div>
            {danhSach}
          </div>
        </div>
      </div>
    </>
  );
}
