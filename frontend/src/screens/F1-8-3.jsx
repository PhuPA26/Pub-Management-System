import { useState } from "react";
import { khach } from "../api/client";
import { useApi } from "../api/useApi";
import { Bao, Icon, Tabs, Tai, XacNhan, useLam } from "../shell";
import { CotTaiKhoan, TheVoucher, mucGiam } from "../shell/khach";
import { so, tien } from "../shell/tien";

export const meta = { screen: "F1.8.3", frame: "site", member: true, api: true };
const NHOM = { con: ["Còn hiệu lực", "Đang dùng"], dung: ["Đã dùng"], het: ["Hết hạn"] };

export default function ScreenF1_8_3() {
  const [tab, setTab] = useState("con");
  const [doi, setDoi] = useState(null);
  const q = useApi(async () => { const [vi, toi] = await Promise.all([khach.get("/app-khach/voucher"), khach.get("/app-khach/toi")]); return { ...vi, toi }; }, []);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <div className="site-in" style={{ minHeight: 400 }}><Tai q={q}>{(d) => {
      const loc = (t) => d.voucher.filter((v) => NHOM[t].includes(v.trangThai));
      const diem = d.toi.diemHienCo;
      return (
        <div className="acc">
          <CotTaiKhoan dang="F1.8.3" the={<><div className="row between"><span className="logo-word" style={{ fontSize: 20 }}>Sông Quê Club</span><Icon name="coins" /></div><div className="lv mt-4">{so(diem)} điểm</div><div className="sm" style={{ opacity: 0.85 }}>Hạng {d.toi.hang.ten} · {d.toi.hoTen}</div></>} />
          <div>
            <div className="acc-h"><div><div className="eyebrow">Ưu đãi của bạn</div><h1>Ví voucher</h1></div></div>
            <Tabs gt={tab} onDoi={setTab} ds={[["con", "Còn hạn", loc("con").length], ["dung", "Đã dùng", loc("dung").length], ["het", "Hết hạn", loc("het").length]]} />
            <div className="grid g2 mt-4">{loc(tab).map((v) => <TheVoucher key={v.id} v={v} />)}</div>
            {!loc(tab).length && <p className="muted mt-4">{tab === "con" ? "Chưa có voucher nào. Đổi điểm ở dưới để lấy voucher." : "Không có voucher nào."}</p>}
            <div className="banner b-info mt-4"><Icon name="info" /><div className="grow">Mỗi hóa đơn dùng một ưu đãi: một voucher <b>hoặc</b> chương trình giảm giá của quán. Nếu cả hai cùng áp được, thu ngân áp mức có lợi hơn cho bạn; voucher chưa dùng vẫn ở trong ví.</div></div>
            <h2 className="mt-6">Đổi điểm lấy voucher</h2>
            <div className="grid g2 mt-4">{d.doiDiem.map((m) => { const thieu = m.soDiemDoi - diem; return (
              <div className="card" key={m.id}><div className="card-b row">
                <div className="voucher" style={{ gridTemplateColumns: "90px 1fr", border: 0, flex: 1 }}><div className="val" style={{ fontSize: 16 }}>{mucGiam(m)}</div><div className="bd"><div className="b">{m.ten}</div><div className="cap muted">{so(m.soDiemDoi)} điểm{m.hoaDonToiThieu ? ` · hóa đơn từ ${tien(m.hoaDonToiThieu)}` : ""} · dùng trong {m.soNgayHieuLuc} ngày</div>{thieu > 0 && <div className="errmsg mt-2"><Icon name="alert-circle" />Còn thiếu {so(thieu)} điểm</div>}</div></div>
                <button type="button" className={"btn btn-sm " + (thieu > 0 ? "btn-secondary" : "btn-primary")} disabled={busy || thieu > 0} onClick={() => setDoi(m)}>Đổi</button>
              </div></div>); })}</div>
            {!d.doiDiem.length && <p className="muted mt-4">Quán chưa mở đổi điểm.</p>}
            <p className="hint mt-3">Điểm bị trừ ngay khi đổi. Voucher gắn với tài khoản của bạn, dùng một lần, không chuyển cho người khác.</p>
          </div>
        </div>
      );
    }}</Tai>
      {doi && <XacNhan tieuDe="Đổi điểm" moTa={`Dùng ${so(doi.soDiemDoi)} điểm lấy "${doi.ten}"? Điểm đã đổi không hoàn lại.`} nut="Đổi ngay" busy={busy} onDong={() => setDoi(null)} onOk={() => lam(() => khach.post("/app-khach/doi-diem/" + doi.id), (v) => `Đã đổi, voucher ${v.ma} ở trong ví`)} />}
      <Bao tb={tb} />
    </div>
  );
}
