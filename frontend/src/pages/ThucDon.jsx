import { Link } from "react-router-dom";
import { khach } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Icon, Tai } from "../shell";
import { nenMon } from "../shell/khach";
import { so, tien } from "../shell/tien";
import "./ThucDon.css";

export const meta = { frame: "site", api: true };
const neo = (t) => t.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/gi, "d").toLowerCase().replace(/[^a-z0-9]+/g, "-");

export default function ThucDon() {
  const q = useApi(() => khach.get("/app-khach/thuc-don"), [], 60);
  return (
    <>
      <section className="page-hero" style={{ backgroundImage: "url('https://images.unsplash.com/photo-1606787366850-de6330128bfc?w=1800&q=70&auto=format&fit=crop')" }}>
        <div className="site-in">
          <h1>Mồi ngon, bia tươi, giá niêm yết</h1>
          <p>Giá đã gồm thuế. Phòng VIP phụ thu theo phần trăm trên tiền món sau giảm giá (không tính phí trang trí); ngày lễ có phụ thu theo thông báo của quán. Món hết trong ngày hiện "Hết món".</p>
          <div className="row mt-6" style={{ gap: 12, flexWrap: "wrap" }}><Link className="btn btn-primary btn-lg" to={screenPath("F1.8.4")}><Icon name="calendar-check" />Đặt bàn</Link></div>
          {/* Gọi món tại bàn chỉ mở qua mã QR dán trên từng bàn (QT-KQ-08), không có lối vào chung cho mọi bàn */}
          <p className="row mt-4" style={{ gap: 8, flexWrap: "nowrap" }}><Icon name="qr-code" />Đang ngồi tại quán? Quét mã QR dán trên bàn để gọi món.</p>
        </div>
      </section>
      <Tai q={q}>{(d) => (
        <>
          <nav className="menu-tabs"><div className="site-in">{d.banChay.length > 0 && <a href="#ban-chay">Bán chạy</a>}{d.nhom.map((n) => <a key={n.nhom} href={"#" + neo(n.nhom)}>{n.nhom}</a>)}</div></nav>
          <div className="site-in">
            {d.banChay.length > 0 && <section className="menu-sec" id="ban-chay"><h2>Bán chạy</h2><div className="best">{d.banChay.map((m) => (
              <Link className="food-card" key={m.id} to={"/thuc-don/" + m.id}><div className="photo" style={nenMon(m)}><span className="tag nodot">{m.conBan ? m.banChay : "Hết món"}</span></div><div className="fc-b"><h3>{m.ten}</h3><div className="fc-f"><span className="price">{tien(m.gia)}</span><span className="muted sm">/ {m.donViBan}</span></div></div></Link>))}</div></section>}
            {d.nhom.map((n) => (
              <section className="menu-sec" id={neo(n.nhom)} key={n.nhom}><h2>{n.nhom}</h2><div className="items">{n.mon.map((m) => (
                <Link className={"item" + (m.conBan ? "" : " out")} key={m.id} to={"/thuc-don/" + m.id}><span className="ph" style={nenMon(m, true)} /><div><div className="nm">{m.ten}{!m.conBan ? <span className="tag s-danger nodot">Hết món</span> : m.banChay ? <span className="tag s-warning nodot">Bán chạy</span> : null}</div>{m.moTa && <div className="ds">{m.moTa}</div>}<div className="tg"><Icon name="clock-3" />Khoảng {m.thoiGianPhut} phút</div></div><span className="dots-l" /><span className="pr">{so(m.gia)} / {m.donViBan}</span></Link>))}</div></section>))}
            <div className="banner note-bar"><Icon name="info" /><div className="grow">Đã uống rượu bia, không lái xe. Quán hỗ trợ gọi taxi và dịch vụ lái hộ đưa khách về tận nhà.</div></div>
          </div>
        </>
      )}</Tai>
    </>
  );
}
