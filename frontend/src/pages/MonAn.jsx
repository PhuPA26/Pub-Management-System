/* Chi tiết một món trên thực đơn công khai: /thuc-don/:id */
import { useEffect } from "react";
import { Link, useParams } from "react-router-dom";
import { khach } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Icon, Tai } from "../shell";
import { ChiTietMon, nenMon } from "../shell/khach";
import SiteFrame from "../shell/SiteFrame";
import { tien } from "../shell/tien";
import "./MonAn.css";

const meta = { frame: "site", api: true };

export default function MonAn() {
  const { id } = useParams();
  const q = useApi(() => khach.get("/app-khach/thuc-don"), [], 60);
  const nhom = q.data && q.data.nhom.find((n) => n.mon.some((m) => String(m.id) === id));
  const mon = nhom && nhom.mon.find((m) => String(m.id) === id);
  const ten = mon ? mon.ten : "Chi tiết món";
  useEffect(() => { document.title = ten + " – Quán nhậu Sông Quê"; }, [ten]);
  return (
    <SiteFrame id="mon-an" meta={meta} title={ten} scope="pg-mon-an">
      <div className="site-in">
        <Tai q={q}>{() => !mon ? (
          <div className="mon-trong"><h1>Không có món này</h1><p className="muted">Món đã ngừng bán hoặc đường dẫn chưa đúng.</p><Link className="btn btn-primary btn-lg" to="/thuc-don">Xem thực đơn</Link></div>
        ) : (
          <>
            <ChiTietMon m={mon} doUong={nhom.loai !== "Món ăn"}>
              <div className="row wrap" style={{ gap: 12 }}><Link className="btn btn-primary btn-lg" to={screenPath("F1.8.4")}><Icon name="calendar-check" />Đặt bàn</Link><Link className="btn btn-secondary btn-lg" to="/thuc-don">Xem cả thực đơn</Link></div>
              {/* Gọi món tại bàn chỉ mở qua mã QR dán trên từng bàn (QT-KQ-08) */}
              <p className="row sm muted" style={{ gap: 8, flexWrap: "nowrap" }}><Icon name="qr-code" />Đang ngồi tại quán? Quét mã QR dán trên bàn để gọi món.</p>
            </ChiTietMon>
            {nhom.mon.length > 1 && <section className="mon-khac"><h2>Món khác trong nhóm {nhom.nhom}</h2><div className="mon-khac-ds">{nhom.mon.filter((m) => m !== mon).sort((a, b) => b.conBan - a.conBan).slice(0, 4).map((m) => (
              <Link className="food-card" key={m.id} to={"/thuc-don/" + m.id}>
                <div className="photo" style={nenMon(m)}>{!nenMon(m).backgroundImage && <Icon name={nhom.loai === "Món ăn" ? "utensils" : "beer"} />}{!m.conBan && <span className="tag nodot">Hết món</span>}</div>
                <div className="fc-b"><h3>{m.ten}</h3><div className="fc-f"><span className="price">{tien(m.gia)}</span><span className="muted sm">khoảng {m.thoiGianPhut} phút</span></div></div>
              </Link>))}</div></section>}
          </>
        )}</Tai>
      </div>
    </SiteFrame>
  );
}
