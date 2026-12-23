import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { khach } from "../api/client";
import { useApi } from "../api/useApi";
import { Bao, Icon, Tag, Tai, useLam } from "../shell";
import { ChiTietMon, nenMon } from "../shell/khach";
import { useTenBan } from "../shell/SiteFrame";
import { sl, so, tien } from "../shell/tien";

export const meta = { screen: "F1.8.5", frame: "qr", api: true };

export default function ScreenF1_8_5() {
  const ma = useSearchParams()[0].get("ban");
  if (!ma) return (
    <div className="qr-wrap"><div className="qr-body center" style={{ paddingTop: 80 }}><Icon name="qr-code" style={{ width: 56, height: 56 }} /><h2>Quét mã QR trên bàn</h2><p className="muted">Mỗi bàn có mã riêng để món được mang đến đúng chỗ. Mở camera điện thoại và quét mã dán trên bàn.</p><Link className="btn btn-secondary" to="/thuc-don">Xem thực đơn</Link></div></div>
  );
  return <TrangBan ma={ma} />;
}

/* Hộp chi tiết món: giữ nguyên trang gọi món phía sau để không mất các món đang chọn */
function HopMon({ onDong, children }) {
  const nut = useRef(null), dong = useRef(onDong);
  dong.current = onDong;
  useEffect(() => {
    const truoc = document.activeElement;
    nut.current.focus();
    const phim = (e) => { if (e.key === "Escape") dong.current(); };
    document.addEventListener("keydown", phim);
    return () => { document.removeEventListener("keydown", phim); if (truoc && truoc.isConnected) truoc.focus(); };
  }, []);
  return (
    <div className="overlay hop-mon" role="dialog" aria-modal="true" aria-labelledby="mon-ct-ten" onClick={(e) => { if (e.target === e.currentTarget) onDong(); }}>
      <div className="modal"><button ref={nut} type="button" className="btn-icon hop-mon-x" aria-label="Đóng" onClick={onDong}><Icon name="x" /></button>{children}</div>
    </div>
  );
}

function TrangBan({ ma }) {
  const goc = "/app-khach/ban/" + encodeURIComponent(ma);
  const q = useApi(() => khach.get(goc), [goc], 15);
  const td = useApi(() => khach.get("/app-khach/thuc-don"), [], 60);
  const { lam, busy, tb } = useLam(() => { q.reload(); td.reload(); });
  const [tab, setTab] = useState("thuc-don");
  const [nhom, setNhom] = useState(null);
  const [gio, setGio] = useState({});
  const [xem, setXem] = useState(null); /* id món đang mở chi tiết */
  useTenBan(q.data && "Bàn " + q.data.ban);
  /* Order lúc mở trang: bàn đổi sang nhóm khách khác thì trang này hết hiệu lực, phải quét lại mã */
  const [phien, setPhien] = useState(null);
  const soOrder = q.data && q.data.order ? q.data.order.soOrder : null;
  useEffect(() => { if (soOrder && !phien) setPhien(soOrder); }, [soOrder, phien]);
  return (
    <div className="qr-wrap"><Tai q={q}>{(b) => phien && phien !== soOrder ? (
      <div className="qr-body center" style={{ paddingTop: 80 }}><Icon name="qr-code" style={{ width: 56, height: 56 }} /><h2>Lượt gọi món đã kết thúc</h2><p className="muted">Bàn đã thanh toán hoặc bạn đã chuyển bàn. Quét lại mã QR trên bàn đang ngồi để gọi món.</p><Link className="btn btn-secondary" to="/thuc-don">Xem thực đơn</Link></div>
    ) : <Tai q={td}>{(t) => {
      const o = b.order, dong = o ? o.dong : [];
      const cho = dong.filter((d) => d.trangThai === "Chờ xác nhận"), tienCho = cho.reduce((s, d) => s + d.thanhTien, 0); /* máy chủ cộng cả món chờ xác nhận vào tạm tính; khách thấy tách riêng */
      const tam = o ? o.tamTinh - tienCho : 0;
      const ds = [...(t.banChay.length ? [["Bán chạy", t.banChay]] : []), ...t.nhom.map((n) => [n.nhom, n.mon])];
      const dang = ds.find(([n]) => n === nhom) || ds[0] || ["", []];
      const mon = Object.fromEntries(t.nhom.flatMap((n) => n.mon).map((m) => [m.id, m]));
      const chon = Object.entries(gio).filter(([id]) => mon[id]);
      const tong = chon.reduce((s, [id, n]) => s + n * mon[id].gia, 0);
      const them = (id, n) => setGio((g) => { const x = { ...g, [id]: Math.min(50, Math.max(0, (g[id] || 0) + n)) }; if (!x[id]) delete x[id]; return x; });
      const gui = async () => {
        const r = await lam(() => khach.post(goc + "/goi-mon", { soOrder, dong: chon.map(([id, n]) => ({ monId: Number(id), soLuong: n })) }), (k) => (k.daGui.length ? `Đã gửi ${k.daGui.length} món, chờ phục vụ xác nhận. ` : "") + k.biChan.map((x) => `${x.ten}: không đủ, còn ${x.soPhanConLai} phần`).join("; "));
        if (r) setGio(Object.fromEntries(r.biChan.map((x) => [x.monId, x.soPhanConLai]).filter(([, n]) => n > 0)));
      };
      const mXem = mon[xem];
      const nutChon = (m, lon) => gio[m.id] ? <span className={"stepper" + (lon ? "" : " sm")}><button type="button" aria-label={"Bớt " + m.ten} onClick={() => them(m.id, -1)}>−</button><b>{gio[m.id]}</b><button type="button" aria-label={"Thêm " + m.ten} onClick={() => them(m.id, 1)}>+</button></span>
        : lon ? <button type="button" className="btn btn-primary btn-lg" disabled={!m.conBan || !b.dangPhucVu} onClick={() => them(m.id, 1)}><Icon name="plus" />Chọn món này</button>
          : <button type="button" className="btn-icon sm add" aria-label={"Chọn " + m.ten} disabled={!m.conBan || !b.dangPhucVu} onClick={() => them(m.id, 1)}><Icon name="plus" /></button>;
      const T = (k, i, n) => <a href={"#" + k} className={tab === k ? "on" : undefined} onClick={(e) => { e.preventDefault(); setTab(k); }}><Icon name={i} />{n}</a>;
      return (
        <>
          <div className="qr-body">
            {b.choThanhToan && <div className="banner b-warning"><Icon name="info" /><div className="grow">Bàn {b.ban} đang chờ thanh toán nên chưa gọi thêm được. Nhờ nhân viên nếu bạn muốn gọi tiếp.</div></div>}
            {!b.dangPhucVu && !b.choThanhToan && <div className="banner b-warning"><Icon name="info" /><div className="grow">Bàn {b.ban} chưa được mở. Nhờ nhân viên xếp bàn, rồi bạn gọi món được ngay. Trong lúc chờ cứ xem thực đơn.</div></div>}
            {tab === "da-goi" && <><div><h2>Món đã gọi</h2><div className="sm muted">Món chờ xác nhận chưa tính vào tạm tính</div></div>
              <div className="checklist">{dong.map((d) => <div className="ci" key={d.id}><span className="grow"><b>{d.ten}</b> × {sl(d.soLuongTinh)}<span className="sub muted">{tien(d.thanhTien)}</span></span><Tag mau={d.trangThai === "Chờ xác nhận" ? "s-warning" : d.trangThai === "Đã phục vụ" ? "s-success" : "s-info"}>{d.trangThai}</Tag>{d.trangThai === "Chờ xác nhận" && d.nguon === "QR" && <button type="button" className="btn btn-text btn-sm" disabled={busy} onClick={() => lam(() => khach.post(`${goc}/dong/${d.id}/huy`), "Đã hủy món")}>Hủy</button>}</div>)}{!dong.length && <p className="muted">Bàn chưa gọi món nào.</p>}</div>
              {o && (o.dongBiTuChoi || []).map((d) => <div className="banner b-warning" key={d.id}><Icon name="alert-triangle" /><div className="grow"><b>{d.ten} × {sl(d.soLuong)} không nhận được.</b> {d.lyDo}. Món này không tính tiền; cần hỏi thêm thì gọi phục vụ.</div></div>)}
              <div className="row between"><span className="muted">Tạm tính (giá đã gồm thuế)</span><b>{tien(tam)}</b></div></>}
            {tab === "thanh-toan" && <><h2>Gọi thanh toán</h2><div className="row between"><span className="muted">Tạm tính</span><b>{tien(tam)}</b></div>
              <p className="sm muted">Hóa đơn chính thức do thu ngân lập, đã áp chương trình giảm giá hoặc voucher có lợi nhất cho bạn.{cho.length > 0 && ` Còn ${cho.length} món chờ phục vụ xác nhận, được tính nếu phục vụ nhận.`}</p>
              {o && o.dangGoiThanhToan ? <div className="banner b-success"><Icon name="check-circle-2" /><div className="grow">Đã báo phục vụ khu {b.khuVuc}. Nhân viên sẽ mang hóa đơn đến bàn. <button type="button" className="btn btn-text btn-sm" disabled={busy} onClick={() => lam(() => khach.post(goc + "/huy-goi-thanh-toan"), "Đã hủy yêu cầu")}>Hủy yêu cầu</button></div></div>
                : <button type="button" className="btn btn-primary btn-block btn-lg" disabled={busy || !o || !dong.length} onClick={() => lam(() => khach.post(goc + "/goi-thanh-toan"), "Đã gọi nhân viên")}><Icon name="bell-ring" />Gọi nhân viên thanh toán</button>}</>}
            {tab === "thuc-don" && <>
              <div><h2>Thực đơn</h2><div className="sm muted">Món gọi được phục vụ khu {b.khuVuc} xác nhận rồi mới chuyển bếp</div></div>
              {cho.length > 0 && <div className="banner b-warning"><Icon name="hourglass" /><div className="grow"><b>{cho.map((d) => `${d.ten} × ${sl(d.soLuongTinh)}`).join(", ")}</b> đang chờ phục vụ xác nhận. Quán đã giữ hàng cho bạn.</div></div>}
              <div className="chips scroll">{ds.map(([n]) => <button type="button" key={n} className={"chip" + (dang[0] === n ? " on" : "")} onClick={() => setNhom(n)}>{n}</button>)}</div>
              {dang[1].map((m) => <div className={"dish" + (m.conBan ? "" : " off")} key={m.id}>
                <button type="button" className="dish-xem" aria-label={"Xem chi tiết " + m.ten} onClick={() => setXem(m.id)}>
                  <span className="ph img" style={nenMon(m, true)} />
                  <span className="grow"><span className="nm">{m.ten}{!m.conBan && <> <Tag mau="s-danger nodot">Hết món</Tag></>}</span><span className="pr">{tien(m.gia)} / {m.donViBan}</span><span className="why tg"><Icon name="clock-3" />Khoảng {m.thoiGianPhut} phút</span>{m.banChay && <span className="why"><Icon name="trending-up" />{dang[0] === "Bán chạy" ? m.banChay : "Bán chạy"}</span>}</span>
                </button>
                {nutChon(m)}
              </div>)}
            </>}
          </div>
          {mXem && <HopMon onDong={() => setXem(null)}><ChiTietMon m={mXem} Ten="h2" doUong={t.nhom.find((n) => n.mon.includes(mXem)).loai !== "Món ăn"}>
            {nutChon(mXem, true)}{!b.dangPhucVu && <p className="sm muted">Bàn chưa gọi món được lúc này.</p>}
          </ChiTietMon></HopMon>}
          <div className="qr-dock">
            {chon.length > 0 ? <button type="button" className="btn btn-primary btn-block btn-lg" disabled={busy} onClick={gui}><Icon name="send" />Gửi {chon.reduce((s, [, n]) => s + n, 0)} phần, {tien(tong)}</button>
              : <div className="qr-cart"><span>Tạm tính {tien(tam)}</span>{tienCho > 0 && <span className="sm" style={{ opacity: 0.85 }}>+ {so(tienCho)} đ chờ xác nhận</span>}</div>}
            <div className="qr-tabs">{T("thuc-don", "book-open", "Thực đơn")}{T("da-goi", "list-checks", "Món đã gọi")}{T("thanh-toan", "receipt", "Gọi thanh toán")}</div>
          </div>
        </>
      );
    }}</Tai>}</Tai><Bao tb={tb} /></div>
  );
}
