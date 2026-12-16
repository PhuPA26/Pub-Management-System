import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chon, Dai, DanhSach, Nut, Seg, SoLuong, Tag, Tai, The, Tien, Trang, Truong, XacNhan, useForm, useLam } from "../shell";
import { ngayGio, sl, so } from "../shell/tien";

export const meta = { screen: "F1.4.15", api: true };
const dau = (n, f) => (n > 0 ? "+" : n < 0 ? "−" : "") + f(Math.abs(n));

export default function ScreenF1_4_15() {
  const [chon, setChon] = useState(null);
  const q = useApi(() => http.get("/kho/phieu-dieu-chinh", { soDong: 100 }), []);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Phiếu điều chỉnh kho" tb={tb} ctx="Sửa sai của chứng từ gốc bằng phiếu mới; không sửa, không xóa chứng từ gốc" acts={<Nut loai="primary" icon="plus" onClick={() => setChon("moi")}>Lập phiếu điều chỉnh</Nut>}>
      <Tai q={q}>{(d) => {
        const id = chon || (d.duLieu[0] && d.duLieu[0].id);
        return (
          <div className="split">
            <DanhSach chon={id} onChon={setChon} trong="Chưa có phiếu nào." ds={d.duLieu.map((p) => ({ k: p.id, t1: p.soPhieu, tag: <Tag>{p.trangThai}</Tag>, t2: `${p.loai}${p.chungTuGoc ? " " + p.chungTuGoc.so : p.bienBanKiemKe ? " " + p.bienBanKiemKe.soBienBan : ""} · ${p.lyDo}` }))} />
            {id === "moi" ? <Soan lam={lam} busy={busy} onXong={setChon} /> : id ? <Phieu key={id} id={id} d={d} lam={lam} busy={busy} onXong={setChon} /> : <div className="card"><div className="card-b muted">Chưa có phiếu điều chỉnh.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Phieu({ id, d, lam, busy, onXong }) {
  const q = useApi(() => http.get(`/kho/phieu-dieu-chinh/${id}`), [id, d]);
  const [xoa, setXoa] = useState(false);
  return (
    <Tai q={q}>{(p) => (
      <The tieuDe={p.soPhieu} phu={`${p.loai}${p.chungTuGoc ? " " + p.chungTuGoc.so : ""} · ${p.nguoiLap.hoTen} lập ${ngayGio(p.thoiDiem)}`} tag={<Tag>{p.trangThai}</Tag>}
        chan={p.thaoTacDuocPhep.length ? <><Nut loai="text" onClick={() => setXoa(true)}>Xóa nháp</Nut><span className="grow" /><Nut loai="primary" icon="save" disabled={busy} onClick={() => lam(() => http.post(`/kho/phieu-dieu-chinh/${id}/ghi-so`), "Đã ghi sổ " + p.soPhieu)}>Ghi sổ</Nut></> : null}>
        <p className="sm"><b>Lý do:</b> {p.lyDo}</p>
        <div className="mt-3"><Bang ds={p.dong} cot={[
          { t: "Nguyên liệu", b: 1, r: (x) => x.ten }, { t: "Lô", sm: 1, r: (x) => x.maLo || "—" }, { t: "Trước", num: 1, r: (x) => (x.donGiaSau != null ? `${so(x.donGiaTruoc)} đ/${x.dvtDonGia || x.dvtKho}` : `${sl(x.soLuongTruoc)} ${x.dvtKho}`) },
          { t: "Đúng", num: 1, b: 1, r: (x) => (x.donGiaSau != null ? `${so(x.donGiaSau)} đ/${x.dvtDonGia || x.dvtKho}` : `${sl(x.soLuongSau)} ${x.dvtKho}`) }, { t: "Thay đổi tồn", num: 1, r: (x) => dau(x.thayDoiTon, sl) }, { t: "Giá trị chênh", num: 1, r: (x) => dau(x.giaTriChenh, so) + " đ" },
        ]} /></div>
        {xoa && <XacNhan tieuDe={"Xóa nháp " + p.soPhieu} nut="Xóa" nguyHiem busy={busy} onDong={() => setXoa(false)} onOk={async () => { const r = await lam(() => http.del(`/kho/phieu-dieu-chinh/${id}`), "Đã xóa nháp"); if (r) onXong(null); return r; }} />}
      </The>
    )}</Tai>
  );
}

function Soan({ lam, busy, onXong }) {
  const [f, dat, het] = useForm({ goc: "phieu-nhap", id: null, kieu: "sl", gt: {}, lyDo: "" });
  const q = useApi(() => http.get("/kho/phieu-dieu-chinh/chung-tu-goc", { loai: f.goc }), [f.goc]);
  const nhap = f.goc === "phieu-nhap";
  return (
    <Tai q={q}>{(d) => {
      const c = d.duLieu.find((x) => x.id === f.id);
      const k = nhap ? "dongNhapId" : "dongXuatId", cu = nhap ? "soLuongKho" : "soLuong";
      const doi = c ? c.dong.filter((x) => f.gt[x[k]] != null && f.gt[x[k]] !== (f.kieu === "gia" ? x.donGia : x[cu])) : [];
      const gui = async (ghiSo) => {
        const r = await lam(async () => {
          const p = await http.post("/kho/phieu-dieu-chinh", { loai: nhap ? "Sửa phiếu nhập" : "Sửa phiếu xuất", [nhap ? "phieuNhapId" : "phieuXuatId"]: f.id, lyDo: f.lyDo.trim(), dong: doi.map((x) => ({ [k]: x[k], [f.kieu === "gia" ? "donGiaSau" : "soLuongSau"]: f.gt[x[k]] })) });
          onXong(p.id);
          return ghiSo ? http.post(`/kho/phieu-dieu-chinh/${p.id}/ghi-so`) : p;
        }, (p) => (ghiSo ? "Đã ghi sổ " : "Đã lưu nháp ") + p.soPhieu);
        return r;
      };
      return (
        <The tieuDe="Phiếu điều chỉnh mới" tag={<Tag>Nháp</Tag>} chan={<><span className="grow" /><Nut disabled={busy || !doi.length || !f.lyDo.trim()} onClick={() => gui(false)}>Lưu nháp</Nut><Nut loai="primary" icon="save" disabled={busy || !doi.length || !f.lyDo.trim()} onClick={() => gui(true)}>Lưu và ghi sổ</Nut></>}>
          <div className="form-grid">
            <Truong nhan="Chứng từ gốc" bb c={4}><Seg gt={f.goc} onDoi={(v) => het({ ...f, goc: v, id: null, kieu: "sl", gt: {} })} ds={[["phieu-nhap", "Phiếu nhập"], ["phieu-xuat", "Phiếu xuất"]]} /></Truong>
            <Truong nhan="Phiếu bị ghi sai" bb c={5}><Chon gt={f.id} onDoi={(v) => het({ ...f, id: v, gt: {} })} ds={d.duLieu.map((x) => [x.id, `${x.so} · ${x.doiTac || x.loai}`])} /></Truong>
            {nhap && <Truong nhan="Sửa" c={3}><Seg gt={f.kieu} onDoi={(v) => het({ ...f, kieu: v, gt: {} })} ds={[["sl", "Số lượng"], ["gia", "Đơn giá"]]} /></Truong>}
            <Truong nhan="Lý do" bb c={12}><Dai gt={f.lyDo} onDoi={dat("lyDo")} /></Truong>
          </div>
          {c && <div className="mt-4"><Bang khoa={k} ds={c.dong} cot={[
            { t: "Nguyên liệu", b: 1, r: (x) => x.ten }, { t: "Lô", sm: 1, r: (x) => x.maLo || "—" }, { t: "Trên chứng từ", num: 1, r: (x) => (f.kieu === "gia" ? `${so(x.donGia)} đ/${x.dvtDonGia}` : `${sl(x[cu])} ${x.dvtKho}`) },
            { t: "Đúng", num: 1, r: (x) => (f.kieu === "gia" ? <Tien nho rong={130} aria-label={"Giá đúng " + x.ten} gt={f.gt[x[k]]} onDoi={(v) => dat("gt")({ ...f.gt, [x[k]]: v })} /> : <SoLuong nho aria-label={"Số đúng " + x.ten} gt={f.gt[x[k]]} onDoi={(v) => dat("gt")({ ...f.gt, [x[k]]: v })} />) },
          ]} /><p className="hint mt-2">Chỉ nhập dòng cần sửa. Số lượng tính theo đơn vị kho. Đổi đơn giá thì giá vốn bình quân được tính lại.</p></div>}
        </The>
      );
    }}</Tai>
  );
}
