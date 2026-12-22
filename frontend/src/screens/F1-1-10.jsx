import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, Chon, Chu, Hop, Nut, SoLuong, Tag, Tai, Tien, Tim, Trang, Truong, useForm, useLam } from "../shell";
import { sl, tien } from "../shell/tien";

export const meta = { screen: "F1.1.10", api: true };

export default function ScreenF1_1_10() {
  const [loc, setLoc] = useState("dung");
  const [tim, setTim] = useState("");
  const [sua, setSua] = useState(null);
  const q = useApi(async () => { const [pk, nl] = await Promise.all([http.get("/decor/phu-kien"), http.get("/kho/nguyen-lieu", { soDong: 200 })]); return { pk, vatTu: nl.duLieu.filter((x) => x.loai === "Vật tư") }; }, []);
  const { lam, busy, tb } = useLam(q.reload);
  const pk = q.data ? q.data.pk : [];
  const dung = pk.filter((p) => p.dangDung).length;
  return (
    <Trang tieuDe="Bảng giá phụ kiện decor" tb={tb} ctx="Phụ kiện có trong bảng giá được thêm thẳng vào yêu cầu decor, không cần duyệt" acts={<Nut loai="primary" icon="plus" onClick={() => setSua({})}>Thêm phụ kiện</Nut>}
      toolbar={<><Tim gt={tim} onDoi={setTim} goiY="Tìm phụ kiện" /><Chips gt={loc} onDoi={setLoc} ds={[["tat", "Tất cả", pk.length], ["dung", "Đang dùng", dung], ["ngung", "Ngừng dùng", pk.length - dung]]} /></>}>
      <Tai q={q}>{(d) => <Bang lop={(p) => (p.dangDung ? "" : "off")} ds={d.pk.filter((p) => (loc === "tat" || p.dangDung === (loc === "dung")) && p.ten.toLowerCase().includes(tim.trim().toLowerCase()))} cot={[
        { t: "Phụ kiện", b: 1, r: (p) => p.ten }, { t: "Đơn vị", r: (p) => p.donVi }, { t: "Đơn giá", num: 1, r: (p) => tien(p.gia) },
        { t: "Vật tư kho tương ứng", r: (p) => (p.vatTu ? p.vatTu.ten : <span className="muted">Không xuất kho</span>) }, { t: "Lượng xuất / đơn vị", num: 1, r: (p) => (p.vatTu ? sl(p.vatTu.soLuong) : "—") },
        { t: "Trạng thái", r: (p) => <Tag>{p.dangDung ? "Đang dùng" : "Ngừng dùng"}</Tag> },
        { t: "", r: (p) => <><Nut nho loai="text" onClick={() => setSua(p)}>Sửa</Nut><Nut nho loai="text" disabled={busy} onClick={() => lam(() => http.patch(`/decor/phu-kien/${p.id}`, { dangDung: !p.dangDung }), p.dangDung ? "Đã ngừng dùng " + p.ten : "Đã dùng lại " + p.ten)}>{p.dangDung ? "Ngừng dùng" : "Dùng lại"}</Nut></> },
      ]} />}</Tai>
      <p className="hint">Sửa giá chỉ áp dụng cho yêu cầu decor lập sau thời điểm lưu; yêu cầu đã báo giá giữ nguyên.</p>
      {sua && q.data && <Sua p={sua} vatTu={q.data.vatTu} lam={lam} busy={busy} onDong={() => setSua(null)} />}
    </Trang>
  );
}

function Sua({ p, vatTu, lam, busy, onDong }) {
  const moi = !p.id;
  const [f, dat] = useForm({ ma: "", ten: p.ten || "", donVi: p.donVi || "cái", gia: p.gia ?? null, nguyenLieuId: p.vatTu ? p.vatTu.nguyenLieuId : null, soLuongVatTu: p.vatTu ? p.vatTu.soLuong : 1 });
  const luu = () => {
    const d = { ten: f.ten.trim(), donVi: f.donVi.trim(), gia: f.gia, nguyenLieuId: f.nguyenLieuId, soLuongVatTu: f.nguyenLieuId ? f.soLuongVatTu : null };
    return lam(() => (moi ? http.post("/decor/phu-kien", { ...d, ma: f.ma.trim() }) : http.patch(`/decor/phu-kien/${p.id}`, d)), "Đã lưu " + d.ten);
  };
  return (
    <Hop tieuDe={moi ? "Thêm phụ kiện" : "Sửa " + p.ten} busy={busy} onDong={onDong} onOk={luu} khoa={!f.ten.trim() || f.gia == null || (moi && !f.ma.trim())}>
      <div className="form-grid">
        {moi && <Truong nhan="Mã" bb c={4}><Chu gt={f.ma} onDoi={(v) => dat("ma")(v.toUpperCase())} placeholder="PK08" /></Truong>}
        <Truong nhan="Tên phụ kiện" bb c={moi ? 8 : 12}><Chu gt={f.ten} onDoi={dat("ten")} /></Truong>
        <Truong nhan="Đơn vị" c={6}><Chu gt={f.donVi} onDoi={dat("donVi")} /></Truong><Truong nhan="Đơn giá (đ)" bb c={6}><Tien gt={f.gia} onDoi={dat("gia")} /></Truong>
        <Truong nhan="Vật tư kho tương ứng" c={8}><Chon gt={f.nguyenLieuId} onDoi={dat("nguyenLieuId")} trong="Không xuất kho" ds={vatTu.map((n) => [n.id, `${n.ten} (${n.dvtKho})`])} /></Truong>
        {f.nguyenLieuId && <Truong nhan="Lượng / đơn vị" c={4}><SoLuong gt={f.soLuongVatTu} onDoi={dat("soLuongVatTu")} /></Truong>}
      </div>
    </Hop>
  );
}
