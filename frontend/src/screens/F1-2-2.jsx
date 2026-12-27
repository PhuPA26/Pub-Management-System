import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { goiMonApi } from "../api/services";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Icon } from "../shell";
import HopThoai, { ThongBao, useThaoTac } from "../shell/HopThoai";
import { gio, tien } from "../shell/tien";

/* Mở theo bàn: /man-hinh/F1-2-2?ban=B05 */
export const meta = { screen: "F1.2.2", time: "20:38", api: true };

const TAG = { "Chờ làm": "s-info", "Đang làm": "s-info", "Đã xong": "s-success", "Đã phục vụ": "s-neutral", "Đã hủy": "s-neutral", "Hủy sau chế biến": "s-danger" };
const TAG_BAN = { "Chờ thanh toán": "s-warning" };
const boDau = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/gi, "d").toLowerCase();
const bieuTuong = (m, loai) => (loai === "Đồ uống" ? "beer" : m.noiCheBien === "Bếp nướng" ? "flame" : /^lẩu/i.test(m.ten) ? "soup" : "utensils");

export default function ScreenF1_2_2() {
  const [qs] = useSearchParams();
  const ma = qs.get("ban");
  if (!ma) {
    return (
      <div className="tab-body">
        <h1>Order của bàn</h1>
        <p className="muted mt-2">Chọn bàn ở màn Bàn trong khu vực để mở order.</p>
        <Link className="btn btn-primary mt-4" to={screenPath("F1.2.1")}><Icon name="arrow-left" />Chọn bàn</Link>
      </div>
    );
  }
  return <OrderBan key={ma} ma={ma} />;
}

function OrderBan({ ma }) {
  const [nhom, setNhom] = useState(null);
  const [tim, setTim] = useState("");
  /* Món chưa gửi, giữ ở máy tới khi bấm Gửi: { monId, ten, gia, soLuong, ghiChu, loi } */
  const [gio_, setGio] = useState([]);
  const [hop, setHop] = useState(null);
  const td = useApi(() => goiMonApi.thucDon(), [], 30);
  const od = useApi(() => goiMonApi.orderCuaBan(ma), [ma], 10);
  const { busy, tb, setTb, chay } = useThaoTac();
  const o = od.data;

  const mon = (td.data || []).filter((n) => !nhom || n.nhom === nhom).flatMap((n) => n.mon.map((m) => ({ ...m, loai: n.loai })))
    .filter((m) => !tim.trim() || boDau(m.ten).includes(boDau(tim.trim())));
  const them = (m) => {
    setTb(null);
    setGio((g) => (g.some((x) => x.monId === m.id)
      ? g.map((x) => (x.monId === m.id ? { ...x, soLuong: x.soLuong + 1, loi: null } : x))
      : [...g, { monId: m.id, ten: m.ten, gia: m.gia, soLuong: 1, ghiChu: "", loi: null }]));
  };
  const sua = (monId, d) => setGio((g) => g.map((x) => (x.monId === monId ? { ...x, loi: null, ...d } : x)).filter((x) => x.soLuong > 0));
  const taiLai = () => { od.reload(); td.reload(); };

  const gui = async () => {
    const r = await chay(() => goiMonApi.guiMon(o.id, gio_.map((x) => ({ monId: x.monId, soLuong: x.soLuong, ghiChu: x.ghiChu.trim() || null }))));
    if (r) {
      /* Dòng bị chặn vì thiếu tồn thì giữ lại để sửa (QT-BG-03) */
      const chan = new Map(r.biChan.map((x) => [x.monId, x]));
      setGio((g) => g.filter((x) => chan.has(x.monId)).map((x) => ({ ...x, loi: `${chan.get(x.monId).lyDo}, còn ${chan.get(x.monId).soPhanConLai} phần` })));
      setTb(r.daGui.length ? { ok: true, text: `Đã gửi ${r.daGui.length} món xuống bếp, bar.` } : { ok: false, text: "Không gửi được món nào, xem dòng báo đỏ." });
    }
    taiLai();
  };
  const lam = async (fn, xong) => { await chay(fn, xong); taiLai(); };
  const trongHop = (fn) => async (...a) => { await fn(...a); taiLai(); };

  const qr = o ? o.dong.filter((d) => d.trangThai === "Chờ xác nhận") : [];
  const daGui = o ? o.dong.filter((d) => d.trangThai !== "Chờ xác nhận") : [];
  const tienGio = gio_.reduce((s, x) => s + x.gia * x.soLuong, 0);

  return (
    <>
      <div className="grid pv-grid" style={{ gridTemplateColumns: "minmax(0,1fr) clamp(380px, 33vw, 460px)", gap: "0", alignItems: "stretch" }}>
        <div className="tab-body" style={{ borderRight: "1px solid var(--border)" }}>
          <div className="row">
            <Link className="btn btn-text" to={screenPath("F1.2.1")}>
              <Icon name="arrow-left" />
              Bàn
            </Link>
            <h2 className="grow">Thực đơn</h2>
            <div className="search" style={{ width: "260px" }}>
              <Icon name="search" />
              <input className="input" placeholder="Tìm món" value={tim} onChange={(e) => setTim(e.target.value)} />
            </div>
          </div>
          <div className="chips scroll mt-3">
            <button type="button" className={"chip" + (nhom ? "" : " on")} onClick={() => setNhom(null)}>Tất cả</button>
            {(td.data || []).map((n) => (
              <button type="button" key={n.nhom} className={"chip" + (nhom === n.nhom ? " on" : "")} onClick={() => setNhom(n.nhom)}>{n.nhom}</button>
            ))}
          </div>
          {td.error && <div className="mt-3"><ThongBao tb={{ ok: false, text: "Không tải được thực đơn: " + td.error.message }} onThuLai={td.reload} /></div>}
          <div className="grid mt-4" style={{ gap: "12px", gridTemplateColumns: "repeat(auto-fill,minmax(300px,1fr))" }}>
            {mon.map((m) => {
              const het = m.trangThai !== "Đang bán" || m.soPhanConBan === 0;
              return (
                <div className={"dish" + (het ? " off" : "")} key={m.id}>
                  <div className="ph"><Icon name={bieuTuong(m, m.loai)} /></div>
                  <div>
                    <div className="nm">{m.ten} {het && <span className="tag s-danger nodot">Hết món</span>}</div>
                    <div className="pr">{tien(m.gia)} / {m.donViBan}</div>
                    {m.soPhanConBan != null && <div className="left">Còn {m.soPhanConBan} phần</div>}
                  </div>
                  <button type="button" className="btn-icon add" aria-label={"Thêm " + m.ten} disabled={het || !o} onClick={() => them(m)}>+</button>
                </div>
              );
            })}
          </div>
          {td.data && !mon.length && <p className="muted mt-4">Không có món nào khớp.</p>}
          <p className="hint mt-3">
            Số phần còn bán = tồn khả dụng ÷ định mức; tồn khả dụng = tồn sổ sách − lượng đang giữ. Món không ghi số phần là món chưa theo dõi định mức.
          </p>
        </div>
        <div style={{ display: "flex", flexDirection: "column", background: "var(--surface)" }}>
          <div style={{ padding: "16px 20px", borderBottom: "1px solid var(--border)" }}>
            <div className="row between">
              <h2>{ma}{o ? `, ${o.soKhach} khách` : ""}</h2>
              {o && <span className={"tag " + (TAG_BAN[o.trangThaiBan] || "s-brand")}>{o.trangThaiBan}</span>}
            </div>
            {o && <div className="sm muted">Order {o.soOrder}, vào {gio(o.thoiDiemMo)}{o.banGhep.length ? `, ghép ${o.banGhep.join(", ")}` : ""}</div>}
          </div>
          <div style={{ padding: "8px 20px", flex: "1" }}>
            {od.error && <ThongBao tb={{ ok: false, text: od.error.message }} onThuLai={od.reload} />}
            {qr.length > 0 && <div className="list-h" style={{ margin: "0 -20px" }}>Khách gọi qua QR</div>}
            {qr.map((d) => (
              <div className="ci row" key={d.id} style={{ background: "var(--warning-bg)", margin: "0 -20px", padding: "12px 20px" }}>
                <div className="grow">
                  <b>{d.ten} × {d.soLuongTinh}</b>
                  <div className="cap"><span className="tag s-warning">Chờ xác nhận</span> {gio(d.thoiDiemGoi)}, đã giữ tồn{d.ghiChu ? ", " + d.ghiChu : ""}</div>
                </div>
                <button className="btn btn-danger-o btn-sm" disabled={busy} onClick={() => lam(() => goiMonApi.tuChoiQr(d.id))}>Từ chối</button>
                <button className="btn btn-secondary btn-sm" disabled={busy} onClick={() => lam(() => goiMonApi.xacNhanQr(d.id))}>Xác nhận</button>
              </div>
            ))}
            <div className="list-h" style={{ margin: "0 -20px" }}>Món đã gửi</div>
            <div className="checklist">
              {daGui.map((d) => {
                const huy = d.trangThai === "Đã hủy" || d.trangThai === "Hủy sau chế biến";
                return (
                  <div className="ci" key={d.id} style={{ flexWrap: "wrap" }}>
                    <div className={"grow" + (huy ? " muted" : "")}>
                      <b className={huy ? "strike" : undefined}>{d.ten} × {huy ? d.soLuongGoi : d.soLuongTinh}</b>
                      <div className="cap muted">
                        {gio(d.thoiDiemGoi)}, {d.noiCheBien.toLowerCase()}
                        {["Chờ làm", "Đang làm"].includes(d.trangThai) ? `, hạn ${gio(d.hanRaMon)}` : ""}
                        {d.ghiChu ? ", " + d.ghiChu : ""}
                        {d.soLuongTraLai ? `, gọi ${d.soLuongGoi}, trả lại ${d.soLuongTraLai}` : ""}
                      </div>
                    </div>
                    <span className={"tag " + (d.mau === "Đỏ" ? "s-danger" : d.mau === "Vàng" ? "s-warning" : TAG[d.trangThai])}>{d.mau === "Đỏ" ? "Quá hạn" : d.trangThai}</span>
                    {d.huyChoDuyet ? <span className="tag s-warning">Chờ duyệt hủy {d.huyChoDuyet}</span> : (
                      <>
                        {d.trangThai === "Đã xong" && <button className="btn btn-primary btn-sm" disabled={busy} onClick={() => lam(() => goiMonApi.daPhucVu(d.id))}>Đã phục vụ</button>}
                        {d.trangThai === "Chờ làm" && <button className="btn btn-danger-o btn-sm" onClick={() => setHop({ loai: "huy", d })}>Hủy món</button>}
                        {d.traLaiDuoc && ["Đã xong", "Đã phục vụ"].includes(d.trangThai) && d.soLuongTinh > 0 && <button className="btn btn-text btn-sm" onClick={() => setHop({ loai: "tra", d })}>Trả lại</button>}
                        {["Đang làm", "Đã xong"].includes(d.trangThai) && !d.traLaiDuoc && <button className="btn btn-text btn-sm" onClick={() => setHop({ loai: "de-nghi", d })}>Đề nghị hủy</button>}
                        {d.trangThai === "Đã phục vụ" && d.soLuongTinh > 0 && <button className="btn btn-text btn-sm" onClick={() => setHop({ loai: "tra-mon", d })}>Khách trả món</button>}
                      </>
                    )}
                  </div>
                );
              })}
              {o && !daGui.length && <p className="sm muted mt-2">Chưa gửi món nào.</p>}
            </div>
            <div className="list-h" style={{ margin: "0 -20px" }}>Chưa gửi</div>
            {gio_.map((x) => (
              <div className="ci row" key={x.monId} style={{ background: x.loi ? "var(--danger-bg)" : "var(--accent-100)", margin: "0 -20px", padding: "12px 20px" }}>
                <div className="grow">
                  <b>{x.ten}</b>
                  <input className="input sm mt-2" placeholder="Thêm ghi chú" aria-label={"Ghi chú món " + x.ten} value={x.ghiChu} onChange={(e) => sua(x.monId, { ghiChu: e.target.value })} />
                  {x.loi && <div className="errmsg"><Icon name="alert-circle" />{x.loi}</div>}
                </div>
                <span className="stepper sm">
                  <button type="button" aria-label="Bớt 1" onClick={() => sua(x.monId, { soLuong: x.soLuong - 1 })}>−</button>
                  <b>{x.soLuong}</b>
                  <button type="button" aria-label="Thêm 1" onClick={() => sua(x.monId, { soLuong: x.soLuong + 1 })}>+</button>
                </span>
              </div>
            ))}
            {!gio_.length && <p className="sm muted mt-2">Bấm + ở thực đơn để thêm món.</p>}
          </div>
          <div className="pv-gui">
            <ThongBao tb={tb} />
            <div className="row between sm mt-2">
              <span className="muted">Tạm tính (giá đã gồm thuế)</span>
              <b>{tien((o ? o.tamTinh : 0) + tienGio)}</b>
            </div>
            <button className="btn btn-primary btn-block btn-lg mt-3" disabled={busy || !o || !gio_.length} onClick={gui}>
              <Icon name="send" />
              {gio_.length ? `Gửi bếp/bar (${gio_.length} món)` : "Không còn món chưa gửi"}
            </button>
            {o && o.trangThaiBan === "Đang phục vụ" && !gio_.length && o.tamTinh > 0 && (
              <button className="btn btn-secondary btn-block mt-2" disabled={busy} onClick={() => lam(() => goiMonApi.yeuCauThanhToan(ma), (r) => ["Đã báo thu ngân, bàn chờ thanh toán.", ...((r && r.canhBao) || [])].join(" "))}>
                <Icon name="receipt" />
                Yêu cầu thanh toán
              </button>
            )}
          </div>
        </div>
      </div>
      {hop && hop.loai === "huy" && (
        <HopThoai tieuDe={"Hủy món " + hop.d.ten} moTa="Bếp chưa làm nên hủy ngay, không cần duyệt; lượng giữ tồn được trả lại." toiDa={hop.d.soLuongTinh} nut="Hủy món"
          onOk={trongHop((sl, ly) => goiMonApi.huyDong(hop.d.id, sl, ly))} onDong={() => setHop(null)} />
      )}
      {hop && hop.loai === "de-nghi" && (
        <HopThoai tieuDe={"Đề nghị hủy " + hop.d.ten} moTa="Món đã chế biến: quản lý ca duyệt thì mới bỏ khỏi hóa đơn." toiDa={hop.d.soLuongTinh} nut="Gửi đề nghị"
          onOk={trongHop((sl, ly) => goiMonApi.deNghiHuy(hop.d.id, sl, ly))} onDong={() => setHop(null)} />
      )}
      {hop && hop.loai === "tra-mon" && (
        <HopThoai tieuDe={"Khách trả " + hop.d.ten} moTa="Món đã ra bàn bị lỗi hoặc nhầm. Quản lý ca duyệt thì bếp làm lại phần mới, hoặc bỏ món khỏi hóa đơn." toiDa={hop.d.soLuongTinh}
          cach={{ nhan: "Khách muốn", ds: ["Làm lại", "Bỏ khỏi hóa đơn"] }} nut="Gửi quản lý ca"
          onOk={trongHop((sl, ly, cach) => goiMonApi.khachTraMon(hop.d.id, sl, ly, cach))} onDong={() => setHop(null)} />
      )}
      {hop && hop.loai === "tra" && (
        <HopThoai tieuDe={"Trả lại " + hop.d.ten} moTa="Chỉ nhận lại đồ uống chưa mở." toiDa={hop.d.soLuongTinh} canLyDo={false} nut="Trả lại"
          onOk={trongHop((sl) => goiMonApi.traLai(hop.d.id, sl))} onDong={() => setHop(null)} />
      )}
    </>
  );
}
