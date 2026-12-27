import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { hoaDonApi } from "../api/services";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { CtxLine, Icon, useScreen } from "../shell";
import { ThongBao, useThaoTac } from "../shell/HopThoai";
import { docSo, inHoaDon, so, tien } from "../shell/tien";

/* /man-hinh/F1-5-3?hd=<id hóa đơn> */
export const meta = { screen: "F1.5.3", time: "21:50", api: true };

const ICON = { TM: "banknote", CK: "qr-code", THE: "credit-card" };

export default function ScreenF1_5_3() {
  const [qs] = useSearchParams();
  const id = Number(qs.get("hd"));
  if (!id) {
    return (
      <div className="content">
        <h1>Thanh toán hóa đơn</h1>
        <p className="muted mt-2">Chọn hóa đơn ở màn Hóa đơn bàn rồi bấm Thanh toán.</p>
        <Link className="btn btn-primary mt-4" to={screenPath("F1.5.1")}><Icon name="arrow-left" />Hóa đơn bàn</Link>
      </div>
    );
  }
  return <ThanhToan key={id} id={id} />;
}

function ThanhToan({ id }) {
  const { who } = useScreen();
  const hd = useApi(() => hoaDonApi.xem(id), [id]);
  const pt = useApi(() => hoaDonApi.phuongThuc(), []);
  const { busy, tb, chay } = useThaoTac();
  /* khoản: { pt, soTien, khachDua, maGd }; khachDua trống nghĩa là khách đưa đúng số tiền */
  const [khoan, setKhoan] = useState(null);
  const [kq, setKq] = useState(null);
  const h = kq || hd.data;
  const cacPt = pt.data || [];

  useEffect(() => {
    if (khoan || !hd.data || !pt.data) return;
    const tm = pt.data.find((p) => p.laTienMat) || pt.data[0];
    setKhoan(tm && hd.data.tongPhaiTra > 0 ? [{ pt: tm, soTien: hd.data.tongPhaiTra, khachDua: "", maGd: "" }] : []);
  }, [khoan, hd.data, pt.data]);

  if ((hd.error && !hd.data) || (pt.error && !pt.data)) return /* đã có hóa đơn trên màn thì giữ nguyên các khoản đang nhập */ <div className="content"><ThongBao tb={{ ok: false, text: (hd.error || pt.error).message }} onThuLai={() => { hd.reload(); pt.reload(); }} /></div>;
  if (!h || !khoan) return <div className="content"><p className="muted">Đang tải hóa đơn…</p></div>;

  const daTT = h.trangThai === "Đã thanh toán";
  const daHuy = h.trangThai === "Đã hủy";
  const tong = khoan.reduce((s, k) => s + k.soTien, 0);
  const conLai = h.tongPhaiTra - tong;
  const sua = (i, d) => setKhoan((ds) => ds.map((k, j) => (j === i ? { ...k, ...d } : k)));
  const them = (p) => setKhoan((ds) => [...ds, { pt: p, soTien: Math.max(0, conLai), khachDua: "", maGd: "" }]);
  const thieu = khoan.find((k) => k.soTien <= 0) ? "Mỗi khoản phải lớn hơn 0."
    : khoan.find((k) => k.pt.laTienMat && k.khachDua && docSo(k.khachDua) < k.soTien) ? "Tiền khách đưa ít hơn số tiền mặt phải thu."
    : khoan.find((k) => k.pt.batBuocMaGd && !k.maGd.trim()) ? "Nhập mã giao dịch cho khoản không phải tiền mặt." : "";
  const duoc = !daTT && !daHuy && (khoan.length > 0 || h.tongPhaiTra === 0) && conLai === 0 && !thieu;
  const ck = cacPt.find((p) => p.soTaiKhoan);
  const khoanCk = khoan.find((k) => ck && k.pt.id === ck.id);

  const inLai = async () => { const r = await chay(() => hoaDonApi.in(id)); if (r) inHoaDon(r); };
  const thanhToan = async () => {
    const r = await chay(() => hoaDonApi.thanhToan(id, h.phienBan, khoan.map((k) => ({
      phuongThucTtId: k.pt.id, soTien: k.soTien,
      tienKhachDua: k.pt.laTienMat ? (docSo(k.khachDua) || k.soTien) : null, maGiaoDich: k.maGd.trim() || null,
    }))));
    if (!r) return hd.reload(); /* hóa đơn có thể vừa đổi ở máy khác: lấy lại phiên bản và tổng tiền */
    setKq(r);
    inLai();
  };

  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">Hóa đơn › <b>{h.soHoaDon}</b> › Thanh toán</div>
          <h1 className="mt-2">Thanh toán {h.ban}</h1>
          <p className="ctx"><CtxLine extra={"Thu ngân " + who} /></p>
        </div>
        <div className="acts"><span className={"tag " + (daTT ? "s-success" : daHuy ? "s-danger" : "s-warning")}>{h.trangThai}</span></div>
      </header>
      <div className="content stack">
        <ThongBao tb={tb} />
        {kq && kq.canhBao && kq.canhBao.map((x) => <ThongBao key={x} tb={{ ok: false, text: x }} />)}
        {daHuy && <ThongBao tb={{ ok: false, text: `Hóa đơn đã hủy: ${h.lyDoHuy}. Lập lại ở màn Hóa đơn bàn.` }} />}
        {daTT && (
          <div className="banner b-success" role="status">
            <Icon name="check-circle-2" />
            <div className="grow">
              <b>Đã thanh toán {h.ban}, {tien(h.tongPhaiTra)}.</b>
              {h.khoan.some((k) => k.tienThua > 0) && ` Trả lại khách ${tien(h.khoan.reduce((s, k) => s + (k.tienThua || 0), 0))}.`}
              {h.diemCong ? ` Khách được cộng ${so(h.diemCong)} điểm.` : ""}
              {kq && !kq.orderDaDong ? " Bàn còn hóa đơn tách chưa thanh toán." : ""}
            </div>
            <button className="btn btn-secondary btn-sm" disabled={busy} onClick={inLai}>In lại</button>
            <Link className="btn btn-primary btn-sm" to={screenPath("F1.5.1") + (kq && !kq.orderDaDong ? "?order=" + h.orderId : "")}>{kq && !kq.orderDaDong ? "Hóa đơn còn lại" : "Bàn khác"}</Link>
          </div>
        )}
        <div className="split-r" style={{ gridTemplateColumns: "minmax(0,1fr) 420px" }}>
          <div className="stack-lg">
            <div className="card">
              <div className="card-b">
                <div className="row between">
                  <h3>Các khoản thanh toán</h3>
                  {!daTT && !daHuy && (
                    <div className="chips">
                      {cacPt.map((p) => <button type="button" className="chip" key={p.id} onClick={() => them(p)}>+ {p.ten}</button>)}
                    </div>
                  )}
                </div>
                <div className="tbl-wrap mt-3">
                  <table className="tbl">
                    <thead><tr><th>Phương thức</th><th className="num">Số tiền</th><th>Chi tiết</th><th /></tr></thead>
                    <tbody>
                      {daTT ? h.khoan.map((k) => (
                        <tr key={k.id}>
                          <td className="b">{k.phuongThuc.ten}</td>
                          <td className="num">{so(k.soTien)}</td>
                          <td className="sm">{k.maGiaoDich ? "Mã giao dịch " + k.maGiaoDich : `Khách đưa ${so(k.tienKhachDua)}, tiền thừa ${so(k.tienThua)}`}</td>
                          <td />
                        </tr>
                      )) : khoan.map((k, i) => (
                        <tr key={i}>
                          <td className="b"><span className="row"><Icon name={ICON[k.pt.ma] || "wallet"} />{k.pt.ten}</span></td>
                          <td className="num">
                            <input className="input sm num" aria-label={"Số tiền " + k.pt.ten} inputMode="numeric" style={{ width: "140px", marginLeft: "auto" }} value={k.soTien ? so(k.soTien) : ""} onChange={(e) => sua(i, { soTien: docSo(e.target.value) })} />
                          </td>
                          <td className="sm">
                            {k.pt.laTienMat ? (
                              <span className="row" style={{ gap: 8 }}>
                                Khách đưa
                                <input className="input sm num" aria-label="Tiền khách đưa" inputMode="numeric" style={{ width: "120px" }} placeholder={so(k.soTien)} value={k.khachDua} onChange={(e) => sua(i, { khachDua: docSo(e.target.value) ? so(docSo(e.target.value)) : "" })} />
                                thừa <b>{so(Math.max(0, (docSo(k.khachDua) || k.soTien) - k.soTien))}</b>
                              </span>
                            ) : (
                              <span className="row" style={{ gap: 8 }}>
                                Mã giao dịch
                                <input className="input sm" aria-label={"Mã giao dịch " + k.pt.ten} style={{ width: "160px" }} value={k.maGd} onChange={(e) => sua(i, { maGd: e.target.value })} />
                              </span>
                            )}
                          </td>
                          <td className="num"><button type="button" className="btn-icon sm" aria-label={"Bỏ khoản " + k.pt.ten} onClick={() => setKhoan((ds) => ds.filter((_, j) => j !== i))}><Icon name="x" className="ic-sm" /></button></td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
            {khoanCk && !daTT && (
              <div className="card">
                <div className="card-b sm">
                  <h3>Thông tin chuyển khoản</h3>
                  <dl className="kv mt-2">
                    <dt>Số tiền</dt>
                    <dd>{tien(khoanCk.soTien)}</dd>
                    <dt>Nội dung</dt>
                    <dd>{(ck.mauNoiDungCk || "{so_hoa_don}").replace("{so_hoa_don}", h.soHoaDon)}</dd>
                    <dt>Tài khoản</dt>
                    <dd>{ck.soTaiKhoan}, {ck.nganHang}, {ck.chuTaiKhoan}</dd>
                  </dl>
                  <p className="hint mt-2">Thu ngân nhập mã giao dịch khi đối chiếu đã nhận tiền.</p>
                </div>
              </div>
            )}
          </div>
          <div className="card">
            <div className="card-b">
              <div className="totals">
                <div className="ln"><span>Tiền món</span><span>{tien(h.tamTinh)}</span></div>
                <div className="ln"><span>Ưu đãi {h.voucher ? h.voucher.ma : h.chuongTrinh ? h.chuongTrinh.ma : ""}</span><span>{h.tienGiamUuDai ? "−" : ""}{tien(h.tienGiamUuDai)}</span></div>
                {h.tienGiamNgoaiCt > 0 && <div className="ln"><span>Giảm giá ngoài chương trình</span><span>−{tien(h.tienGiamNgoaiCt)}</span></div>}
                <div className="ln"><span>Phụ thu</span><span>{tien(h.phuThuPhongRieng + h.phuThuNgayLe)}</span></div>
                {h.phiDecor > 0 && <div className="ln"><span>Phí decor (trừ cọc)</span><span>{tien(h.phiDecor)} − {tien(h.truCoc)}</span></div>}
                <div className="ln big"><span>Phải trả</span><span>{tien(h.tongPhaiTra)}</span></div>
                {h.cocDuTraKhach > 0 && <div className="ln"><span>Cọc dư trả lại khách bằng tiền mặt</span><b>{tien(h.cocDuTraKhach)}</b></div>}
                {!daTT && (
                  <>
                    <div className="divider" />
                    {khoan.map((k, i) => <div className="ln" key={i}><span>{k.pt.ten}</span><span>{tien(k.soTien)}</span></div>)}
                    <div className="ln sum"><span>{conLai < 0 ? "Thừa" : "Còn lại"}</span><span className={conLai ? "warning-t" : "success-t"}>{tien(Math.abs(conLai))}</span></div>
                  </>
                )}
              </div>
              {!daTT && !daHuy && (
                <>
                  <div className={"banner mt-3 " + (duoc ? "b-success" : "b-warning")}>
                    <Icon name={duoc ? "check-circle-2" : "info"} />
                    <div className="grow">{duoc ? "Tổng các khoản bằng tổng phải trả." : conLai ? "Tổng các khoản phải bằng tổng phải trả." : thieu || "Thêm khoản thanh toán."}</div>
                  </div>
                  <button className="btn btn-primary btn-block btn-lg mt-4" disabled={!duoc || busy} onClick={thanhToan}>
                    <Icon name="check" />
                    Thanh toán và in hóa đơn 80 mm
                  </button>
                  <p className="hint mt-3">
                    Xác nhận là một giao dịch: hóa đơn Đã thanh toán, đóng order, trừ kho theo định mức, bàn {h.ban} Chờ dọn.
                    Lỗi ở bất kỳ bước nào thì hoàn tác toàn bộ.
                  </p>
                </>
              )}
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
