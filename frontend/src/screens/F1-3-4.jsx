import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, Chon, DanhSach, Nut, SoLuong, Tag, Tai, The, Tim, Trang, XacNhan, useCham, useLam, useScreen } from "../shell";
import { gio, ngay, ngayGio, sl } from "../shell/tien";

/* /man-hinh/F1-3-4?mon=<id> */
export const meta = { screen: "F1.3.4", api: true };

export default function ScreenF1_3_4() {
  const { role } = useScreen();
  const [qs, setQs] = useSearchParams();
  const [tim, setTim] = useState("");
  const [loc, setLoc] = useState("tat-ca");
  const tk = useCham(tim);
  const q = useApi(() => http.get("/thuc-don/dinh-muc", { loc, tuKhoa: tk.trim() }), [loc, tk]);
  const nl = useApi(() => (role === "quanly" ? null : http.get("/kho/nguyen-lieu", { soDong: 200 })), [role]);
  const { lam, busy, tb } = useLam(q.reload);
  const dem = (q.data && q.data.demTheo) || {};
  return (
    <Trang tieuDe="Định mức món" tb={tb} ctx="Lượng nguyên liệu cho một đơn vị món; dùng để giữ tồn khi gọi và trừ kho khi thanh toán"
      toolbar={<><Tim gt={tim} onDoi={setTim} goiY="Tìm món" /><Chips gt={loc} onDoi={setLoc} ds={[["tat-ca", "Tất cả"], ["cho-duyet", "Chờ chủ quán duyệt", dem["Chờ chủ quán duyệt"]], ["chua-co", "Chưa có định mức", dem["Chưa có định mức"]]]} /></>}>
      <Tai q={q}>{(d) => {
        const id = Number(qs.get("mon")) || (d.duLieu[0] && d.duLieu[0].monId);
        return (
          <div className="split">
            <DanhSach chon={id} onChon={(k) => setQs({ mon: k }, { replace: true })} trong="Không có món nào." ds={d.duLieu.map((m) => ({ k: m.monId, t1: `${m.ma} ${m.ten}`, tag: <Tag>{m.banMoi ? m.banMoi.trangThai : m.soBanHieuLuc ? "Còn hiệu lực" : "Chưa có"}</Tag>, t2: m.tomTat || "Chưa có định mức" }))} />
            {id ? <ChiTiet key={id} id={id} moi={d} role={role} nl={nl.data ? nl.data.duLieu : []} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Chọn một món.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function ChiTiet({ id, moi, role, nl, lam, busy }) {
  const q = useApi(() => http.get(`/thuc-don/mon/${id}/dinh-muc`), [id, moi]);
  const [tuChoi, setTuChoi] = useState(false);
  const [soan, setSoan] = useState(null);
  const u = `/thuc-don/mon/${id}/dinh-muc/ban-moi`;
  return (
    <Tai q={q}>{(d) => {
      const b = d.banMoi, hl = d.banHieuLuc;
      const bt = role === "beptruong", chu = role === "chuquan";
      const cu = (nlId) => { const x = hl && hl.dong.find((y) => y.nguyenLieuId === nlId); return x ? x.luongDung : null; };
      const batDau = () => setSoan((b || hl || { dong: [] }).dong.map((x) => ({ nguyenLieuId: x.nguyenLieuId, luongDung: x.luongDung })));
      if (soan) {
        const n = (k) => nl.find((x) => x.id === k) || {};
        const ok = soan.length > 0 && soan.every((x) => x.nguyenLieuId && x.luongDung > 0);
        const luu = (viec, xong) => async () => { if (await lam(viec, xong)) setSoan(null); };
        const body = { dong: soan };
        return (
          <The tieuDe={`${d.mon.ten} · soạn bản mới`} phu={"Đơn vị món: 1 " + d.mon.donViBan} tag={<Tag>Nháp</Tag>}
            chan={<><Nut loai="text" onClick={() => setSoan(null)}>Hủy</Nut><span className="grow" />
              <Nut disabled={busy || !ok} onClick={luu(() => http.put(u, body), "Đã lưu nháp")}>Lưu nháp</Nut>
              {chu ? <Nut loai="primary" icon="check" disabled={busy || !ok} onClick={luu(() => http.put(u, { ...body, duyetNgay: true }), "Đã áp dụng định mức mới")}>Lưu và áp dụng</Nut> : <Nut loai="primary" icon="send" disabled={busy || !ok} onClick={luu(async () => { await http.put(u, body); return http.post(u + "/gui"); }, "Đã gửi chủ quán duyệt")}>Gửi chủ quán duyệt</Nut>}</>}>
            <Bang khoa="nguyenLieuId" ds={soan} trong="Thêm nguyên liệu ở dưới." cot={[
              { t: "Nguyên liệu", b: 1, r: (x) => n(x.nguyenLieuId).ten }, { t: "Loại", r: (x) => <Tag mau="s-neutral">{n(x.nguyenLieuId).loai}</Tag> }, { t: "ĐVT kho", r: (x) => n(x.nguyenLieuId).dvtKho }, { t: "Đang hiệu lực", num: 1, r: (x) => sl(cu(x.nguyenLieuId)) || "—" },
              { t: "Bản mới", num: 1, r: (x) => <SoLuong nho aria-label={"Lượng " + n(x.nguyenLieuId).ten} gt={x.luongDung} onDoi={(v) => setSoan(soan.map((y) => (y === x ? { ...y, luongDung: v } : y)))} /> },
              { t: "", r: (x) => <Nut nho loai="text" onClick={() => setSoan(soan.filter((y) => y !== x))}>Bỏ</Nut> },
            ]} />
            <div className="mt-3" style={{ maxWidth: 340 }}><Chon aria-label="Thêm nguyên liệu" gt={null} trong="+ Thêm nguyên liệu…" onDoi={(v) => v && setSoan([...soan, { nguyenLieuId: v, luongDung: null }])} ds={nl.filter((x) => x.loai !== "Vật tư" && x.dangDung && !soan.some((y) => y.nguyenLieuId === x.id)).map((x) => [x.id, `${x.ten} (${x.dvtKho})`])} /></div>
            <p className="hint mt-2">Bản mới có hiệu lực từ đầu ngày kinh doanh kế tiếp hoặc lúc duyệt, tùy giờ nào muộn hơn. Order đã gửi giữ định mức cũ.</p>
          </The>
        );
      }
      const xem = b || hl;
      return (
        <The tieuDe={`${d.mon.ten}${xem ? " · bản " + xem.soBan : ""}`} phu={`Đơn vị món: 1 ${d.mon.donViBan}${xem && xem.nguoiLap ? " · " + xem.nguoiLap.hoTen + " lập" : ""}${xem ? ` · hiệu lực ${gio(xem.hieuLucTu)} ${ngay(xem.hieuLucTu)}` : ""}`} tag={<Tag>{b ? b.trangThai : hl ? "Còn hiệu lực" : "Chưa có"}</Tag>}
          chan={<>
            {b && b.trangThai === "Chờ duyệt" && chu && <><Nut loai="danger-o" onClick={() => setTuChoi(true)}>Từ chối</Nut><span className="grow" /><Nut loai="primary" icon="check" disabled={busy} onClick={() => lam(() => http.post(u + "/duyet"), `Đã duyệt bản ${b.soBan}`)}>Duyệt bản {b.soBan}</Nut></>}
            {b && b.trangThai === "Chờ duyệt" && bt && <><span className="sm muted grow">Đang chờ chủ quán duyệt.</span><Nut loai="text" disabled={busy} onClick={() => lam(() => http.post(u + "/rut-lai"), "Đã rút về nháp")}>Rút lại đề xuất</Nut></>}
            {b && b.trangThai === "Nháp" && (bt || chu) && <><Nut loai="text" disabled={busy} onClick={() => lam(() => http.del(u), "Đã xóa bản nháp")}>Xóa nháp</Nut><span className="grow" /><Nut onClick={batDau}>Sửa nháp</Nut>{bt && <Nut loai="primary" icon="send" disabled={busy} onClick={() => lam(() => http.post(u + "/gui"), "Đã gửi chủ quán duyệt")}>Gửi chủ quán duyệt</Nut>}</>}
            {!b && (bt || chu) && <><span className="grow" /><Nut loai="primary" icon="pencil" disabled={!nl.length} onClick={batDau}>{hl ? "Soạn bản mới" : "Lập định mức"}</Nut></>}
            {role === "quanly" && <span className="sm muted">Bếp trưởng lập, chủ quán duyệt.</span>}</>}>
          <Bang ds={xem ? xem.dong : []} trong="Món chưa có định mức nên chưa trừ được kho." lop={(x) => (b && cu(x.nguyenLieuId) !== x.luongDung ? "warn" : "")} cot={[
            { t: "Nguyên liệu", b: 1, r: (x) => x.ten }, { t: "Loại", r: (x) => <Tag mau="s-neutral">{x.loai}</Tag> }, { t: "ĐVT kho", r: (x) => x.dvtKho },
            b && { t: "Đang hiệu lực", num: 1, r: (x) => (cu(x.nguyenLieuId) == null ? "—" : sl(cu(x.nguyenLieuId))) }, { t: b ? `Bản ${b.soBan} (đề xuất)` : "Lượng dùng", num: 1, b: 1, r: (x) => sl(x.luongDung) },
          ]} />
          {b && hl && hl.dong.filter((x) => !b.dong.some((y) => y.nguyenLieuId === x.nguyenLieuId)).map((x) => <p className="sm warning-t mt-2" key={x.id}>Bản mới bỏ {x.ten} ({sl(x.luongDung)} {x.dvtKho}).</p>)}
          {d.biTuChoi.slice(0, 1).map((x, i) => <p className="sm muted mt-3" key={i}>Lần bị từ chối gần nhất: {x.lyDoTuChoi}</p>)}
          {d.lichSu.length > 1 && <><h4 className="mt-4">Các bản đã duyệt</h4><div className="history mt-2">{d.lichSu.slice().reverse().map((x) => <div className="ev" key={x.soBan}><div className="t">Bản {x.soBan} · từ {ngayGio(x.hieuLucTu)}{x.hieuLucDen ? " đến " + ngayGio(x.hieuLucDen) : ""}</div>{x.dong.map((y) => `${y.ten} ${sl(y.luongDung)} ${y.dvtKho}`).join(", ")}</div>)}</div></>}
          {tuChoi && <XacNhan tieuDe={`Từ chối bản ${b.soBan}`} moTa={hl ? `Bản ${hl.soBan} tiếp tục hiệu lực.` : null} lyDo nut="Từ chối" nguyHiem busy={busy} onDong={() => setTuChoi(false)} onOk={(lyDo) => lam(() => http.post(u + "/tu-choi", { lyDo }), "Đã từ chối")} />}
        </The>
      );
    }}</Tai>
  );
}
