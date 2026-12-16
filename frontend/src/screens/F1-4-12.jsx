import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, Chon, Chu, Kpi, Nut, Tai, Trang, useLam } from "../shell";
import { ngay, ngayGio, sl } from "../shell/tien";

export const meta = { screen: "F1.4.12", api: true };
const XUAT = [["ban", "bán"], ["haoHut", "hao hụt"], ["huy", "hủy"], ["traNcc", "trả NCC"], ["decor", "decor"], ["dieuChinh", "điều chỉnh"]];

export default function ScreenF1_4_12() {
  const [nl, setNl] = useState(null);
  const [tu, setTu] = useState("");
  const [den, setDen] = useState("");
  const [lo, setLo] = useState("");
  const ds = useApi(() => http.get("/kho/nguyen-lieu", { soDong: 200 }), []);
  const id = nl || (ds.data && ds.data.duLieu[0] && ds.data.duLieu[0].id);
  const q = useApi(async () => {
    if (!id) return null;
    const hom = tu && den ? null : (await http.get("/he-thong/dong-ho")).bayGio.slice(0, 10);
    const t = { tuNgay: tu || hom, denNgay: den || hom };
    return http.get("/kho/the-kho", { nguyenLieuId: id, ...t, maLo: lo });
  }, [id, tu, den, lo]);
  const { lam, busy, tb } = useLam();
  const d = q.data;
  return (
    <Trang tieuDe="Thẻ kho" tb={tb} ctx="Nhập, xuất, tồn của một nguyên liệu theo từng chứng từ phát sinh"
      acts={<><Nut icon="printer" onClick={() => window.print()}>In</Nut><Nut loai="primary" icon="file-spreadsheet" disabled={busy || !d} onClick={() => lam(() => http.taiFile("/kho/the-kho", { nguyenLieuId: id, tuNgay: d.tuNgay, denNgay: d.denNgay, maLo: lo, dinhDang: "xlsx" }))}>Xuất Excel</Nut></>}
      toolbar={<>
        <Chon aria-label="Nguyên liệu" style={{ width: 280 }} gt={id} onDoi={(v) => { setNl(v); setLo(""); }} ds={(ds.data ? ds.data.duLieu : []).map((x) => [x.id, x.ten])} />
        <Chu type="date" aria-label="Từ ngày" style={{ width: 160 }} gt={tu || (d && d.tuNgay)} onDoi={(v) => { setTu(v); if (!den && d) setDen(d.denNgay); }} /><Chu type="date" aria-label="Đến ngày" style={{ width: 160 }} gt={den || (d && d.denNgay)} onDoi={(v) => { setDen(v); if (!tu && d) setTu(d.tuNgay); }} />
        {d && d.dsLo.length > 0 && <Chips gt={lo} onDoi={setLo} ds={[["", "Mọi lô"], ...d.dsLo.map((l) => [l, l])]} />}
      </>}>
      <Tai q={q}>{(t) => {
        const dv = t.nguyenLieu.dvtKho;
        return (
          <>
            <Kpi ds={[["Tồn đầu", sl(t.tonDau), dv], ["Nhập", "+" + sl(t.nhap), t.hoanNhap ? `thêm hoàn nhập ${sl(t.hoanNhap)}` : dv], ["Xuất", "−" + sl(t.xuat.tong), XUAT.filter(([k]) => t.xuat[k]).map(([k, n]) => `${n} ${sl(t.xuat[k])}`).join(" · ") || dv], ["Tồn cuối", sl(t.tonCuoi), dv]]} />
            <Bang ds={t.dong} trong="Không có chứng từ nào trong kỳ." cot={[
              { t: "Thời điểm", r: (x) => ngayGio(x.thoiDiem) }, { t: "Chứng từ", r: (x) => (x.chungTu ? x.chungTu.so : "—") }, { t: "Diễn giải", r: (x) => x.dienGiai }, { t: "Lô", sm: 1, r: (x) => x.maLo },
              { t: "Nhập", num: 1, r: (x) => x.soLuong > 0 && sl(x.soLuong) }, { t: "Xuất", num: 1, r: (x) => x.soLuong < 0 && sl(-x.soLuong) }, { t: "Tồn", num: 1, b: 1, r: (x) => sl(x.tonSau) },
            ]} chan={<tr><td colSpan="4">Cộng kỳ {ngay(t.tuNgay)} – {ngay(t.denNgay)}</td><td className="num">{sl(t.nhap + t.hoanNhap)}</td><td className="num">{sl(t.xuat.tong)}</td><td className="num">{sl(t.tonCuoi)}</td></tr>} />
          </>
        );
      }}</Tai>
    </Trang>
  );
}
