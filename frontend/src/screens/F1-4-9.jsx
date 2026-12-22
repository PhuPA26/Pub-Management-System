import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chon, Chu, DanhSach, Nut, SoLuong, Tag, Tai, The, Trang, XacNhan, useLam } from "../shell";
import { ngayGio, sl, tien } from "../shell/tien";

export const meta = { screen: "F1.4.9", api: true };
const LOAI = "Xuất vật tư decor";

export default function ScreenF1_4_9() {
  const [chon, setChon] = useState(null);
  const q = useApi(async () => { const [p, nl] = await Promise.all([http.get("/kho/phieu-xuat", { loai: LOAI, soDong: 100 }), http.get("/kho/nguyen-lieu", { loai: "Vật tư", soDong: 200 })]); return { ds: p.duLieu, nl: nl.duLieu }; }, [], 30);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Phiếu xuất vật tư decor" tb={tb} ctx="Hệ thống lập sẵn khi phục vụ bấm bắt đầu việc decor; quản lý ca kiểm thực xuất rồi xác nhận">
      <Tai q={q}>{(d) => {
        const id = chon || (d.ds[0] && d.ds[0].id);
        return (
          <div className="split">
            <DanhSach chon={id} onChon={setChon} trong="Chưa có phiếu nào." ds={d.ds.map((p) => ({ k: p.id, t1: `${p.soPhieu}, ${p.viecDecor.phong}`, tag: <Tag>{p.trangThai}</Tag>, t2: `${p.viecDecor.goi}, khách đến ${ngayGio(p.viecDecor.gioHen)}` }))} />
            {id ? <Phieu key={id} id={id} d={d} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Chưa có việc decor nào bắt đầu.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Phieu({ id, d, lam, busy }) {
  const q = useApi(() => http.get(`/kho/phieu-xuat/${id}`), [id, d]);
  const [sua, setSua] = useState({});
  const [them, setThem] = useState([]);
  const [hop, setHop] = useState(false);
  return (
    <Tai q={q}>{(p) => {
      const mo = p.thaoTacDuocPhep.includes("suaThucXuat");
      const gt = (x) => ({ soLuong: x.soLuong, lyDoChenh: x.lyDoChenh || "", ...sua[x.id] });
      const dat = (x, v) => setSua({ ...sua, [x.id]: { ...gt(x), ...v } });
      const canLyDo = (x) => x.soLuongDeXuat == null || gt(x).soLuong > x.soLuongDeXuat;
      const thieu = p.dong.some((x) => !(gt(x).soLuong > 0 || (gt(x).soLuong === 0 && x.nguon)) || (canLyDo(x) && !gt(x).lyDoChenh.trim())) || them.some((x) => !x.nguyenLieuId || !(x.soLuong > 0) || !x.lyDoChenh.trim());
      const doi = Object.keys(sua).length > 0 || them.length > 0;
      const xacNhan = () => lam(async () => {
        if (doi) await http.patch(`/kho/phieu-xuat/${id}/dong`, { dong: [...p.dong.filter((x) => sua[x.id]).map((x) => ({ id: x.id, soLuong: gt(x).soLuong, lyDoChenh: gt(x).lyDoChenh.trim() || null })), ...them] });
        setSua({}); setThem([]);
        return http.post(`/kho/phieu-xuat/${id}/xac-nhan`);
      }, "Đã xuất vật tư " + p.soPhieu);
      return (
        <The tieuDe={`${p.soPhieu}, phòng ${p.viecDecor.phong}`} phu={`${p.lyDo || ""}, lập ${ngayGio(p.thoiDiemLap)}${p.nguoiXacNhan ? `, ${p.nguoiXacNhan.hoTen} xác nhận ${ngayGio(p.thoiDiemXacNhan)}` : ""}`} tag={<Tag>{p.trangThai}</Tag>}
          chan={<><Nut icon="printer" onClick={() => window.print()}>In phiếu</Nut><span className="grow" />{p.thaoTacDuocPhep.includes("xacNhan") && <Nut loai="primary" icon="check" disabled={busy || thieu} onClick={() => setHop(true)}>Xác nhận xuất vật tư</Nut>}</>}>
          <Bang ds={p.dong} cot={[
            { t: "Vật tư", b: 1, r: (x) => x.ten }, { t: "Nguồn", sm: 1, r: (x) => x.nguon || (x.soLuongDeXuat == null ? "Ngoài danh mục" : "Gói decor") }, { t: "Tồn", num: 1, r: (x) => sl(x.tonSoSach) }, { t: "Theo danh mục", num: 1, r: (x) => (x.soLuongDeXuat == null ? "—" : `${sl(x.soLuongDeXuat)} ${x.dvtKho}`) },
            { t: "Thực xuất", num: 1, r: (x) => (mo ? <SoLuong nho aria-label={"Thực xuất " + x.ten} gt={gt(x).soLuong} onDoi={(v) => dat(x, { soLuong: v })} /> : `${sl(x.soLuong)} ${x.dvtKho}`) },
            { t: "Lý do chênh", r: (x) => (mo && canLyDo(x) ? <Chu nho aria-label={"Lý do chênh " + x.ten} placeholder="Bắt buộc khi xuất vượt" gt={gt(x).lyDoChenh} onDoi={(v) => dat(x, { lyDoChenh: v })} /> : x.lyDoChenh || "") }, { t: "Giá trị", num: 1, r: (x) => tien(x.giaTri) },
          ]} />
          {mo && <div className="stack mt-3">
            {them.map((x, i) => { const s = (v) => setThem(them.map((y, j) => (j === i ? { ...y, ...v } : y))); return <div className="row wrap" key={i}><Chon nho aria-label="Vật tư xuất thêm" style={{ width: 240 }} gt={x.nguyenLieuId} onDoi={(v) => s({ nguyenLieuId: v })} ds={d.nl.map((n) => [n.id, `${n.ten} (${n.dvtKho})`])} /><SoLuong rong={70} aria-label="Số lượng xuất thêm" gt={x.soLuong} onDoi={(v) => s({ soLuong: v })} /><Chu nho placeholder="Lý do xuất thêm" style={{ width: 240 }} gt={x.lyDoChenh} onDoi={(v) => s({ lyDoChenh: v })} /><Nut nho loai="text" onClick={() => setThem(them.filter((_, j) => j !== i))}>Bỏ</Nut></div>; })}
            <div><Nut nho loai="text" icon="plus" onClick={() => setThem([...them, { nguyenLieuId: null, soLuong: 1, lyDoChenh: "" }])}>Xuất thêm ngoài danh mục</Nut></div>
          </div>}
          <p className="hint mt-2">Bộ chữ dán, cổng bóng khung và khăn trải bàn là đồ dùng lại, không xuất kho.</p>
          {hop && <XacNhan tieuDe={"Xác nhận " + p.soPhieu} moTa="Trừ kho theo số thực xuất. Xác nhận xong không sửa được." busy={busy} onDong={() => setHop(false)} onOk={xacNhan} />}
        </The>
      );
    }}</Tai>
  );
}
