import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, Chon, Chu, DanhSach, Hop, Nhac, Nut, SoLuong, Tag, Tai, The, Trang, Truong, XacNhan, useLam, useScreen } from "../shell";
import { ngay, ngayGio, sl, so } from "../shell/tien";

export const meta = { screen: "F1.4.10", api: true };
const dau = (n, f) => (n > 0 ? "+" : n < 0 ? "−" : "") + f(Math.abs(n));

export default function ScreenF1_4_10() {
  const { role } = useScreen();
  const [chon, setChon] = useState(null);
  const [lap, setLap] = useState(null);
  const q = useApi(() => http.get("/kho/kiem-ke"), [], 30);
  const { lam, busy, tb } = useLam(q.reload);
  const dem = role !== "chuquan";
  const raSoat = ["quanly", "chuquan", "kho"].includes(role); /* pha chế chỉ đếm; thủ kho, quản lý ca, chủ quán rà biên bản */
  return (
    <Trang tieuDe="Biên bản kiểm kê" tb={tb} ctx="Người đếm không thấy tồn sổ sách trước khi nhập số, để không bị dẫn số" acts={dem && <Nut loai="primary" icon="plus" onClick={() => setLap("Cuối ngày")}>Lập biên bản</Nut>}>
      <Tai q={q}>{(d) => {
        const id = chon || (d.duLieu[0] && d.duLieu[0].id);
        return (
          <div className="split">
            <DanhSach chon={id} onChon={setChon} trong="Chưa có biên bản nào." ds={d.duLieu.map((b) => ({ k: b.id, t1: b.soBienBan, tag: b.tomTat.choDuyet ? <Tag mau="s-warning">{b.tomTat.choDuyet} chờ duyệt</Tag> : b.nguoiRaSoat ? <Tag mau="s-success">Đã rà soát</Tag> : null, t2: `${b.loai}, ngày ${ngay(b.ngayKd)}, ${b.tomTat.tatCa} dòng, ${b.tomTat.coChenhLech} lệch` }))} />
            {id ? <BienBan key={id} id={id} d={d} dem={dem} raSoat={raSoat} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Chưa có biên bản nào.</div></div>}
          </div>
        );
      }}</Tai>
      {lap && <Hop tieuDe="Lập biên bản kiểm kê" nut="Bắt đầu đếm" busy={busy} onDong={() => setLap(null)} onOk={async () => { const r = await lam(() => http.post("/kho/kiem-ke", { loai: lap }), (x) => "Đã lập " + x.soBienBan); if (r) setChon(r.id); return r; }}>
        <Truong nhan="Loại kiểm kê" goi="Cuối ngày: các mặt hàng kiểm hằng ngày. Toàn bộ: mọi mặt hàng. Giữa ca: tự chọn mặt hàng."><Chon gt={lap} onDoi={setLap} ds={["Cuối ngày", "Toàn bộ", "Giữa ca"].map((x) => [x, x])} /></Truong>
      </Hop>}
    </Trang>
  );
}

function BienBan({ id, d, dem, raSoat, lam, busy }) {
  const [loc, setLoc] = useState("tat-ca");
  const [tuChoi, setTuChoi] = useState(null);
  const [nhap, setNhap] = useState(false);
  const q = useApi(() => http.get(`/kho/kiem-ke/${id}`), [id, d]);
  return (
    <Tai q={q}>{(b) => {
      const t = b.tomTat;
      if (nhap) return <NhapDem b={b} lam={lam} busy={busy} onXong={() => setNhap(false)} />;
      const ds = b.dong.filter((x) => ({ "tat-ca": true, lech: x.chenhLech !== 0, toi: x.duocDuyetBoiToi, cq: x.trangThai === "Chờ duyệt" && x.canChuQuanDuyet })[loc]);
      const conCho = t.choDuyet + t.demLai;
      return (
        <The tieuDe={`${b.soBienBan}, ${b.loai.toLowerCase()} ${ngay(b.ngayKd)}`} phu={`${b.nguoiLap.hoTen} bắt đầu ${ngayGio(b.thoiDiemBatDau)}, ngưỡng ${sl(b.nguong.tyLe)}% hoặc ${so(b.nguong.giaTri)} đ${b.nguoiRaSoat ? `, ${b.nguoiRaSoat.hoTen} rà soát` : ""}`}
          chan={<><Nut icon="printer" onClick={() => window.print()}>In biên bản</Nut><span className="grow" />
            {raSoat && b.dong.length > 0 && !conCho && !b.nguoiRaSoat && <Nut disabled={busy} onClick={() => lam(() => http.post(`/kho/kiem-ke/${id}/ra-soat`), "Đã ghi người rà soát")}>Rà soát xong</Nut>}
            {dem && (!b.nguoiRaSoat || t.demLai > 0) && <Nut loai="primary" icon="clipboard-list" onClick={() => setNhap(true)}>{b.dong.length ? "Đếm tiếp, đếm lại" : "Nhập số đếm"}</Nut>}</>}>
          <Chips gt={loc} onDoi={setLoc} ds={[["tat-ca", "Tất cả", t.tatCa], ["lech", "Có chênh lệch", t.coChenhLech], ["toi", "Chờ tôi duyệt", t.choToiDuyet], ["cq", "Chờ chủ quán", t.choChuQuan]]} />
          <div className="mt-4"><Bang ds={ds} trong={b.dong.length ? "Không có dòng nào." : "Chưa nhập số đếm."} lop={(x) => (x.trangThai === "Chờ duyệt" || x.trangThai === "Đếm lại" ? "warn" : "")} cot={[
            { t: "Nguyên liệu, lô", b: 1, r: (x) => <>{x.ten}{x.maLo && <span className="sub">{x.maLo}</span>}</> }, { t: "Tồn sổ sách", num: 1, r: (x) => `${sl(x.tonSoSach)} ${x.dvtKho}` }, { t: "Đang giữ đã ra món", num: 1, r: (x) => sl(x.luongDaRaMon) }, { t: "Thực tế", num: 1, r: (x) => sl(x.soThucTe) },
            { t: "Chênh lệch", num: 1, r: (x) => <span className={x.chenhLech ? "danger-t b" : undefined}>{dau(x.chenhLech, sl)}</span> }, { t: "Giá trị lệch", num: 1, r: (x) => dau(x.giaTriChenhLech, so) }, { t: "Lý do", sm: 1, r: (x) => <>{x.lyDo}<span className="sub">{x.nguoiDem.hoTen} đếm</span></> },
            { t: "Duyệt", r: (x) => !x.trangThai ? <span className="sm muted">Không lệch</span> : <><Tag>{x.trangThai}</Tag>{x.nguoiDuyet && <span className="sub">{x.nguoiDuyet.hoTen}{x.phieuDieuChinh ? ", " + x.phieuDieuChinh.soPhieu : ""}{x.lyDoTuChoi ? ", " + x.lyDoTuChoi : ""}</span>}{x.trangThai === "Chờ duyệt" && x.canChuQuanDuyet && !x.duocDuyetBoiToi && <span className="sub">Chủ quán duyệt</span>}
              {x.duocDuyetBoiToi && <span className="row mt-2"><Nut nho loai="primary" disabled={busy} onClick={() => lam(() => http.post(`/kho/kiem-ke/dong/${x.id}/duyet`), (r) => (r.phieuDieuChinh ? `Đã duyệt, lập ${r.phieuDieuChinh.soPhieu}` : "Đã duyệt, đếm lại không lệch nên không điều chỉnh tồn"))}>Duyệt</Nut><Nut nho loai="text" onClick={() => setTuChoi(x)}>Đếm lại</Nut></span>}</> },
          ]} /></div>
          <p className="hint mt-3">Duyệt một dòng thì hệ thống lập phiếu điều chỉnh tồn; tồn sổ sách không bị sửa đè. Người đếm không tự duyệt dòng của mình.</p>
          {tuChoi && <XacNhan tieuDe={"Từ chối, đếm lại " + tuChoi.ten} lyDo nut="Trả về đếm lại" busy={busy} onDong={() => setTuChoi(null)} onOk={(lyDo) => lam(() => http.post(`/kho/kiem-ke/dong/${tuChoi.id}/tu-choi`, { lyDo }), "Đã trả về để đếm lại")} />}
        </The>
      );
    }}</Tai>
  );
}

/* Nhập số đếm: chỉ báo lệch sau khi đã nhập, rồi mới bắt ghi lý do. Lệch tính như máy chủ (QT-KH-04): so với tồn sổ trừ
   hàng đã ra bàn chưa thanh toán. Số này đổi khi bếp, bar ra món nên tự lấy lại, và lấy lại ngay khi máy chủ từ chối lưu. */
function NhapDem({ b, lam, busy, onXong }) {
  const q = useApi(() => http.get(`/kho/kiem-ke/${b.id}/can-dem`), [b.id], 20);
  const [gt, setGt] = useState({});
  const [theoLo, setTheoLo] = useState({});
  const [them, setThem] = useState([]);
  const khoa = (nl, lo) => nl + "|" + (lo || "");
  return (
    <Tai q={q}>{(can) => {
      const daDuyet = b.dong.filter((x) => x.trangThai === "Đã duyệt").map((x) => khoa(x.nguyenLieuId, x.maLo));
      const nlHien = b.loai === "Giữa ca" ? can.filter((n) => them.includes(n.nguyenLieuId) || b.dong.some((x) => x.nguyenLieuId === n.nguyenLieuId)) : can;
      const dong = nlHien.flatMap((n) => (theoLo[n.nguyenLieuId] ? n.lo.map((l) => ({ ...n, maLo: l.maLo, hanSuDung: l.hanSuDung, so: l.tonLo })) : [{ ...n, maLo: null, so: n.tonSoSach - n.luongDaRaMon }])).map((x) => ({ ...x, k: khoa(x.nguyenLieuId, x.maLo), cu: b.dong.find((y) => y.nguyenLieuId === x.nguyenLieuId && (y.maLo || null) === x.maLo) }));
      const dat = (k, v) => setGt((s) => ({ ...s, [k]: { sl: null, lyDo: "", ...s[k], ...v } }));
      const gui = dong.filter((x) => gt[x.k] && gt[x.k].sl != null);
      const lech = (x) => gt[x.k] && gt[x.k].sl != null && Math.abs(gt[x.k].sl - x.so) > 0.0005;
      return (
        <The tieuDe={"Nhập số đếm, " + b.soBienBan} chan={<><Nut loai="text" onClick={onXong}>Quay lại</Nut><span className="grow" /><Nut loai="primary" icon="save" disabled={busy || !gui.length || gui.some((x) => lech(x) && !gt[x.k].lyDo.trim())} onClick={async () => { if (await lam(() => http.put(`/kho/kiem-ke/${b.id}/dong`, { dong: gui.map((x) => ({ nguyenLieuId: x.nguyenLieuId, maLo: x.maLo, soThucTe: gt[x.k].sl, lyDo: gt[x.k].lyDo.trim() || null })) }), `Đã lưu ${gui.length} dòng`)) onXong(); else q.reload(); }}>Lưu biên bản</Nut></>}>
          <Bang khoa="k" ds={dong} trong="Chọn mặt hàng cần đếm ở dưới." cot={[
            { t: "Nguyên liệu", b: 1, r: (x) => <>{x.ten}{x.maLo && <span className="sub">Lô {x.maLo}, {ngay(x.hanSuDung)}</span>}{!x.maLo && x.lo.length > 1 && <button type="button" className="btn btn-text btn-sm" onClick={() => setTheoLo({ ...theoLo, [x.nguyenLieuId]: true })}>Đếm theo từng lô</button>}</> },
            { t: "Lần đếm trước", num: 1, r: (x) => (x.cu ? `${sl(x.cu.soThucTe)} ${x.dvtKho}` : "") },
            { t: "Số đếm được", num: 1, r: (x) => (daDuyet.includes(x.k) ? <span className="sm muted">Đã duyệt</span> : <span className="row" style={{ justifyContent: "flex-end" }}><SoLuong nho aria-label={"Số đếm " + x.ten} gt={gt[x.k] ? gt[x.k].sl : null} onDoi={(v) => dat(x.k, { sl: v })} />{x.dvtKho}</span>) },
            { t: "Lý do nếu lệch", r: (x) => lech(x) && <Chu nho aria-label={"Lý do lệch " + x.ten} placeholder="Khác sổ sách, ghi lý do" gt={gt[x.k].lyDo} onDoi={(v) => dat(x.k, { lyDo: v })} /> },
          ]} />
          {b.loai === "Giữa ca" && <div className="mt-3"><Chon aria-label="Thêm mặt hàng" style={{ maxWidth: 320 }} gt={null} trong="+ Thêm mặt hàng…" onDoi={(v) => v && setThem([...them, v])} ds={can.filter((n) => !nlHien.includes(n)).map((n) => [n.nguyenLieuId, n.ten])} /></div>}
          <div className="mt-4"><Nhac icon="info">Bỏ trống mặt hàng chưa đếm. Hàng đã ra bàn mà chưa thanh toán được tự trừ trước khi tính lệch, chỉ cần đếm số còn trong kho.</Nhac></div>
        </The>
      );
    }}</Tai>
  );
}
