import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { goiMonApi, hoaDonApi, khachCuaHoaDon } from "../api/services";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { CtxLine, Icon, Nhac } from "../shell";
import { ThongBao, useThaoTac } from "../shell/HopThoai";
import { docSo, gio, inHoaDon, so, tien } from "../shell/tien";

/* /man-hinh/F1-5-1?order=<id>. Từ hóa đơn bàn: tách (F1.5.2), thanh toán (F1.5.3); đề nghị giảm giá ngoài
   chương trình gửi sang hàng đợi duyệt của quản lý ca hoặc chủ quán (F1.5.4, QT-HD-02). */
export const meta = { screen: "F1.5.1", time: "21:48", api: true };

const NHOM_LY_DO = ["Món lỗi", "Phục vụ chậm", "Sự cố", "Khác"];

export default function ScreenF1_5_1() {
  const navigate = useNavigate();
  const [qs, setQs] = useSearchParams();
  const dsBan = useRef(null);
  const ds = useApi(() => hoaDonApi.banCho(), [], 10);
  const [caDangPhucVu, setCaDangPhucVu] = useState(false);
  const tatCa = ds.data || [];
  const orderId = Number(qs.get("order")) || (tatCa.find((x) => x.trangThaiBan === "Chờ thanh toán") || {}).orderId;
  /* Mặc định chỉ hiện bàn đã yêu cầu thanh toán, bàn chờ lâu đứng trước; bàn đang mở ở màn luôn hiện */
  const cho = tatCa.filter((x) => caDangPhucVu || x.trangThaiBan === "Chờ thanh toán" || x.hoaDonTam.length > 0 || x.orderId === orderId);
  const soDangPhucVu = tatCa.filter((x) => x.trangThaiBan !== "Chờ thanh toán").length;
  const b = cho.find((x) => x.orderId === orderId);
  const chonBan = (id) => { setQs({ order: id }, { replace: true }); };

  /* Hóa đơn tạm của order; có nhiều hơn một khi đã tách */
  const tamIds = b ? b.hoaDonTam.map((t) => t.id).join(",") : "";
  const hds = useApi(() => Promise.all(tamIds ? tamIds.split(",").map((id) => hoaDonApi.xem(id)) : []), [tamIds]);
  const [hdChon, setHdChon] = useState(null);
  const hoaDon = (hds.data || []).filter((x) => x.orderId === orderId && x.trangThai === "Tạm");
  const h = hoaDon.find((x) => x.id === hdChon) || hoaDon[0] || null;
  const od = useApi(() => (orderId ? goiMonApi.order(orderId) : Promise.resolve(null)), [orderId, b && b.tamTinh]);
  const o = od.data && od.data.id === orderId ? od.data : null;
  const ud = useApi(() => (h ? hoaDonApi.uuDai(h.id) : Promise.resolve(null)), [h && h.id]);

  const { busy, tb, setTb, chay } = useThaoTac();
  const [khach, setKhach] = useState("");
  const [moDeNghi, setMoDeNghi] = useState(false);
  const [soTien, setSoTien] = useState("");
  const [nhom, setNhom] = useState(NHOM_LY_DO[0]);
  const [lyDo, setLyDo] = useState("");
  useEffect(() => { setTb(null); setKhach(""); setMoDeNghi(false); setSoTien(""); setLyDo(""); setHdChon(null); }, [orderId, setTb]);

  /* Bấm đúp "Lập hóa đơn tạm": khóa tới khi hóa đơn hiện ra, vì mỗi lần lập lại tốn một số hóa đơn */
  const khoaLap = useRef(false);
  useEffect(() => { khoaLap.current = false; }, [orderId, h && h.id]);
  const lapMoi = async () => {
    if (khoaLap.current) return;
    khoaLap.current = true;
    if (!(await lap({}))) khoaLap.current = false;
  };

  const lam = async (fn, xong) => { const r = await chay(fn, xong); ds.reload(); hds.reload(); return r; };
  /* Lập lại là hủy hóa đơn tạm cũ: hiện ngay hóa đơn mới, không để màn giữ hóa đơn đã hủy trong lúc tải lại */
  const lapVaHien = async (d) => {
    const moi = await hoaDonApi.lap(orderId, d);
    hds.dat(() => moi);
    ds.dat((cu) => cu && cu.map((x) => (x.orderId === orderId ? { ...x, hoaDonTam: moi.map((m) => ({ id: m.id, soHoaDon: m.soHoaDon })) } : x)));
    return moi;
  };
  const lap = (d, xong) => lam(() => lapVaHien(d), xong);

  const deNghi = b ? b.deNghiGiam : null;
  const choDuyet = !!deNghi && deNghi.trangThai === "Chờ duyệt";
  const thanhToanDuoc = !!h && !choDuyet && !busy;
  const daTach = hoaDon.length > 1;
  const qrCho = o ? o.dong.filter((d) => d.trangThai === "Chờ xác nhận").length : 0;
  const tienGiam = docSo(soTien);
  const tyLe = b && b.tamTinh ? tienGiam / b.tamTinh : 0;

  const moThanhToan = () => navigate(`${screenPath("F1.5.3")}?hd=${h.id}`);
  /* Đã tách thì chỉ gắn vào hóa đơn đang chọn; chưa tách thì lập lại hóa đơn tạm */
  const ganVao = (d, xong) => (daTach ? lam(() => hoaDonApi.ganKhach(orderId, h.id, d), xong) : lap(d, xong));
  const ganKhach = () => {
    const v = khach.trim();
    ganVao(/^(\+?84|0)\d{9}$/.test(v.replace(/[\s.()-]/g, "")) ? { sdt: v } : { maThanhVien: v }, "Đã gắn tài khoản khách.");
  };
  const taoNhanh = () => lam(async () => {
    const sdt = khach.trim();
    await hoaDonApi.taoKhachNhanh(sdt);
    await (daTach ? hoaDonApi.ganKhach(orderId, h.id, { sdt }) : lapVaHien({ sdt }));
  }, "Đã tạo tài khoản và gắn vào hóa đơn.");
  const inTam = async () => { const r = await chay(() => hoaDonApi.in(h.id)); if (r) inHoaDon(r); };

  /* Phím tắt (CN-57): F2 chuyển tới danh sách bàn, F9 mở màn thanh toán nếu không bị khóa */
  useEffect(() => {
    const onKey = (e) => {
      if (e.key === "F2") { e.preventDefault(); dsBan.current && dsBan.current.focus(); }
      if (e.key === "F9" && thanhToanDuoc) { e.preventDefault(); moThanhToan(); }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  const dong = h ? h.dong : o ? o.dong.filter((d) => d.soLuongTinh > 0).map((d) => ({ id: d.id, ten: d.ten, soLuong: d.soLuongTinh, donGia: d.gia, thanhTien: d.thanhTien, dongOrderId: d.id })) : [];
  const goc = (id) => o && o.dong.find((d) => d.id === id);

  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">Hóa đơn › <b>{h ? h.soHoaDon : "chưa lập"}</b></div>
          <h1 className="mt-2">{b ? `Hóa đơn bàn ${b.ban}` : "Hóa đơn bàn"}</h1>
          <p className="ctx">{b ? `Order ${b.soOrder}, ${b.soKhach} khách, vào ${gio(b.gioVao)}` : <CtxLine />}</p>
        </div>
        <div className="acts">
          {h && <span className="tag s-warning">Tạm</span>}
          <span className="sm muted">F2 tìm bàn, F9 thanh toán</span>
        </div>
      </header>
      <div className="content stack">
        {ds.error && <ThongBao tb={{ ok: false, text: "Không tải được bàn: " + ds.error.message }} onThuLai={ds.reload} />}
        <ThongBao tb={tb} />
        {ds.data && (soDangPhucVu > 0 || caDangPhucVu) && (
          <label className="row sm" style={{ gap: 8 }}>
            <input type="checkbox" checked={caDangPhucVu} onChange={(e) => setCaDangPhucVu(e.target.checked)} />
            Hiện cả bàn đang phục vụ ({soDangPhucVu})
          </label>
        )}
        {ds.data && !cho.length && <div className="card"><div className="card-b"><p className="muted">Không có bàn nào chờ thanh toán.</p></div></div>}
        {ds.data && cho.length > 0 && (
          <div className="split-3">
            <div className="list" ref={dsBan} tabIndex={-1} aria-label="Bàn chờ thanh toán">
              <div className="list-h">{caDangPhucVu ? "Bàn đang mở" : "Bàn chờ thanh toán"}</div>
              {cho.map((x) => (
                <div className={"li" + (x.orderId === orderId ? " on" : "")} key={x.orderId} style={{ cursor: "pointer" }} onClick={() => chonBan(x.orderId)}>
                  <div className="t1">{x.ban} <span className={"tag " + (x.trangThaiBan === "Chờ thanh toán" ? "s-warning" : "s-brand")}>{x.trangThaiBan}</span></div>
                  <div className="t2">{x.soKhach} khách, {tien(x.tamTinh)}</div>
                </div>
              ))}
            </div>
            {!b ? <div className="card"><div className="card-b"><p className="muted">Order này đã đóng. Chọn bàn khác ở danh sách.</p></div></div> : (
              <>
                <div className="card">
                  <div className="card-b">
                    {!!b.monChuaRa?.length && <div className="mb-3"><Nhac loai="warning" icon="alert-circle">Còn món chưa ra: {b.monChuaRa.map((m) => `${m.ten} × ${m.soLuong} (${m.trangThai.toLowerCase()})`).join(", ")}. Hỏi lại phục vụ hoặc hủy món trước khi thu tiền.</Nhac></div>}
                    {daTach && (
                      <div className="chips" style={{ marginBottom: 12 }}>
                        {hoaDon.map((x) => (
                          <button type="button" key={x.id} className={"chip" + (x.id === h.id ? " on" : "")} onClick={() => setHdChon(x.id)}>{x.soHoaDon.slice(-4)} <span className="n">{tien(x.tongPhaiTra)}</span></button>
                        ))}
                      </div>
                    )}
                    <div className="tbl-wrap">
                      <table className="tbl compact">
                        <thead>
                          <tr><th>Món</th><th className="num">SL</th><th className="num">Đơn giá</th><th className="num">Thành tiền</th></tr>
                        </thead>
                        <tbody>
                          {dong.map((d) => {
                            const g = goc(d.dongOrderId);
                            return (
                              <tr key={d.id}>
                                <td>{d.ten}{g && g.soLuongTraLai ? <span className="sub">gọi {g.soLuongGoi}, trả lại {g.soLuongTraLai}</span> : null}</td>
                                <td className="num">{d.soLuong}</td>
                                <td className="num">{so(d.donGia)}</td>
                                <td className="num">{so(d.thanhTien)}</td>
                              </tr>
                            );
                          })}
                          {o && !dong.length && <tr><td colSpan={4} className="muted">Order chưa có món tính tiền.</td></tr>}
                        </tbody>
                      </table>
                    </div>
                    <p className="hint mt-2">Dòng lấy từ order, không thêm bớt món ở đây. Món đã hủy không tính.</p>
                    {h ? (
                      <div className="totals mt-4">
                        <div className="ln"><span>Tiền món</span><span>{tien(h.tamTinh)}</span></div>
                        <div className="ln">
                          <span>Ưu đãi{h.voucher ? `, voucher ${h.voucher.ma}` : h.chuongTrinh ? `, ${h.chuongTrinh.ma} ${h.chuongTrinh.ten}` : ""}</span>
                          <span>{h.tienGiamUuDai ? "−" : ""}{tien(h.tienGiamUuDai)}</span>
                        </div>
                        {h.tienGiamNgoaiCt > 0 && <div className="ln"><span>Giảm giá ngoài chương trình</span><span>−{tien(h.tienGiamNgoaiCt)}</span></div>}
                        <div className="ln"><span>Phụ thu (phòng riêng, ngày lễ)</span><span>{tien(h.phuThuPhongRieng + h.phuThuNgayLe)}</span></div>
                        <div className="ln">
                          <span>Phí decor (trừ cọc)</span>
                          {h.phiDecor ? <span>{tien(h.phiDecor)} − {tien(h.truCoc)}</span> : <span className="muted">Không có</span>}
                        </div>
                        <div className="ln big"><span>Tổng phải trả</span><span>{tien(h.tongPhaiTra)}</span></div>
                        {h.cocDuTraKhach > 0 && <div className="ln"><span>Cọc dư trả lại khách</span><b>{tien(h.cocDuTraKhach)}</b></div>}
                        <div className="ln muted cap"><span>Giá đã gồm thuế</span><span /></div>
                      </div>
                    ) : (
                      <div className="totals mt-4"><div className="ln big"><span>Tạm tính</span><span>{tien(b.tamTinh)}</span></div></div>
                    )}
                  </div>
                </div>
                <div className="stack">
                  {!h ? (
                    <div className="card">
                      <div className="card-b stack">
                        <p className="sm muted">Lập hóa đơn tạm để áp ưu đãi, gắn khách, in và thanh toán. Khách gọi thêm món thì hóa đơn tạm tự hủy, lập lại sau.</p>
                        {qrCho > 0 && <ThongBao tb={{ ok: false, text: `Còn ${qrCho} món gọi qua QR chờ phục vụ xác nhận nên chưa lập được hóa đơn.` }} />}
                        <button className="btn btn-primary btn-block btn-lg" disabled={busy || hds.loading || !b.tamTinh || qrCho > 0} onClick={lapMoi}>
                          <Icon name="receipt" />
                          Lập hóa đơn tạm
                        </button>
                      </div>
                    </div>
                  ) : (
                    <>
                      <div className="card">
                        <div className="card-b stack">
                          <h3>Tài khoản khách</h3>
                          {h.khach ? (
                            <div className="row between">
                              <div>
                                <b>{h.khach.hoTen || h.khach.maThanhVien}</b>
                                <div className="sm muted">{h.khach.hang}, {so(h.khach.diemHienCo)} điểm, gắn bằng {h.khach.cachGan}</div>
                              </div>
                              {(!daTach || !h.voucher) && <button className="btn btn-text btn-sm" disabled={busy} onClick={() => ganVao({}, "Đã bỏ tài khoản khách.")}>Bỏ gắn</button>}
                            </div>
                          ) : (
                            <>
                              <div className="row">
                                <input className="input grow" placeholder="Số điện thoại hoặc quét mã TV-…" aria-label="Số điện thoại hoặc mã thành viên" value={khach} onChange={(e) => setKhach(e.target.value)}
                                  onKeyDown={(e) => { if (e.key === "Enter" && khach.trim()) ganKhach(); }} />
                                <button className="btn btn-secondary" disabled={busy || !khach.trim()} onClick={ganKhach}>Gắn</button>
                              </div>
                              <p className="sm muted">{daTach ? `Khách này tích điểm theo hóa đơn ${h.soHoaDon.slice(-4)}. Voucher phải áp trước khi tách.` : "Gắn để khách tích điểm. Muốn dùng voucher phải quét mã thành viên."}</p>
                              <button className="btn btn-text btn-sm" style={{ alignSelf: "flex-start" }} disabled={busy || !/^0\d{9}$/.test(khach.trim())} onClick={taoNhanh}>
                                <Icon name="user-plus" />
                                Tạo nhanh tài khoản bằng số điện thoại
                              </button>
                            </>
                          )}
                        </div>
                      </div>
                      <div className="card">
                        <div className="card-b stack">
                          <h3>Ưu đãi, chỉ 1 ưu đãi</h3>
                          <div className="checklist">
                            <div className="ci">
                              <span className={"radio" + (h.voucher ? "" : " on")} />
                              <span className="grow">
                                <b>{h.chuongTrinh ? `${h.chuongTrinh.ma}, −${tien(h.tienGiamUuDai)}` : h.voucher ? "Chương trình giảm giá" : "Không có chương trình đủ điều kiện"}</b>
                                {h.chuongTrinh && <><br /><span className="cap muted">Tự áp, có lợi nhất cho khách</span></>}
                              </span>
                              {h.voucher && !daTach && <button className="btn btn-text btn-sm" disabled={busy} onClick={() => lap(khachCuaHoaDon(h))}>Bỏ voucher</button>}
                            </div>
                            {h.voucher && <div className="ci"><span className="radio on" /><b className="grow">Voucher {h.voucher.ma}, −{tien(h.tienGiamUuDai)}</b></div>}
                            {ud.data && !h.voucher && ud.data.voucher.map((v) => (
                              <div className="ci" key={v.id}>
                                <span className="radio" />
                                <span className="grow">
                                  <b>Voucher {v.loaiGiam === "%" ? `${v.mucGiam}%` : tien(v.mucGiam)}</b>
                                  <br />
                                  <span className="cap muted">hóa đơn từ {tien(v.hoaDonToiThieu)}, hạn {v.hanDung.slice(0, 10).split("-").reverse().join("/")}</span>
                                </span>
                                <button className="btn btn-text btn-sm" disabled={busy || daTach || ud.data.chiDungVoucherKhiQuetQr}
                                  title={ud.data.chiDungVoucherKhiQuetQr ? "Cần quét mã thành viên của khách" : undefined}
                                  onClick={async () => {
                                    const r = await lap({ ...khachCuaHoaDon(h), voucherId: v.id });
                                    if (r) setTb(r[0].voucher ? { ok: true, text: "Đã áp voucher." } : { ok: false, text: r[0].lyDoKhongApVoucher });
                                  }}>Dùng</button>
                              </div>
                            ))}
                            {!h.khach && <div className="ci" style={{ opacity: ".5" }}><span className="radio" /><span className="grow"><b>Voucher của khách</b><br /><span className="cap muted">Cần gắn tài khoản</span></span></div>}
                          </div>
                          {deNghi && deNghi.trangThai === "Từ chối" && <ThongBao tb={{ ok: false, text: `Đề nghị giảm ${tien(deNghi.soTienGiam)} bị từ chối: ${deNghi.lyDoTuChoi}` }} />}
                          {choDuyet ? (
                            <div className="banner b-info">
                              <Icon name="hourglass" />
                              <div className="grow">
                                Đã gửi đề nghị giảm {tien(deNghi.soTienGiam)} lúc {gio(deNghi.thoiDiem)}, chờ {deNghi.capDuyet.toLowerCase()} duyệt. Thanh toán sau khi có kết quả.
                              </div>
                            </div>
                          ) : deNghi && deNghi.trangThai === "Đã duyệt" ? null : moDeNghi ? (
                            <div className="stack">
                              <div className="field">
                                <label htmlFor="dn-tien">Số tiền giảm <span className="req">*</span></label>
                                <input id="dn-tien" className="input" inputMode="numeric" value={soTien} onChange={(e) => setSoTien(docSo(e.target.value) ? so(docSo(e.target.value)) : "")} placeholder="Ví dụ: 50.000" />
                                {tienGiam > 0 && <span className="hint">{(Math.round(tyLe * 1000) / 10).toLocaleString("vi-VN")}% tạm tính, {tyLe > 0.2 ? "trên 20% nên chủ quán duyệt" : "đến 20% nên quản lý ca duyệt"}</span>}
                              </div>
                              <div className="field">
                                <label htmlFor="dn-nhom">Nhóm lý do</label>
                                <select id="dn-nhom" className="input" value={nhom} onChange={(e) => setNhom(e.target.value)}>{NHOM_LY_DO.map((n) => <option key={n}>{n}</option>)}</select>
                              </div>
                              <div className="field">
                                <label htmlFor="dn-lydo">Lý do <span className="req">*</span></label>
                                <textarea id="dn-lydo" className="textarea" rows={2} value={lyDo} onChange={(e) => setLyDo(e.target.value)} placeholder="Ví dụ: món ra trễ, khách phàn nàn" />
                              </div>
                              <div className="row" style={{ justifyContent: "flex-end" }}>
                                <button className="btn btn-text btn-sm" onClick={() => setMoDeNghi(false)}>Hủy</button>
                                <button className="btn btn-primary btn-sm" disabled={busy || !(tienGiam > 0 && tienGiam <= b.tamTinh && lyDo.trim())}
                                  onClick={async () => { if (await lam(() => hoaDonApi.deNghiGiam(orderId, { loaiGiam: "Số tiền", mucGiam: tienGiam, nhomLyDo: nhom, lyDoChiTiet: lyDo.trim() }))) setMoDeNghi(false); }}>
                                  <Icon name="send" />
                                  Gửi duyệt
                                </button>
                              </div>
                            </div>
                          ) : (
                            <button className="btn btn-text btn-sm" style={{ alignSelf: "flex-start" }} onClick={() => setMoDeNghi(true)}>
                              <Icon name="percent" />
                              Đề nghị giảm giá ngoài chương trình
                            </button>
                          )}
                        </div>
                      </div>
                      <div className="card">
                        <div className="card-b stack">
                          <button className="btn btn-secondary btn-block" disabled={busy} onClick={inTam}>
                            <Icon name="printer" />
                            In hóa đơn tạm 80 mm
                          </button>
                          <Link className="btn btn-secondary btn-block" to={`${screenPath("F1.5.2")}?order=${orderId}`}>
                            <Icon name="split" />
                            Tách hóa đơn
                          </Link>
                          <button className="btn btn-primary btn-block btn-lg" disabled={!thanhToanDuoc} title={choDuyet ? "Đang chờ duyệt giảm giá" : undefined} onClick={moThanhToan}>
                            <Icon name="wallet" />
                            Thanh toán {tien(h.tongPhaiTra)}
                          </button>
                        </div>
                      </div>
                    </>
                  )}
                </div>
              </>
            )}
          </div>
        )}
      </div>
    </>
  );
}
