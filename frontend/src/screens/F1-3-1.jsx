import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chon, Chu, Cong, Hop, Nut, Tag, Tai, Trang, Truong, useForm, useLam } from "../shell";

export const meta = { screen: "F1.3.1", api: true };
const LOAI = ["Món ăn", "Đồ uống", "Khác"].map((x) => [x, x]);

export default function ScreenF1_3_1() {
  const [sua, setSua] = useState(null);
  const q = useApi(() => http.get("/thuc-don/nhom-mon"), []);
  const { lam, busy, tb } = useLam(q.reload);
  const doi = (ds, i, b) => { const x = ds.map((n) => n.id); [x[i], x[i + b]] = [x[i + b], x[i]]; return lam(() => http.put("/thuc-don/nhom-mon/thu-tu", { thuTu: x.map((id, j) => ({ id, thuTu: j + 1 })) })); };
  return (
    <Trang tieuDe="Nhóm món" tb={tb} ctx="Thứ tự nhóm là thứ tự nút lọc trên app gọi món của phục vụ và thực đơn của khách" acts={<Nut loai="primary" icon="plus" onClick={() => setSua({})}>Thêm nhóm món</Nut>}>
      <Tai q={q}>{(d) => {
        const dung = d.duLieu.filter((n) => n.dangDung), ds = [...dung, ...d.duLieu.filter((n) => !n.dangDung)];
        return (
          <>
            <Bang ds={ds} lop={(n) => (n.dangDung ? "" : "off")} cot={[
              { t: "Thứ tự", w: 130, r: (n, i) => n.dangDung && <span className="row">{i + 1}<Nut nho loai="text" aria-label={"Đưa " + n.ten + " lên"} disabled={busy || i === 0} onClick={() => doi(dung, i, -1)}>↑</Nut><Nut nho loai="text" aria-label={"Đưa " + n.ten + " xuống"} disabled={busy || i === dung.length - 1} onClick={() => doi(dung, i, 1)}>↓</Nut></span> },
              { t: "Nhóm món", b: 1, r: (n) => n.ten }, { t: "Loại", r: (n) => n.loai }, { t: "Số món đang bán", num: 1, r: (n) => n.soMonDangBan },
              { t: "Hiện trên app", r: (n) => <Cong nhan={"Hiện " + n.ten + " trên app"} disabled={busy} gt={n.hienTrenApp} onDoi={(v) => lam(() => http.patch(`/thuc-don/nhom-mon/${n.id}`, { hienTrenApp: v }), v ? "Đã hiện " + n.ten : "Đã ẩn " + n.ten)} /> },
              { t: "Trạng thái", r: (n) => <Tag>{n.dangDung ? "Đang dùng" : "Ngừng dùng"}</Tag> },
              { t: "", r: (n) => <><Nut nho loai="text" onClick={() => setSua(n)}>Sửa</Nut><Nut nho loai="text" disabled={busy} onClick={() => lam(() => http.patch(`/thuc-don/nhom-mon/${n.id}`, { dangDung: !n.dangDung }), (n.dangDung ? "Đã ngừng dùng " : "Đã dùng lại ") + n.ten)}>{n.dangDung ? "Ngừng dùng" : "Dùng lại"}</Nut></> },
            ]} />
            {d.nhomHeThong.map((n) => <p className="hint" key={n.ten}>Nhóm <b>{n.ten}</b> do hệ thống tự lập ({n.moTa.toLowerCase()}), đang có {n.soMon} món.</p>)}
          </>
        );
      }}</Tai>
      {sua && <Sua n={sua} lam={lam} busy={busy} onDong={() => setSua(null)} />}
    </Trang>
  );
}

function Sua({ n, lam, busy, onDong }) {
  const moi = !n.id;
  const [f, dat] = useForm({ ma: "", ten: n.ten || "", loai: n.loai || "Món ăn" });
  return (
    <Hop tieuDe={moi ? "Thêm nhóm món" : "Sửa nhóm " + n.ten} busy={busy} khoa={!f.ten.trim() || (moi && !f.ma.trim())} onDong={onDong}
      onOk={() => lam(() => (moi ? http.post("/thuc-don/nhom-mon", { ma: f.ma.trim(), ten: f.ten.trim(), loai: f.loai }) : http.patch(`/thuc-don/nhom-mon/${n.id}`, { ten: f.ten.trim(), loai: f.loai })), "Đã lưu nhóm " + f.ten)}>
      {moi && <Truong nhan="Mã nhóm" bb><Chu gt={f.ma} onDoi={(v) => dat("ma")(v.toUpperCase())} placeholder="HAISAN" autoFocus /></Truong>}
      <Truong nhan="Tên nhóm" bb><Chu gt={f.ten} onDoi={dat("ten")} /></Truong>
      <Truong nhan="Loại"><Chon gt={f.loai} onDoi={dat("loai")} ds={LOAI} /></Truong>
    </Hop>
  );
}
