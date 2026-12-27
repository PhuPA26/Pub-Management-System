import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, Chips, Chon, Chu, Dai, Hop, DanhSach, Kv, Nhac, Nut, Tag, Tai, The, Tich, Tien, Trang, Truong, XacNhan, useForm, useLam, useScreen } from "../shell";
import { ngay, ngayGio, so, tien } from "../shell/tien";

/* ?hoaDon=<id>: lập phiếu cho hóa đơn; ?id=<phiếu>: xem phiếu */
export const meta = { screen: "F1.5.6", api: true };

export default function ScreenF1_5_6() {
  const { role } = useScreen();
  const [qs, setQs] = useSearchParams();
  const [loc, setLoc] = useState("");
  const hd = role === "thungan" ? Number(qs.get("hoaDon")) : 0;
  const q = useApi(() => http.get("/hoan-tien"), [], 20);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Phiếu hoàn tiền" tb={tb} ctx="Trong ngày kinh doanh của hóa đơn thì quản lý ca duyệt, quá ngày thì chủ quán duyệt"
      crumb={hd ? <button type="button" className="btn btn-text btn-sm" onClick={() => setQs({})}>← Danh sách phiếu</button> : null}
      toolbar={!hd && q.data && <Chips gt={loc} onDoi={setLoc} ds={[["", "Tất cả", q.data.length], ...["Chờ duyệt", "Đã duyệt", "Từ chối"].map((t) => [t, t, q.data.filter((x) => x.trangThai === t).length])]} />}>
      {hd ? <Lap id={hd} lam={lam} busy={busy} onXong={(id) => setQs({ id })} /> : (
        <Tai q={q}>{(tat) => {
          const ds = tat.filter((x) => !loc || x.trangThai === loc);
          const x = ds.find((p) => p.id === Number(qs.get("id"))) || ds[0];
          return (
            <div className="split">
              <DanhSach chon={x && x.id} onChon={(id) => setQs({ id }, { replace: true })} trong="Chưa có phiếu hoàn tiền." ds={ds.map((p) => ({ k: p.id, t1: p.soPhieu, tag: <Tag>{p.trangThai}</Tag>, t2: `${p.hoaDon.soHoaDon}, ${tien(p.soTienHoan)}, ${ngay(p.ngayKd)}` }))} />
              {x ? <Phieu key={x.id} x={x} role={role} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Thu ngân lập phiếu hoàn từ màn <Link to={screenPath("F1.5.5")}>Tra cứu hóa đơn</Link>.</div></div>}
            </div>
          );
        }}</Tai>
      )}
    </Trang>
  );
}

function Phieu({ x, role, lam, busy }) {
  const [hop, setHop] = useState(null);
  const duyet = x.trangThai === "Chờ duyệt" && (role === "chuquan" || (role === "quanly" && x.capDuyet === "Quản lý ca"));
  const choChi = x.trangThai === "Đã duyệt" && !x.daChi;
  const [ma, setMa] = useState(x.maGiaoDich || "");
  const lamGi = (viec, xong, than) => lam(() => http.post(`/hoan-tien/${x.id}/${viec}`, than), xong);
  return (
    <The tieuDe={x.soPhieu} phu={`Lập ${ngayGio(x.thoiDiemLap)} bởi ${x.nguoiDeNghi.hoTen}`} tag={choChi ? <Tag mau="s-warning">Đã duyệt, chờ chi</Tag> : <Tag>{x.trangThai}</Tag>}
      chan={duyet ? <><Nut loai="danger-o" disabled={busy} onClick={() => setHop("tu-choi")}>Từ chối</Nut><span className="grow" /><Nut loai="primary" icon="check" disabled={busy} onClick={() => setHop("duyet")}>Duyệt hoàn {tien(x.soTienHoan)}</Nut></> : x.trangThai === "Chờ duyệt" ? <span className="sm muted">Chờ {x.capDuyet.toLowerCase()} duyệt. Người lập không tự duyệt.</span>
        : choChi ? (role === "thungan" ? <><span className="grow" /><Nut loai="primary" icon="coins" disabled={busy} onClick={() => setHop("chi")}>Chi {tien(x.soTienHoan)} cho khách</Nut></> : <span className="sm muted">Chờ thu ngân chi tiền cho khách.</span>) : null}>
      <Kv ds={[["Hóa đơn gốc", <Link key="h" to={screenPath("F1.5.5") + "?id=" + x.hoaDon.id}>{x.hoaDon.soHoaDon}</Link>], ["Phương thức hoàn", x.phuongThuc], ["Cấp duyệt", x.capDuyet], ["Mã giao dịch hoàn", x.maGiaoDich], ["Lý do", x.lyDo], ["Lý do từ chối", x.lyDoTuChoi], ["Điểm khách bị trừ", x.diemTru ? so(x.diemTru) : "Không"], ["Đã chi tiền", x.thoiDiemChi && `${ngayGio(x.thoiDiemChi)}, ${x.nguoiChi.hoTen}`]]} />
      <div className="mt-4"><Bang khoa="dongHoaDonId" ds={x.dong} cot={[
        { t: "Món hoàn", b: 1, r: (d) => d.mon }, { t: "SL", num: 1, r: (d) => d.soLuong }, { t: "Đã phục vụ?", r: (d) => <Tag mau="s-neutral">{d.daPhucVu ? "Đã phục vụ" : "Chưa phục vụ"}</Tag> },
        { t: "Kho", r: (d) => (d.hoanNhapKho ? "Hoàn nhập theo định mức" : "Không hoàn nhập") }, { t: "Số tiền hoàn", num: 1, b: 1, r: (d) => tien(d.soTien) },
      ]} chan={<tr><td colSpan="4">Tổng hoàn</td><td className="num">{tien(x.soTienHoan)}</td></tr>} /></div>
      {hop === "duyet" && <Hop tieuDe={`Duyệt hoàn ${tien(x.soTienHoan)}`} nut="Duyệt" busy={busy} onDong={() => setHop(null)} onOk={() => lamGi("duyet", `Đã duyệt ${x.soPhieu}, chờ thu ngân chi`)}>
        <p className="sm">Duyệt xong, thu ngân mới chi cho khách bằng {x.phuongThuc.toLowerCase()}.</p>
      </Hop>}
      {hop === "chi" && <Hop tieuDe={`Chi ${tien(x.soTienHoan)} cho khách`} nut="Đã chi" busy={busy} khoa={x.canMaGiaoDich && !ma.trim()} onDong={() => setHop(null)} onOk={() => lamGi("chi", "Đã chi " + x.soPhieu, { maGiaoDich: ma.trim() || null })}>
        <p className="sm">Chi bằng {x.phuongThuc.toLowerCase()}, trừ vào số của ca bạn đang mở.</p>
        {x.canMaGiaoDich && <Truong nhan="Mã giao dịch hoàn" bb goi="Lấy từ lệnh chuyển hoặc phiếu POS, để đối chiếu sao kê"><Chu gt={ma} onDoi={setMa} /></Truong>}
      </Hop>}
      {hop === "tu-choi" && <XacNhan tieuDe={"Từ chối " + x.soPhieu} moTa="Phiếu trả về thu ngân, không hoàn tiền." lyDo nut="Từ chối" nguyHiem busy={busy} onDong={() => setHop(null)} onOk={(lyDo) => lamGi("tu-choi", "Đã từ chối " + x.soPhieu, { lyDo })} />}
    </The>
  );
}

function Lap({ id, lam, busy, onXong }) {
  const q = useApi(async () => { const [h, pt] = await Promise.all([http.get(`/hoa-don/${id}`), http.get("/phuong-thuc-tt")]); return { h, pt }; }, [id]);
  const [f, dat] = useForm({ pt: null, lyDo: "", ma: "" });
  const [dong, setDong] = useState({});
  const dt = (d, v) => setDong((s) => ({ ...s, [d.id]: { sl: 0, tien: null, pv: true, ...s[d.id], ...v } }));
  return (
    <Tai q={q}>{({ h, pt }) => {
      /* Tiền khách thực trả của một phần món: sau giảm giá và phụ thu đã chia về dòng, làm tròn như hóa đơn (QT-HD-04) */
      const dv = h.donViLamTron || 1;
      const thuc = (d, n) => { const t = ((d.thanhTien - d.giamGiaPhanBo + d.phuThuPhanBo) * n) / d.soLuong; return Math.floor((t + dv / 2) / dv) * dv || Math.floor(t); };
      const chon = h.dong.filter((d) => dong[d.id] && dong[d.id].sl > 0);
      /* Làm tròn lên ở nhiều dòng có thể quá tổng hóa đơn vài trăm đồng: dòng gợi ý cuối nhận phần còn lại */
      const goiY = {};
      chon.reduce((con, d) => { const t = dong[d.id].tien ?? Math.min(thuc(d, dong[d.id].sl), Math.max(con, 0)); goiY[d.id] = t; return con - t; }, h.tongCong);
      const soTien = (d) => goiY[d.id];
      const canMa = (pt.find((p) => p.id === f.pt) || {}).batBuocMaGd;
      const tong = chon.reduce((s, d) => s + soTien(d), 0);
      const gui = async () => {
        const r = await lam(() => http.post(`/hoa-don/${id}/hoan-tien`, { phuongThucTtId: f.pt, lyDo: f.lyDo.trim(), maGiaoDich: (canMa && f.ma.trim()) || null, dong: chon.map((d) => ({ dongHoaDonId: d.id, soLuong: dong[d.id].sl, soTien: soTien(d), daPhucVu: d.daPhucVu || dong[d.id].pv })) }), (x) => `Đã gửi ${x.soPhieu}, chờ ${x.capDuyet.toLowerCase()} duyệt`);
        if (r) onXong(r.id);
      };
      return (
        <div className="split-r">
          <The tieuDe={`Hoàn tiền cho ${h.soHoaDon}, ${h.ban}`} phu={`Thanh toán ${ngayGio(h.thoiDiemThanhToan)}, ${tien(h.tongPhaiTra)}`}
            chan={<><Link className="btn btn-text" to={screenPath("F1.5.5") + "?id=" + id}>Hủy</Link><span className="grow" /><Nut loai="primary" icon="send" disabled={busy || !chon.length || !f.pt || !f.lyDo.trim()} onClick={gui}>Gửi duyệt hoàn {tien(tong)}</Nut></>}>
            <Bang ds={h.dong} lop={(d) => (dong[d.id] && dong[d.id].sl > 0 ? "sel" : "")} cot={[
              { t: "Món trên hóa đơn gốc", b: 1, r: (d) => d.ten }, { t: "SL đã tính", num: 1, r: (d) => d.soLuong },
              { t: "SL hoàn", num: 1, r: (d) => { const n = (dong[d.id] || {}).sl || 0; return <span className="stepper sm"><button type="button" aria-label={"Bớt " + d.ten} onClick={() => dt(d, { sl: Math.max(0, n - 1), tien: null })}>−</button><b>{n}</b><button type="button" aria-label={"Thêm " + d.ten} onClick={() => dt(d, { sl: Math.min(d.soLuong, n + 1), tien: null })}>+</button></span>; } },
              { t: "Đã phục vụ?", r: (d) => dong[d.id] && dong[d.id].sl > 0 && <Tich gt={d.daPhucVu || dong[d.id].pv} disabled={d.daPhucVu} onDoi={(v) => dt(d, { pv: v })}>Đã phục vụ</Tich> },
              { t: "Số tiền hoàn", num: 1, r: (d) => (dong[d.id] && dong[d.id].sl > 0 ? <Tien nho rong={120} aria-label={"Tiền hoàn " + d.ten} gt={soTien(d)} onDoi={(v) => dt(d, { tien: v || 0 })} /> : "—") },
            ]} chan={<tr><td colSpan="4">Tổng hoàn</td><td className="num">{tien(tong)}</td></tr>} />
            <div className="form-grid mt-4">
              <Truong nhan="Lý do" bb c={8}><Dai gt={f.lyDo} onDoi={dat("lyDo")} /></Truong>
              <Truong nhan="Phương thức hoàn" bb c={4}><Chon gt={f.pt} onDoi={dat("pt")} ds={pt.map((p) => [p.id, p.ten])} /></Truong>
              {canMa && <Truong nhan="Mã giao dịch hoàn" c={12} goi="Có thể để trống, nhập khi chi tiền"><Chu gt={f.ma} onDoi={dat("ma")} /></Truong>}
            </div>
          </The>
          <div className="stack">
            <Nhac icon="package">Món đã phục vụ thì <b>không</b> hoàn nhập kho. Món chưa phục vụ hoàn nhập theo định mức khi duyệt.</Nhac>
            <Nhac icon="star">{h.khach ? `Hóa đơn gắn tài khoản ${h.khach.hoTen}: điểm đã cộng bị trừ theo tỷ lệ tiền hoàn.` : "Hóa đơn không gắn tài khoản khách nên không trừ điểm."}</Nhac>
            <Nhac icon="info">Phiếu được duyệt rồi thu ngân mới chi. Tiền trừ vào ca của người chi; ca đã chốt thì nhờ thu ngân ca đang mở.</Nhac>
          </div>
        </div>
      );
    }}</Tai>
  );
}
