import { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Icon, store, useSessionVersion } from "../shell";
import "./F1-8-4.css";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-4.html */
export const meta = { screen: "F1.8.4", frame: "site" };

/* Gói trang trí (F1.1.9); cọc = 50% phí gói (QT-BG-11) */
const GOI = { "co-ban": ["Cơ bản", 300000], "sinh-nhat": ["Sinh nhật", 800000], "su-kien": ["Sự kiện", 1500000] };
const KHU = { thuong: ["Tầng 1", "Sân", "Quán xếp giúp"], vip: ["Phòng VIP"] };
/* Thành viên mẫu đang đăng nhập; khi có backend lấy từ phiên thành viên */
const THANH_VIEN = { ten: "Nguyễn Quang Huy", sdt: "0912 345 678" };
const DAT_CUA_THANH_VIEN = [
  { t: "28/11 · 19:00 · 10 khách", tag: ["s-warning", "Chờ xác nhận"], d: "Phòng VIP · trang trí Sinh nhật", huy: "Hủy yêu cầu" },
  { t: "21/11 · 19:30 · 6 khách", tag: ["s-success", "Đã xác nhận"], d: "Sân · bàn S04", huy: "Hủy đặt" },
  { t: "07/11 · 18:30 · 4 khách", tag: ["s-neutral", "Đã đến"], d: "Tầng 1", cu: true },
];
/* Giờ đến trong giờ mở cửa 10:00–24:00, mỗi 30 phút, đến muộn nhất 22:30 */
const GIO =Array.from({ length: 26 }, (_, i) => String(10 + Math.floor(i / 2)).padStart(2, "0") + (i % 2 ? ":30" : ":00"));
const dong = (n) => n.toLocaleString("vi-VN") + " đ";
const chuSo = (s) => s.replace(/\D/g, "");

export default function ScreenF1_8_4() {
  useSessionVersion();
  const member = store.get("sq-member");
  /* Mang sang từ form "Đặt bàn nhanh" ở trang chủ (nếu có) */
  const tuTrangChu = useLocation().state || {};
  const batDauThuong = KHU.thuong.includes(tuTrangChu.khu);
  const [kind, setKindRaw] = useState(batDauThuong ? "thuong" : "vip");
  const [pk, setPk] = useState("sinh-nhat");
  const [khu, setKhu] = useState(batDauThuong ? tuTrangChu.khu : "Phòng VIP");
  const [ngay, setNgay] = useState(tuTrangChu.ngay || "2026-11-28");
  const [gio, setGio] = useState(tuTrangChu.gio || "19:00");
  const [soKhach, setSoKhach] = useState(tuTrangChu.soKhach || 10);
  const [minK, maxK] = kind === "vip" ? [10, 12] : [2, 12];
  const khachNgoaiKhoang = soKhach < minK || soKhach > maxK;
  /* Đổi loại chỗ thì khu vực mong muốn đổi theo, không giữ "Phòng VIP" cho bàn thường */
  const setKind = (k) => { setKindRaw(k); setKhu(KHU[k][KHU[k].length - 1]); };
  const kindProps = (k) => ({ className: "opt-card" + (kind === k ? " on" : ""), onClick: () => setKind(k) });
  /* Bấm lại gói đang chọn để bỏ trang trí (trang trí không bắt buộc) */
  const pkProps = (k) => ({ className: "pk" + (pk === k ? " on" : ""), onClick: () => setPk((cur) => (cur === k ? null : k)) });
  const coc = pk ? GOI[pk][1] / 2 : 0;
  /* Khách vãng lai tự nhập; chỉ thành viên đã đăng nhập mới được điền sẵn */
  const [ten, setTen] = useState(member ? THANH_VIEN.ten : "");
  const [sdt, setSdt] = useState(member ? THANH_VIEN.sdt : "");
  const [sdtTra, setSdtTra] = useState(member ? THANH_VIEN.sdt : "");
  const [daTra, setDaTra] = useState(!!member);
  /* Hủy đặt bàn: gửi mã SMS về số đã đặt rồi nhập mã (gửi và kiểm mã là việc của máy chủ) */
  const [huy, setHuy] = useState(null);
  const [maHuy, setMaHuy] = useState("");
  const [daHuy, setDaHuy] = useState({});
  const ketQuaTra = daTra && chuSo(sdtTra) === chuSo(THANH_VIEN.sdt) ? DAT_CUA_THANH_VIEN : [];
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
                Đặt bằng tài khoản <b>{THANH_VIEN.ten}</b> · Hạng Bạc. Thông tin liên hệ đã được điền sẵn.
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
                  <small>Tầng 1 hoặc sân, 2–12 khách</small>
                </div>
              </div>
              <div {...kindProps("vip")}>
                <Icon name="door-open" />
                <div>
                  <b>Phòng VIP tầng 2</b>
                  <small>10–12 khách, nhận trang trí tiệc</small>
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
                <input className="input" type="date" min="2026-11-14" value={ngay} onChange={(e) => setNgay(e.target.value)} />
              </div>
              <div className="field c3">
                <label>
                  Giờ đến <span className="req">*</span>
                </label>
                <select className="input" value={gio} onChange={(e) => setGio(e.target.value)}>
                  {GIO.map((g) => <option key={g}>{g}</option>)}
                </select>
              </div>
              <div className="field c4">
                <label>
                  Số khách <span className="req">*</span>
                </label>
                <span className="stepper" style={{ width: "100%", justifyContent: "space-between" }}>
                  <button type="button" aria-label="Bớt 1 khách" onClick={() => setSoKhach((n) => Math.max(1, n - 1))}>−</button>
                  <b>{soKhach}</b>
                  <button type="button" aria-label="Thêm 1 khách" onClick={() => setSoKhach((n) => n + 1)}>+</button>
                </span>
                {khachNgoaiKhoang && (
                  <span className="errmsg">
                    <Icon name="alert-circle" />
                    {kind === "vip" ? "Phòng VIP nhận 10–12 khách; đông hơn hãy gọi hotline." : "Bàn thường nhận 2–12 khách; đông hơn hãy chọn phòng VIP hoặc gọi hotline."}
                  </span>
                )}
              </div>
              <div className="field c12" id="zone">
                <label>Khu vực mong muốn</label>
                <div className="opt-row">
                  {KHU[kind].map((k) => (
                    <button type="button" key={k} className={"chip" + (khu === k ? " on" : "")} onClick={() => setKhu(k)}>{k}</button>
                  ))}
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
                <textarea className="textarea" defaultValue="Chữ &quot;Happy Birthday Linh&quot;, bóng màu hồng và trắng" />
              </div>
              {pk ? (
                <div className="banner b-warning mt-3">
                  <Icon name="wallet" />
                  <div className="grow">
                    Gói {GOI[pk][0]} {dong(GOI[pk][1])}. Đặt cọc <b>{dong(coc)}</b> (50% phí trang trí) tại quầy hoặc chuyển
                    khoản sau khi quán xác nhận. Hủy trước giờ hẹn từ 24 giờ được hoàn đủ cọc; hủy muộn hơn hoặc không đến thì
                    quán giữ cọc.
                  </div>
                </div>
              ) : (
                <p className="hint mt-3">Không chọn trang trí thì không cần đặt cọc. Bấm vào một gói để chọn.</p>
              )}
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
                <input className="input" value={ten} onChange={(e) => setTen(e.target.value)} placeholder="Ví dụ: Nguyễn Văn An" />
              </div>
              <div className="field c6">
                <label>
                  Số điện thoại <span className="req">*</span>
                </label>
                <input className="input" inputMode="tel" value={sdt} onChange={(e) => setSdt(e.target.value)} placeholder="Ví dụ: 0901 234 567" />
              </div>
              <div className="field c12">
                <label>Ghi chú cho quán</label>
                <textarea className="textarea" placeholder="Ví dụ: có người già, cần chỗ để xe ô tô" />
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
              <form className="row mt-3" onSubmit={(e) => { e.preventDefault(); setDaTra(true); }}>
                <input className="input grow" inputMode="tel" value={sdtTra} onChange={(e) => { setSdtTra(e.target.value); setDaTra(false); }} placeholder="Số điện thoại đã đặt" />
                <button className="btn btn-secondary" type="submit" disabled={chuSo(sdtTra).length < 10}>Tra cứu</button>
              </form>
              {daTra && (
                ketQuaTra.length ? (
                  <div className="list mt-4">
                    {ketQuaTra.map((x) => (
                      <div className="li" key={x.t}>
                        <div className={"t1" + (x.cu ? " muted" : "")}>
                          <span>{x.t}</span>
                          <span className={"tag " + x.tag[0]}>{x.tag[1]}</span>
                        </div>
                        <div className="t2">
                          {x.d}
                          {x.huy && !daHuy[x.t] && (
                            <>
                              {" · "}
                              <a href="#" onClick={(e) => { e.preventDefault(); setHuy(x.t); setMaHuy(""); }}>{x.huy}</a>
                            </>
                          )}
                        </div>
                        {daHuy[x.t] && (
                          <div className="cap success-t mt-2">
                            <Icon name="check-circle-2" /> Đã hủy lúc {daHuy[x.t]}. Hủy trước giờ hẹn từ 24 giờ trở lên nên tiền cọc (nếu đã đặt) được hoàn đủ.
                          </div>
                        )}
                        {huy === x.t && !daHuy[x.t] && (
                          <form className="stack mt-2" onSubmit={(e) => { e.preventDefault(); setDaHuy((m) => ({ ...m, [x.t]: "20:31 14/11" })); setHuy(null); }}>
                            <label className="cap" htmlFor="ma-huy">
                              Đã gửi mã xác nhận 6 số qua SMS tới {sdtTra}. Nhập mã để hủy.
                            </label>
                            <div className="row">
                              <input id="ma-huy" className="input sm grow" inputMode="numeric" maxLength={6} placeholder="6 chữ số" value={maHuy} onChange={(e) => setMaHuy(chuSo(e.target.value))} />
                              <button className="btn btn-danger btn-sm" type="submit" disabled={maHuy.length !== 6}>Xác nhận hủy</button>
                              <button className="btn btn-text btn-sm" type="button" onClick={() => setHuy(null)}>Thôi</button>
                            </div>
                          </form>
                        )}
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="sm muted mt-4">Không có đặt bàn nào với số điện thoại này.</p>
                )
              )}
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
