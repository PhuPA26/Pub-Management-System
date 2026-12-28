import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chon, Chu, Nhac, Nut, Tag, Tai, Trang, useLam, useNgayKd } from "../shell";
import { gio, ngay, ngayGio, thuHai } from "../shell/tien";

export const meta = { screen: "F1.6.4", api: true };
/* Việc được giao theo vị trí (QT-NV-04) */
const VIEC = { THU_NGAN: ["Thanh toán bàn cuối", "Chốt ca"], PHUC_VU: ["Phục vụ bàn cuối"], PHU_BEP: ["Phục vụ bàn cuối"], PHA_CHE: ["Phục vụ bàn cuối", "Kiểm kê"], THU_KHO: ["Kiểm kê"], BEP_TRUONG: ["Hủy hàng tươi cuối ngày", "Phục vụ bàn cuối"], QUAN_LY_CA: ["Duyệt và chốt báo cáo", "Kiểm kê"] };

export default function ScreenF1_6_4() {
  const homNay = useNgayKd();
  const [chonNgay, setNgay] = useState("");
  const kd = chonNgay || homNay;
  const q = useApi(async () => {
    if (!kd) return null;
    const [ds, lich] = await Promise.all([http.get("/nhan-vien/dong-quan", { ngayKd: kd }), http.get("/nhan-vien/lich-ca", { tuan: thuHai(kd) }).catch(() => null)]);
    return { ds, nv: lich ? lich.nhanVien.filter((n) => VIEC[n.viTri] && n.o.some((o) => o.ngay === kd)) : [] };
  }, [kd]);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Danh sách đóng quán" tb={tb} ctx={q.data && q.data.ds.nguoiLap ? `Ngày kinh doanh ${ngay(kd)}, ${q.data.ds.nguoiLap.hoTen} lập` : "Người có tên được làm đúng việc được giao sau giờ kết thúc ca"}
      acts={q.data && <Tag>{q.data.ds.trangThai}</Tag>} toolbar={<Chu type="date" aria-label="Ngày kinh doanh" style={{ width: 170 }} gt={kd} onDoi={setNgay} />}>
      <Tai q={q}>{(d) => <Bang1 key={kd + JSON.stringify(d.ds.dong)} d={d} kd={kd} lam={lam} busy={busy} />}</Tai>
    </Trang>
  );
}

function Bang1({ d, kd, lam, busy }) {
  const goc = Object.fromEntries(d.ds.dong.map((x) => [x.nhanVien.id, x.viec.map((v) => v.ten)]));
  const [f, setF] = useState(goc);
  const khoa = d.ds.trangThai === "Đã khóa";
  const doi = JSON.stringify(f) !== JSON.stringify(goc);
  const dong = Object.keys(f).map((id) => {
    const co = d.ds.dong.find((x) => String(x.nhanVien.id) === id), n = d.nv.find((x) => String(x.id) === id);
    return { id: Number(id), ten: co ? co.nhanVien.hoTen : n.hoTen, viTri: co ? co.viTri : n.viTri, viec: co ? co.viec : [], duoc: n ? VIEC[n.viTri] : f[id], trangThai: co && co.trangThai };
  });
  const bat = (id, v) => setF({ ...f, [id]: f[id].includes(v) ? f[id].filter((x) => x !== v) : [...f[id], v] });
  const luu = () => lam(() => http.put("/nhan-vien/dong-quan", { ngayKd: kd, dong: Object.entries(f).filter(([, v]) => v.length).map(([id, viec]) => ({ nhanVienId: Number(id), viec })) }), (r) => ["Đã lưu danh sách đóng quán", ...r.canhBao].join(". "));
  return (
    <>
      <Nhac icon="lock-keyhole">{khoa ? <>Danh sách đã khóa lúc {ngayGio(d.ds.thoiDiemKhoa)}.</> : <>Quyền tạm tự khóa khi chốt báo cáo ngày hoặc lúc <b>{d.ds.gioKhoaDuKien}</b>, mốc nào đến trước. Còn bàn có khách thì giao <b>Phục vụ bàn cuối</b> cho phục vụ, bếp và bar ở lại; quản lý ca B giữ quyền duyệt đến lúc khóa.</>}</Nhac>
      <Bang ds={dong} trong="Chưa có ai trong danh sách. Thêm nhân viên ở lại bên dưới." cot={[
        { t: "Nhân viên", b: 1, r: (x) => <>{x.ten}<span className="sub">{x.viTri}</span></> },
        { t: "Việc được giao", r: (x) => <div className="chips">{(khoa ? x.viec.map((v) => v.ten) : x.duoc).map((v) => { const xong = x.viec.find((y) => y.ten === v && y.gioXong); return <button type="button" key={v} disabled={khoa || !!xong} className={"chip" + (f[x.id].includes(v) ? " on" : "")} onClick={() => bat(x.id, v)}>{v}</button>; })}</div> },
        { t: "Xong việc", r: (x) => x.viec.map((v) => <div key={v.ten} className="sm">{v.ten}: {v.gioXong ? gio(v.gioXong) : !khoa ? <Nut nho loai="text" disabled={busy || doi} onClick={() => lam(() => http.post(`/nhan-vien/dong-quan/${d.ds.id}/xong-viec`, { nhanVienId: x.id, viec: v.ten }), "Đã ghi xong việc")}>Đánh dấu xong</Nut> : "—"}</div>) },
        { t: "Trạng thái", r: (x) => <Tag mau={x.trangThai === "Xong" ? "s-success" : "s-warning"}>{x.trangThai || "Mới thêm"}</Tag> },
        !khoa && { t: "", num: 1, r: (x) => !x.viec.some((v) => v.gioXong) && <Nut nho loai="text" onClick={() => { const y = { ...f }; delete y[x.id]; setF(y); }}>Bỏ</Nut> },
      ]} />
      {!khoa && <div className="row between wrap">
        <Chon aria-label="Thêm nhân viên ở lại" style={{ maxWidth: 340 }} gt={null} trong="+ Thêm nhân viên ở lại…" onDoi={(v) => v && setF({ ...f, [v]: [VIEC[d.nv.find((n) => n.id === v).viTri][0]] })} ds={d.nv.filter((n) => !f[n.id]).map((n) => [n.id, n.hoTen])} />
        <Nut loai="primary" icon="save" disabled={busy || !doi} onClick={luu}>Lưu danh sách</Nut>
      </div>}
    </>
  );
}
