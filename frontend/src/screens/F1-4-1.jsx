import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, Chon, Chu, Cong, Nut, SoLuong, Tag, Tai, The, Tim, Trang, Truong, useCham, useForm, useLam } from "../shell";
import { sl } from "../shell/tien";

export const meta = { screen: "F1.4.1", api: true };
const LOAI = ["Tươi trong ngày", "Có hạn sử dụng", "Vật tư"];
const GIAI = { "Tươi trong ngày": "Không theo dõi hạn dùng; còn thừa thì hủy cuối ngày.", "Có hạn sử dụng": "Nhập theo lô, bắt buộc hạn dùng, xuất lô hết hạn trước.", "Vật tư": "Không theo lô; dùng cho decor và đồ tiêu hao." };
const MOI = { id: "moi", ma: "", ten: "", loai: "Tươi trong ngày", dvtKho: "kg", quyDoi: [], tonToiThieu: null, nguongCanHanNgay: null, kiemKeHangNgay: false, dangDung: true };

export default function ScreenF1_4_1() {
  const [loc, setLoc] = useState("");
  const [tim, setTim] = useState("");
  const [chon, setChon] = useState(null);
  const tk = useCham(tim);
  const q = useApi(() => http.get("/kho/nguyen-lieu", { ...(loc === "ngung" ? { dangDung: false } : { loai: loc }), tuKhoa: tk.trim(), soDong: 200 }), [loc, tk]);
  const { lam, busy, tb } = useLam(q.reload);
  const dem = (q.data && q.data.demTheo) || {};
  return (
    <Trang tieuDe="Nguyên liệu và vật tư" tb={tb} ctx="Loại hàng quyết định cách theo dõi: hàng tươi về 0 cuối ngày, hàng có hạn sử dụng theo lô" acts={<Nut icon="plus" onClick={() => setChon("moi")}>Thêm nguyên liệu</Nut>}
      toolbar={<><Tim gt={tim} onDoi={setTim} goiY="Tìm nguyên liệu" /><Chips gt={loc} onDoi={setLoc} ds={[["", "Tất cả"], ...LOAI.map((l) => [l, l, dem[l]]), ["ngung", "Ngừng dùng"]]} /></>}>
      <Tai q={q}>{(d) => {
        const n = chon === "moi" ? MOI : d.duLieu.find((x) => x.id === chon) || d.duLieu[0];
        return (
          <div className="split-r">
            <Bang ds={d.duLieu} chon={n && n.id} onChon={(x) => setChon(x.id)} trong="Không có nguyên liệu nào." cot={[
              { t: "Nguyên liệu", b: 1, r: (x) => x.ten }, { t: "Loại", r: (x) => <Tag mau={x.loai === "Có hạn sử dụng" ? "s-info" : x.loai === "Vật tư" ? "s-neutral" : "s-warning"}>{x.loai}</Tag> }, { t: "ĐVT kho", r: (x) => x.dvtKho },
              { t: "Quy đổi", sm: 1, r: (x) => x.quyDoi.map((y) => `1 ${y.dvtNhap} = ${sl(y.heSo)} ${x.dvtKho}`).join("; ") || "—" }, { t: "Tồn tối thiểu", num: 1, r: (x) => (x.loai === "Tươi trong ngày" || x.tonToiThieu == null ? "—" : `${sl(x.tonToiThieu)} ${x.dvtKho}`) },
              { t: "Cảnh báo cận hạn", num: 1, r: (x) => (x.nguongCanHanNgay ? x.nguongCanHanNgay + " ngày" : "—") },
            ]} />
            {n && <Sua key={n.id + String(n.dangDung)} n={n} lam={lam} busy={busy} onXong={setChon} />}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Sua({ n, lam, busy, onXong }) {
  const moi = n.id === "moi";
  const [f, dat] = useForm({ ma: n.ma, ten: n.ten, loai: n.loai, dvtKho: n.dvtKho, quyDoi: n.quyDoi.map((x) => ({ ...x })), tonToiThieu: n.tonToiThieu, nguongCanHanNgay: n.nguongCanHanNgay, kiemKeHangNgay: n.kiemKeHangNgay });
  const qd = (i, v) => dat("quyDoi")(f.quyDoi.map((x, j) => (j === i ? { ...x, ...v } : x)));
  const tuoi = f.loai === "Tươi trong ngày";
  const luu = async () => {
    const b = { ten: f.ten.trim(), loai: f.loai, dvtKho: f.dvtKho.trim(), tonToiThieu: tuoi ? null : f.tonToiThieu, nguongCanHanNgay: f.loai === "Có hạn sử dụng" ? f.nguongCanHanNgay : null, kiemKeHangNgay: f.kiemKeHangNgay, quyDoi: f.quyDoi.filter((x) => x.dvtNhap.trim() && x.heSo > 0) };
    const r = await lam(() => (moi ? http.post("/kho/nguyen-lieu", { ...b, ma: f.ma.trim() }) : http.patch(`/kho/nguyen-lieu/${n.id}`, b)), "Đã lưu " + b.ten);
    if (r && moi) onXong(r.id);
  };
  return (
    <The tieuDe={moi ? "Nguyên liệu mới" : n.ten} phu={!moi && `${n.ma} · tồn sổ sách ${sl(n.tonSoSach)} ${n.dvtKho}`} tag={!moi && <Tag>{n.dangDung ? "Đang dùng" : "Ngừng dùng"}</Tag>}
      chan={<>{!moi && <Nut loai="text" disabled={busy} onClick={() => lam(() => http.patch(`/kho/nguyen-lieu/${n.id}`, { dangDung: !n.dangDung }), n.dangDung ? "Đã ngừng dùng " + n.ten : "Đã dùng lại " + n.ten)}>{n.dangDung ? "Ngừng dùng" : "Dùng lại"}</Nut>}<span className="grow" /><Nut loai="primary" disabled={busy || !f.ten.trim() || !f.dvtKho.trim() || (moi && !f.ma.trim())} onClick={luu}>Lưu nguyên liệu</Nut></>}>
      <div className="stack">
        {moi && <Truong nhan="Mã" bb><Chu gt={f.ma} onDoi={(v) => dat("ma")(v.toUpperCase())} placeholder="NL014" /></Truong>}
        <Truong nhan="Tên" bb><Chu gt={f.ten} onDoi={dat("ten")} /></Truong>
        <Truong nhan="Loại" bb goi={GIAI[f.loai]}><Chon gt={f.loai} onDoi={dat("loai")} ds={LOAI.map((x) => [x, x])} /></Truong>
        <Truong nhan="ĐVT kho" bb><Chu gt={f.dvtKho} onDoi={dat("dvtKho")} /></Truong>
        <Truong nhan="Quy đổi từ ĐVT nhập">
          {f.quyDoi.map((x, i) => <span className="row" key={i}><span className="sm">1</span><Chu nho aria-label="ĐVT nhập" gt={x.dvtNhap} onDoi={(v) => qd(i, { dvtNhap: v })} style={{ width: 90 }} /><span className="sm">=</span><SoLuong nho rong={70} aria-label="Hệ số quy đổi" gt={x.heSo} onDoi={(v) => qd(i, { heSo: v })} /><span className="sm">{f.dvtKho}</span><Nut nho loai="text" onClick={() => dat("quyDoi")(f.quyDoi.filter((_, j) => j !== i))}>Bỏ</Nut></span>)}
          <Nut nho loai="text" icon="plus" onClick={() => dat("quyDoi")([...f.quyDoi, { dvtNhap: "", heSo: null }])}>Thêm quy đổi</Nut>
        </Truong>
        {!tuoi && <Truong nhan="Tồn tối thiểu"><span className="row"><SoLuong gt={f.tonToiThieu} onDoi={dat("tonToiThieu")} /><span className="sm muted">{f.dvtKho}</span></span></Truong>}
        {f.loai === "Có hạn sử dụng" && <Truong nhan="Ngưỡng cận hạn"><span className="row"><SoLuong gt={f.nguongCanHanNgay} onDoi={dat("nguongCanHanNgay")} /><span className="sm muted">ngày</span></span></Truong>}
        <Truong nhan="Kiểm kê hằng ngày"><Cong nhan="Kiểm kê hằng ngày" gt={f.kiemKeHangNgay} onDoi={dat("kiemKeHangNgay")} /></Truong>
        {moi && <p className="hint">Tồn ban đầu bằng 0. Lập phiếu nhập để có tồn.</p>}
      </div>
    </The>
  );
}
