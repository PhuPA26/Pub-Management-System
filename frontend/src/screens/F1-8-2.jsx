import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { khach, phienKhach } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, Bao, Chu, Icon, Tabs, Tai, Tich, Truong, useLam } from "../shell";
import { CotTaiKhoan } from "../shell/khach";
import { MaQr } from "../shell/qr";
import { ngay, ngayGio, so, tien } from "../shell/tien";
import { QuenMatKhau } from "./F1-8-1";

export const meta = { screen: "F1.8.2", frame: "site", member: true, api: true };
const dau = (n) => (n > 0 ? "+" : "−") + so(Math.abs(n));

export default function ScreenF1_8_2() {
  const navigate = useNavigate();
  const [tab, setTab] = useState("diem");
  const [mo, setMo] = useState("");
  const [hieu, setHieu] = useState(false);
  const [mk, setMk] = useState("");
  const q = useApi(() => khach.get("/app-khach/toi"), []);
  const thongBao = useApi(() => khach.get("/app-khach/thong-bao"), []);
  const { lam, busy, tb, setTb } = useLam();
  return (
    <div className="site-in" style={{ minHeight: 400 }}><Tai q={q}>{(k) => {
      const con = k.voucher.filter((v) => v.trangThai === "Còn hiệu lực").length;
      const het = k.soDiem.filter((d) => d.diemConLai > 0 && d.hanDiem).sort((a, b) => a.hanDiem.localeCompare(b.hanDiem))[0];
      const can = k.lenHang ? k.chiTieu12Thang + k.lenHang.conThieu : 0;
      const mucs = [["doi-mk", "key-round", "Đổi mật khẩu"], ["xoa", "user-x", "Xóa tài khoản"]];
      return (
        <div className="acc">
          <CotTaiKhoan dang="F1.8.2" the={<>
            <div className="row between"><span className="logo-word" style={{ fontSize: 20 }}>Sông Quê Club</span><Icon name="qr-code" /></div>
            <div className="lv mt-4">Hạng {k.hang.ten}</div><div className="sm" style={{ opacity: 0.85 }}>{k.hoTen}, {k.sdt}</div>
            <div className="mt-4" style={{ background: "#fff", borderRadius: 10, padding: 6, width: 132 }}><MaQr noiDung={k.maQr} co={120} nhan={"Mã thành viên " + k.maThanhVien} /></div>
            <div className="cap mt-2" style={{ opacity: 0.8 }}>{k.maThanhVien}. Đưa mã này cho thu ngân để tích điểm và dùng voucher.</div>
          </>}>
            {mucs.map(([m, i, n]) => <a key={m} href={"#" + m} className={mo === m ? "on" : undefined} style={m === "xoa" && mo !== m ? { color: "var(--danger)" } : undefined} onClick={(e) => { e.preventDefault(); setMo(mo === m ? "" : m); }}><Icon name={i} />{n}</a>)}
          </CotTaiKhoan>
          <div>
            <div className="acc-h"><div><h1>Tài khoản của tôi</h1><p className="muted">Xin chào, {k.hoTen}</p></div><Link className="btn btn-primary" to={screenPath("F1.8.4")}><Icon name="calendar-check" />Đặt bàn</Link></div>
            {mo === "doi-mk" && <div className="card" style={{ marginBottom: 16 }}><div className="card-h"><h3>Đổi mật khẩu</h3></div><div className="card-b"><QuenMatKhau sdtCo={k.sdt} onHuy={() => setMo("")} onXong={(r) => { phienKhach.ghi(r.token, r.taiKhoan.hoTen); setMo(""); setTb({ ok: true, text: "Đã đổi mật khẩu" }); }} /></div></div>}
            {mo === "xoa" && <div className="card" style={{ marginBottom: 16 }}><div className="card-h"><h3>Xóa tài khoản</h3></div><div className="card-b stack">
              <div className="banner b-warning"><Icon name="alert-triangle" /><div className="grow">Xóa tài khoản sẽ hủy <b>{so(k.diemHienCo)} điểm</b> và <b>{con} voucher</b>. Hóa đơn cũ được giữ nhưng không còn gắn với số điện thoại của bạn.</div></div>
              <Truong nhan="Nhập mật khẩu để xác nhận" bb><Chu type="password" aria-label="Mật khẩu xác nhận xóa" autoComplete="current-password" gt={mk} onDoi={setMk} /></Truong>
              <Tich gt={hieu} onDoi={setHieu}>Tôi hiểu điểm và voucher sẽ mất, không khôi phục được</Tich>
              <div className="row"><span className="grow" /><button type="button" className="btn btn-text" onClick={() => setMo("")}>Giữ tài khoản</button><button type="button" className="btn btn-danger" disabled={!hieu || !mk || busy} onClick={async () => { const r = await lam(() => khach.del("/app-khach/toi", { matKhau: mk })); if (r) { navigate("/"); phienKhach.xoa(); } }}>Xóa tài khoản</button></div>
            </div></div>}
            <div className="grid g3">
              <div className="card kpi"><div className="k">Điểm hiện có</div><div className="v">{so(k.diemHienCo)}</div><div className="d muted">{het ? `${so(het.diemConLai)} điểm hết hạn ngày ${ngay(het.hanDiem)}` : "Tích điểm khi thanh toán"}</div></div>
              <div className="card kpi"><div className="k">Voucher còn hạn</div><div className="v">{con}</div><div className="d"><Link to={screenPath("F1.8.3")}>Xem ví voucher</Link></div></div>
              <div className="card kpi"><div className="k">Hóa đơn đã tích điểm</div><div className="v">{k.hoaDon.length}</div><div className="d muted">{k.lanGheGanNhat ? "Gần nhất " + ngay(k.lanGheGanNhat) : "Chưa có lần ghé nào"}</div></div>
            </div>
            <div className="card mt-4"><div className="card-b">
              <div className="row wrap between"><h3>Hạng thành viên</h3>{k.hang.laKhachQuen && <span className="tag s-brand">Khách quen</span>}</div>
              <div className="row between sm mt-4"><span>Chi tiêu 12 tháng: <b>{tien(k.chiTieu12Thang)}</b></span>{k.lenHang && <span className="muted">Hạng {k.lenHang.hang} từ {tien(can)}</span>}</div>
              <div className="progress mt-2" style={{ height: 10 }}><i style={{ width: (can ? Math.min(100, (k.chiTieu12Thang / can) * 100) : 100) + "%" }} /></div>
              <p className="sm muted mt-2">{k.lenHang ? <>Còn <b style={{ color: "var(--text)" }}>{tien(k.lenHang.conThieu)}</b> để lên {k.lenHang.hang}. </> : "Bạn đang ở hạng cao nhất. "}Hạng xét lại hằng tháng theo chi tiêu 12 tháng gần nhất.</p>
            </div></div>
            {thongBao.data && thongBao.data.length > 0 && <div className="card mt-4"><div className="card-h"><h3>Thông báo</h3></div><div className="card-b"><div className="list">{thongBao.data.slice(0, 5).map((n) => <div className="li" key={n.id}><div className="t1"><span>{n.noiDung}</span></div><div className="t2">{n.loai}, {ngayGio(n.thoiDiem)}</div></div>)}</div></div></div>}
            <div className="card mt-4"><div className="card-h"><Tabs gt={tab} onDoi={setTab} ds={[["diem", "Sổ điểm"], ["hd", "Hóa đơn"]]} /></div><div className="card-b">
              {tab === "diem" ? <Bang khoa={(d, i) => i} ds={k.soDiem} trong="Chưa có giao dịch điểm nào." cot={[{ t: "Ngày", r: (d) => ngay(d.thoiDiem) }, { t: "Nội dung", r: (d) => d.loai }, { t: "Hạn điểm", r: (d) => ngay(d.hanDiem) || "—" }, { t: "Điểm", num: 1, r: (d) => <b className={d.soDiem > 0 ? "success-t" : "danger-t"}>{dau(d.soDiem)}</b> }]} />
                : <Bang khoa="soHoaDon" ds={k.hoaDon} trong="Chưa có hóa đơn nào gắn với tài khoản." cot={[{ t: "Ngày", r: (h) => ngay(h.ngayKd) }, { t: "Số hóa đơn", b: 1, r: (h) => h.soHoaDon }, { t: "Thanh toán", num: 1, r: (h) => tien(h.tongPhaiTra) }, { t: "Điểm", num: 1, r: (h) => "+" + so(h.diemCong) }]} />}
            </div></div>
          </div>
        </div>
      );
    }}</Tai><Bao tb={tb} /></div>
  );
}
