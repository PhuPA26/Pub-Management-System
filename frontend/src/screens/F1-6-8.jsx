import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, Chu, CtxLine, Icon, Kpi, Nhac, Nut, Tabs, Tag, Tai, initials, useNgayKd, useScreen } from "../shell";
import { congNgay, gio, gioPhut, ngay, thuHai, thuNgan } from "../shell/tien";

export const meta = { screen: "F1.6.8", api: true };
const phutSau = (p) => (p >= 1440 ? `sau ${Math.floor(p / 1440)} ngày` : p >= 60 ? "sau " + gioPhut(p) : `sau ${p} phút`);

export default function ScreenF1_6_8() {
  const { who } = useScreen();
  const { hash } = useLocation();
  const [tab, setTab] = useState("lich");
  useEffect(() => { if (hash === "#lich" || hash === "#cong") setTab(hash.slice(1)); }, [hash]);
  const homNay = useNgayKd();
  const q = useApi(() => http.get("/nhan-vien/cua-toi/tong-quan"), [], 60);
  return (
    <>
      <header className="ph"><div className="me-hero"><span className="avatar">{initials(who || "?")}</span><div><h1>{who}</h1><p className="ctx"><CtxLine /></p></div></div>
        <div className="acts"><Link className="btn btn-secondary" to={screenPath("F1.6.5") + "#lap"}><Icon name="arrow-left-right" />Xin đổi ca</Link><Link className="btn btn-primary" to={screenPath("F1.6.10")}><Icon name="calendar-plus" />Đăng ký ca tuần sau</Link></div></header>
      <div className="content stack-lg">
        <Tai q={q}>{(d) => {
          const c = d.caTiepTheo, l = d.loiThang, so = l.diMuon + l.veSom + l.quenCham + l.huyMon;
          return <Kpi ds={[
            [c && c.dangTrongCa ? "Đang trong ca" : "Ca tiếp theo", c ? `${c.gioBatDau} ${c.ngay === homNay ? "hôm nay" : thuNgan(c.ngay) + " " + ngay(c.ngay).slice(0, 5)}` : "Chưa có", c && [`Ca ${c.ca}`, c.khuVuc || c.vai, !c.dangTrongCa && "bắt đầu " + phutSau(c.batDauSauPhut)].filter(Boolean).join(", ")],
            ["Giờ công tháng " + Number(d.thang.thang.slice(5)), gioPhut(d.thang.gioCongPhut), `${d.thang.soCa} ca có trong lịch tháng`],
            ["Lỗi tháng này", so, [[l.diMuon, "đi muộn"], [l.veSom, "về sớm"], [l.quenCham, "quên chấm"], [l.huyMon, "hủy món"]].filter(([n]) => n).map(([n, t]) => `${n} ${t}`).join(", ") || "Không có lỗi", so ? "warning-t" : ""],
            ["Ca tuần này", d.caTuanNay.soCa + " ca", d.caTuanNay.ngayNghi.length ? "Nghỉ " + d.caTuanNay.ngayNghi.map((n) => `${thuNgan(n)} ${ngay(n).slice(0, 5)}`).join(", ") : ""],
          ]} />;
        }}</Tai>
        <div className="card"><div className="card-h" style={{ paddingBottom: 0 }}><Tabs gt={tab} onDoi={setTab} ds={[["lich", "Lịch làm"], ["cong", "Công và lỗi"]]} /></div>
          <div className="card-b">{homNay && (tab === "lich" ? <Lich homNay={homNay} /> : <Cong homNay={homNay} />)}</div></div>
      </div>
    </>
  );
}

function Lich({ homNay }) {
  const [tuan, setTuan] = useState(thuHai(homNay));
  const q = useApi(() => http.get("/nhan-vien/cua-toi/lich-ca", { tuan }), [tuan]);
  return (
    <>
      <div className="row between"><h3>Tuần {ngay(tuan).slice(0, 5)} – {ngay(congNgay(tuan, 6))}</h3><span className="row"><Nut nho onClick={() => setTuan(congNgay(tuan, -7))}>Tuần trước</Nut><Nut nho onClick={() => setTuan(thuHai(homNay))}>Tuần này</Nut><Nut nho onClick={() => setTuan(congNgay(tuan, 7))}>Tuần sau</Nut></span></div>
      {q.data && !q.data.daCongBo && <div className="mt-3"><Nhac>Lịch tuần này chưa công bố. Lịch hiện ở đây sau khi chủ quán duyệt.</Nhac></div>}
      <div className="mt-3"><Tai q={q}>{(d) => d.daCongBo && <div className="cal" style={{ gridTemplateColumns: "repeat(7,1fr)" }}>
        {d.duLieu.map((n) => <div className="ch" key={n.ngay} style={n.ngay === homNay ? { background: "var(--accent-100)" } : undefined}>{thuNgan(n.ngay)} {ngay(n.ngay).slice(0, 5)}{n.ngay === homNay ? ", hôm nay" : ""}</div>)}
        {d.duLieu.map((n) => <div key={n.ngay + "o"} style={n.ngay === homNay ? { background: "var(--accent-100)" } : undefined}>{n.nghi ? <span className="cell-pill off">Nghỉ</span> : n.ca.map((c) => <div key={c.phanCaId}><span className={"cell-pill" + (c.ca === "A" ? " a" : "")}>Ca {c.ca}{c.khuVuc || c.vai ? ", " + (c.khuVuc || c.vai) : ""}</span><span className="cap muted">{c.gioBatDau}–{c.gioKetThuc}</span>{c.dieuChuyen.map((y) => <span key={y.gio + y.sang} className="cap muted" style={{ display: "block" }}>{y.gio} chuyển từ {y.tu} sang {y.sang}</span>)}</div>)}</div>)}
      </div>}</Tai></div>
      <p className="hint mt-3">Chỉ hiện lịch đã được chủ quán công bố. Muốn đổi ca, gửi phiếu xin đổi ca để quản lý ca duyệt.</p>
    </>
  );
}

function Cong({ homNay }) {
  const [thang, setThang] = useState(homNay.slice(0, 7));
  const q = useApi(async () => { const [loi, cong] = await Promise.all([http.get("/nhan-vien/cua-toi/loi", { thang }), http.get("/nhan-vien/cua-toi/cham-cong", { thang })]); return { loi: loi.duLieu, cong: cong.duLieu }; }, [thang]);
  return (
    <>
      <Chu type="month" aria-label="Tháng" style={{ width: 180 }} gt={thang} onDoi={(v) => v && setThang(v)} />
      <Tai q={q}>{(d) => <>
        <h3 className="mt-4">Lỗi ghi nhận trong tháng</h3>
        <div className="mt-3"><Bang khoa={(x, i) => i} ds={d.loi} trong="Không có lỗi nào trong tháng." cot={[{ t: "Ngày", r: (x) => ngay(x.ngay).slice(0, 5) }, { t: "Lỗi", r: (x) => <Tag mau="s-warning">{x.loai}</Tag> }, { t: "Chi tiết", r: (x) => x.chiTiet }, { t: "Ảnh hưởng", r: (x) => x.anhHuong }, { t: "Người ghi nhận", sm: 1, r: (x) => x.nguoiGhiNhan }]} /></div>
        <h3 className="mt-6">Chấm công</h3>
        <div className="mt-3"><Bang khoa={(x, i) => i} ds={d.cong.filter((x) => x.ngay <= homNay)} trong="Chưa có ca nào trong tháng." cot={[{ t: "Ngày", r: (x) => ngay(x.ngay).slice(0, 5) }, { t: "Ca", r: (x) => `${x.ca}${x.khuVuc ? ", " + x.khuVuc : ""}` }, { t: "Vào", r: (x) => gio(x.gioVao) || "—" }, { t: "Ra", r: (x) => gio(x.gioRa) || "—" }, { t: "Giờ công", num: 1, r: (x) => gioPhut(x.gioCongPhut) || "—" }, { t: "Ghi chú", sm: 1, r: (x) => [x.diMuonPhut && `Đi muộn ${x.diMuonPhut} phút`, x.veSomPhut && `Về sớm ${x.veSomPhut} phút`, x.boSung && "Bổ sung", x.ghiChu].filter(Boolean).join(", ") }]} /></div>
        <p className="hint mt-3">Thấy sai giờ chấm hoặc quên chấm? Báo quản lý ca để bổ sung kèm lý do.</p>
      </>}</Tai>
    </>
  );
}
