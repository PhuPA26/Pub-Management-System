import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { khach, phienKhach } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Chu, Dai, Icon, Tag, Tai, Truong, useForm, useLam, useNgayKd, useSessionVersion } from "../shell";
import { useDongHo } from "../shell/dongHo";
import { congNgay, ngay, ngayGio, tien } from "../shell/tien";
import "./F1-8-4.css";

export const meta = { screen: "F1.8.4", frame: "site", api: true };
const GIO = Array.from({ length: 26 }, (_, i) => String(10 + Math.floor(i / 2)).padStart(2, "0") + (i % 2 ? ":30" : ":00"));
const chuSo = (s) => (s || "").replace(/\D/g, "");
const Loi = ({ tb }) => (tb && !tb.ok ? <div className="errmsg" role="alert"><Icon name="alert-circle" /><span>{tb.text}</span></div> : null);

export default function ScreenF1_8_4() {
  useSessionVersion();
  const laTv = !!phienKhach.token();
  const tu = useLocation().state || {};
  const homNay = useNgayKd();
  const dm = useApi(() => khach.get("/app-khach/khu-vuc"), []);
  const toi = useApi(() => (laTv ? khach.get("/app-khach/toi") : null), [laTv]);
  const cua = useApi(() => (laTv ? khach.get("/app-khach/dat-ban") : null), [laTv]);
  const [moi, setMoi] = useState(null);
  return (
    <>
      <section className="page-hero" style={{ backgroundImage: "url('https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=1800&q=70&auto=format&fit=crop')" }}>
        <div className="site-in" style={{ paddingBottom: 96 }}><h1>Giữ chỗ trước, đến là có bàn</h1><p>Không cần đăng nhập. Quán gọi lại để xác nhận; yêu cầu gửi ngoài giờ được xử lý khi quán mở cửa.</p></div>
      </section>
      <Tai q={dm}>{(d) => (
        <div className="site-in bk">
          <div className="panel"><div className="panel-b" style={{ padding: 28 }}>
            {moi ? <DaGui d={moi} laTv={laTv} onTiep={() => setMoi(null)} /> : homNay && (!laTv || toi.data || toi.error) && <Form d={d} tu={tu} homNay={homNay} toi={laTv ? toi.data : null} onXong={(x) => { setMoi(x); cua.reload(); window.scrollTo({ top: 0, behavior: "smooth" }); }} />}
          </div></div>
          <aside className="stack-lg">
            <div className="panel"><div className="panel-b"><h3>Đặt bàn của bạn</h3>
              {laTv ? <Tai q={cua}>{(ds) => <DanhSach ds={ds} goi={d.goiDecor} onDoi={cua.reload} />}</Tai> : <TraCuu goi={d.goiDecor} moi={moi} />}</div></div>
            <div className="panel"><div className="panel-b stack">
              <div className="row"><Icon name="clock-3" className="success-t" /><div><b>Mở cửa 10:00 – 24:00</b><div className="sm muted">Tất cả các ngày trong tuần</div></div></div>
              <div className="row"><Icon name="phone-call" className="success-t" /><div><b>0123 456 789</b><div className="sm muted">Gọi đặt bàn gấp trong vòng 1 giờ</div></div></div>
              <div className="row"><Icon name="hourglass" className="success-t" /><div><b>Giữ bàn 15 phút</b><div className="sm muted">Quá giờ hẹn 15 phút bàn được nhường cho khách khác</div></div></div>
            </div></div>
          </aside>
        </div>
      )}</Tai>
    </>
  );
}

function Form({ d, tu, homNay, toi, onXong }) {
  /* Trang chủ ghi tên khu rút gọn ("Sân"), danh mục ghi tên đầy đủ ("Sân trước") */
  const khuTu = tu.khu && (d.khuVuc.find((k) => k.ten === tu.khu) || d.khuVuc.find((k) => k.ten.startsWith(tu.khu + " ")));
  const [f, dat, het] = useForm({ vip: tu.khu === "Phòng VIP", khu: khuTu ? khuTu.id : null, goi: null, ngay: tu.ngay && tu.ngay >= homNay ? tu.ngay : congNgay(homNay, 1), gio: tu.gio || "19:00", so: tu.soKhach || 4, ten: toi ? toi.hoTen : "", sdt: toi ? toi.sdt : "", ghi: "", trangTri: "" });
  const { lam, busy, tb } = useLam();
  /* Đặt cho hôm nay phải trước ít nhất 1 giờ (QT-KQ-07): giờ đã qua không hiện để chọn */
  const dh = useDongHo(true);
  const [hh, mm] = dh ? dh.gio.split(":").map(Number) : [0, 0];
  const som = hh >= 6 ? hh * 60 + mm + 60 : 24 * 60;
  const gioChon = f.ngay !== homNay ? GIO : dh ? GIO.filter((g) => g.slice(0, 2) * 60 + +g.slice(3) >= som) : [];
  const gioDen = gioChon.includes(f.gio) ? f.gio : gioChon[0] || "";
  const [min, max] = f.vip ? [1, 12] : [1, 12];
  const ngoai = f.so < min || f.so > max;
  const goi = d.goiDecor.find((g) => g.id === f.goi);
  const loai = (vip) => ({ type: "button", "aria-pressed": f.vip === vip, className: "opt-card" + (f.vip === vip ? " on" : ""), style: { textAlign: "left", font: "inherit" }, onClick: () => het({ ...f, vip, khu: null, goi: null }) });
  const gui = async (e) => {
    e.preventDefault();
    const r = await lam(() => khach.post("/app-khach/dat-ban", { gioHen: `${f.ngay} ${gioDen}:00`, soKhach: f.so, ...(f.vip ? { loaiBan: "VIP", goiDecorId: f.goi } : f.khu ? { khuVucMongMuonId: f.khu } : { loaiBan: "Thường" }), tenKhach: f.ten.trim(), sdtKhach: chuSo(f.sdt), ghiChu: [goi && f.trangTri.trim() && "Trang trí: " + f.trangTri.trim(), f.ghi.trim()].filter(Boolean).join(". ") || null }));
    if (r) onXong(r);
  };
  const b = (n, t, phu) => <h2 className="sec-h mt-6"><span>{n}</span>{t}{phu && <small className="cap muted" style={{ fontWeight: 500 }}>{phu}</small>}</h2>;
  return (
    <form onSubmit={gui} noValidate>
      {toi ? <div className="banner b-success"><Icon name="badge-check" /><div className="grow">Đặt bằng tài khoản <b>{toi.hoTen}, Hạng {toi.hang.ten}</b>. Thông tin liên hệ đã được điền sẵn.</div></div>
        : <div className="banner b-info"><Icon name="user-round" /><div className="grow">Bạn đang đặt bàn với tư cách <b>khách</b>. <Link to={screenPath("F1.8.1") + "#dang-nhap"} state={{ from: screenPath("F1.8.4") }}>Đăng nhập thành viên</Link> để tự điền thông tin và theo dõi đặt bàn.</div></div>}
      {b(1, "Chọn loại chỗ")}
      <div className="grid g2 mt-3"><button {...loai(false)}><Icon name="armchair" /><div><b>Bàn thường</b><small>{d.khuVuc.filter((k) => k.loaiXep !== "VIP").map((k) => k.ten).join(" hoặc ")}</small></div></button><button {...loai(true)}><Icon name="door-open" /><div><b>Phòng VIP</b><small>Phòng riêng, nhận trang trí tiệc</small></div></button></div>
      {b(2, "Thời gian và số khách")}
      <div className="form-grid mt-3">
        <Truong nhan="Ngày" bb c={5}><Chu type="date" aria-label="Ngày" min={homNay} gt={f.ngay} onDoi={dat("ngay")} /></Truong>
        <Truong nhan="Giờ đến" bb c={3}><select className="input" aria-label="Giờ đến" value={gioDen} onChange={(e) => dat("gio")(e.target.value)}>{gioChon.map((g) => <option key={g}>{g}</option>)}</select>{!gioChon.length && dh && <span className="errmsg"><Icon name="alert-circle" />Hôm nay đã hết giờ nhận đặt, chọn ngày khác.</span>}</Truong>
        <Truong nhan="Số khách" bb c={4}><span className="stepper" style={{ width: "100%", justifyContent: "space-between" }}><button type="button" aria-label="Bớt 1 khách" onClick={() => dat("so")(Math.max(1, f.so - 1))}>−</button><b>{f.so}</b><button type="button" aria-label="Thêm 1 khách" onClick={() => dat("so")(f.so + 1)}>+</button></span>{ngoai && <span className="errmsg"><Icon name="alert-circle" />Nhóm trên {max} khách, hãy gọi hotline 0123 456 789.</span>}</Truong>
        {!f.vip && <Truong nhan="Khu vực mong muốn" c={12} goi="Quán chọn bàn cụ thể khi xác nhận. Giờ đến phải sau lúc gửi ít nhất 1 giờ."><div className="opt-row">{[...d.khuVuc.filter((k) => k.loaiXep !== "VIP").map((k) => [k.id, k.ten]), [null, "Quán xếp giúp"]].map(([k, t]) => <button type="button" key={t} className={"chip" + (f.khu === k ? " on" : "")} onClick={() => dat("khu")(k)}>{t}</button>)}</div></Truong>}
      </div>
      {f.vip && <>{b(3, "Trang trí phòng", "không bắt buộc")}
        <div className="grid g3 mt-3">{d.goiDecor.map((g) => <button type="button" key={g.id} aria-pressed={f.goi === g.id} className={"pk" + (f.goi === g.id ? " on" : "")} style={{ textAlign: "left", font: "inherit" }} onClick={() => dat("goi")(f.goi === g.id ? null : g.id)}><b>{g.ten}</b><div className="p">{tien(g.gia)}</div><small>{g.noiDung}, đặt trước {g.datTruocToiThieuGio} giờ</small></button>)}</div>
        {goi ? <><div className="mt-3"><Truong nhan="Yêu cầu trang trí"><Dai maxLength={120} gt={f.trangTri} onDoi={dat("trangTri")} placeholder="Ví dụ: chữ Happy Birthday Linh, bóng màu hồng và trắng" /></Truong></div>
          <div className="banner b-warning mt-3"><Icon name="wallet" /><div className="grow">Gói {goi.ten} {tien(goi.gia)}. Đặt cọc <b>{tien(goi.gia / 2)}</b> (50% phí trang trí) sau khi quán xác nhận. Hủy trước giờ hẹn từ 24 giờ được hoàn đủ cọc; hủy muộn hơn hoặc không đến thì quán giữ cọc.</div></div></> : <p className="hint mt-3">Không chọn trang trí thì không cần đặt cọc.</p>}</>}
      {b(f.vip ? 4 : 3, "Thông tin liên hệ")}
      <div className="form-grid mt-3">
        <Truong nhan="Họ tên" bb c={6}><Chu aria-label="Họ tên" autoComplete="name" maxLength={100} gt={f.ten} onDoi={dat("ten")} /></Truong>
        <Truong nhan="Số điện thoại" bb c={6}><Chu aria-label="Số điện thoại" inputMode="tel" autoComplete="tel" gt={f.sdt} onDoi={dat("sdt")} /></Truong>
        <Truong nhan="Ghi chú cho quán" c={12}><Dai maxLength={160} gt={f.ghi} onDoi={dat("ghi")} placeholder="Ví dụ: có người già, cần chỗ để xe ô tô" /></Truong>
      </div>
      <div className="mt-4"><Loi tb={tb} /></div>
      <button type="submit" className="btn btn-primary btn-block btn-xl mt-4" disabled={busy || ngoai || !gioDen || !f.ten.trim() || chuSo(f.sdt).length !== 10 || !f.ngay}><Icon name="send" />Gửi yêu cầu đặt bàn</button>
      <p className="hint center mt-2">Bấm gửi là bạn đồng ý để quán gọi điện xác nhận theo số điện thoại trên.</p>
    </form>
  );
}

function DaGui({ d, laTv, onTiep }) {
  return (
    <div className="center stack" style={{ padding: "24px 0" }}>
      <div><Icon name="check-circle-2" className="success-t" style={{ width: 56, height: 56 }} /></div>
      <h2>Đã gửi yêu cầu đặt bàn</h2>
      <p>Số phiếu <b>{d.soPhieu}</b>, {ngay(d.gioHen)} lúc {d.gioHen.slice(11, 16)}, {d.soKhach} khách</p>
      <p className="muted">Quán sẽ gọi {d.sdtKhach} để xác nhận. {laTv ? "Theo dõi ở mục Đặt bàn của bạn." : "Tra cứu hoặc hủy bằng số điện thoại này."}</p>
      <div><button type="button" className="btn btn-secondary" onClick={onTiep}>Đặt thêm chỗ khác</button></div>
    </div>
  );
}

/* Khách không đăng nhập tra cứu bằng số điện thoại và mã gửi về số đó (QT-KQ-07, NFR-10): ai chỉ biết số điện thoại
   thì không xem được lịch đặt bàn của người khác. Mã dùng lại được trong 5 phút để xem lại sau khi hủy. */
function TraCuu({ goi, moi }) {
  const [sdt, setSdt] = useState("");
  const [ma, setMa] = useState(null);
  const [nhap, setNhap] = useState("");
  const [kq, setKq] = useState(null);
  const { lam, busy, tb } = useLam();
  const so = chuSo(sdt);
  const guiMa = async () => { setKq(null); setNhap(""); setMa(await lam(() => khach.post("/app-khach/otp", { sdt: so, mucDich: "Tra cứu đặt bàn" }))); };
  const tra = async () => setKq((await lam(() => khach.post("/app-khach/dat-ban/tra-cuu", { sdt: so, maOtp: nhap }))) || null);
  useEffect(() => { if (moi) { setSdt(moi.sdtKhach); setMa(null); setKq(null); } }, [moi]);
  return (
    <>
      <p className="sm muted mt-2">Nhập số điện thoại đã dùng khi đặt, quán gửi mã 6 số về số đó để bạn xem trạng thái hoặc hủy.</p>
      <form className="stack mt-3" onSubmit={(e) => { e.preventDefault(); if (ma) tra(); else guiMa(); }}>
        <div className="row"><Chu className="input grow" aria-label="Số điện thoại đã đặt" inputMode="tel" placeholder="Số điện thoại đã đặt" gt={sdt} onDoi={(v) => { setSdt(v); setMa(null); setKq(null); }} />{!ma && <button type="submit" className="btn btn-secondary" disabled={busy || so.length !== 10}>Gửi mã</button>}</div>
        {ma && <>
          <span className="cap">{ma.maThu ? `Chế độ thử, chưa có cổng SMS. Mã của bạn: ${ma.maThu}` : `Đã gửi mã 6 số tới ${so}, hiệu lực ${ma.hetHanSauPhut || 5} phút.`}</span>
          <div className="row"><Chu className="input grow" aria-label="Mã xác nhận tra cứu" inputMode="numeric" maxLength={6} placeholder="6 chữ số" gt={nhap} onDoi={(v) => { setNhap(chuSo(v)); setKq(null); }} /><button type="submit" className="btn btn-secondary" disabled={busy || nhap.length !== 6}>Xem đặt bàn</button></div>
          <button type="button" className="btn btn-text btn-sm" disabled={busy} onClick={guiMa}>Gửi lại mã</button>
        </>}
        <Loi tb={tb} />
      </form>
      {kq && <DanhSach ds={kq} goi={goi} sdt={so} onDoi={tra} />}
    </>
  );
}

function DanhSach({ ds, goi, sdt, onDoi }) {
  const otp = !!sdt;
  const [huy, setHuy] = useState(null);
  const [ma, setMa] = useState(null);
  const [nhap, setNhap] = useState("");
  const { lam, busy, tb } = useLam();
  const moHuy = async (x) => { setHuy(x.id); setNhap(""); setMa(null); if (otp) setMa(await lam(() => khach.post("/app-khach/otp", { sdt, mucDich: "Hủy đặt bàn", datBanId: x.id }))); };
  if (!ds.length) return <p className="sm muted mt-4">Không có đặt bàn nào.</p>;
  return (
    <div className="list mt-4">{ds.map((x) => {
      const g = goi.find((y) => y.id === x.goiDecorMongMuonId), y = x.yeuCauDecor || x.coDecor;
      return (
        <div className="li" key={x.id}>
          <div className="t1"><span>{ngayGio(x.gioHen)}, {x.soKhach} khách</span><Tag>{x.trangThai}</Tag></div>
          <div className="t2">{x.soPhieu}, {x.loaiBan === "VIP" ? "Phòng VIP" : "Bàn thường"}{x.ban ? " " + x.ban : ""}{y || g ? ", có trang trí" : ""}{x.lyDoTuChoi ? ", " + x.lyDoTuChoi : ""}</div>
          {["Chờ xác nhận", "Chờ đến"].includes(x.trangThai) && huy !== x.id && <button type="button" className="btn btn-text btn-sm" disabled={busy} onClick={() => moHuy(x)}>Hủy đặt bàn</button>}
          {huy === x.id && <form className="stack mt-2" onSubmit={async (e) => { e.preventDefault(); if (await lam(() => khach.post(`/app-khach/dat-ban/${x.id}/huy`, otp ? { sdt, maOtp: nhap } : {}))) { setHuy(null); onDoi(); } }}>
            <span className="cap">{otp ? (ma ? (ma.maThu ? `Chế độ thử, chưa có cổng SMS. Mã của bạn: ${ma.maThu}` : `Đã gửi mã 6 số tới ${sdt}.`) : "Đang gửi mã…") : "Hủy đặt bàn này?"} {x.cocNeuHuy ? <b className={x.cocNeuHuy.duocHoan ? undefined : "danger-t"}>{x.cocNeuHuy.thongBao}.</b> : (y || g) && "Nếu đã cọc: hủy trước giờ hẹn từ 24 giờ được hoàn đủ, muộn hơn quán giữ cọc."}</span>
            {otp && <Chu nho aria-label="Mã xác nhận hủy" inputMode="numeric" maxLength={6} placeholder="6 chữ số" gt={nhap} onDoi={(v) => setNhap(chuSo(v))} />}
            <Loi tb={tb} />
            <div className="row"><button type="submit" className="btn btn-danger btn-sm" disabled={busy || (otp && nhap.length !== 6)}>Xác nhận hủy</button><button type="button" className="btn btn-text btn-sm" onClick={() => setHuy(null)}>Thôi</button></div>
          </form>}
        </div>
      );
    })}</div>
  );
}
