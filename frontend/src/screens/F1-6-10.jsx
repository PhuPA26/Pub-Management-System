import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chu, Dai, Kv, Nhac, Nut, Tag, Tai, The, Tich, Trang, Truong, XacNhan, useLam, useNgayKd, useScreen } from "../shell";
import { congNgay, ngay, ngayGio, thuHai, thuNgan } from "../shell/tien";

export const meta = { screen: "F1.6.10", api: true };

export default function ScreenF1_6_10() {
  const homNay = useNgayKd();
  const [chon, setChon] = useState(null);
  const tuan = chon || (homNay && congNgay(thuHai(homNay), 7));
  const q = useApi(() => (tuan ? http.get("/nhan-vien/dang-ky-ca/cua-toi", { tuan }) : null), [tuan]);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Đăng ký ca mong muốn" tb={tb} ctx={q.data ? `Tuần ${ngay(tuan).slice(0, 5)} – ${ngay(congNgay(tuan, 6))}, gửi trước ${ngayGio(q.data.hanGui)} để kịp xếp lịch` : ""} acts={q.data && <Tag>{q.data.trangThai}</Tag>}
      toolbar={tuan && <><Nut nho icon="chevron-left" disabled={tuan <= congNgay(thuHai(homNay), 7)} onClick={() => setChon(congNgay(tuan, -7))}>Tuần trước</Nut><Nut nho icon="chevron-right" onClick={() => setChon(congNgay(tuan, 7))}>Tuần sau</Nut></>}>
      <Tai q={q}>{(d) => <Phieu key={d.tuanBatDau + d.trangThai} d={d} lam={lam} busy={busy} />}</Tai>
    </Trang>
  );
}

function Phieu({ d, lam, busy }) {
  const { who } = useScreen();
  const gui0 = d.trangThai === "Đã gửi";
  const [chon, setChon] = useState(() => new Set(d.dong.map((x) => x.ngay + "|" + x.caLamViecId)));
  const [gc, setGc] = useState(() => Object.fromEntries(d.dong.filter((x) => x.ghiChu).map((x) => [x.ngay, x.ghiChu])));
  const [chung, setChung] = useState(d.ghiChu || "");
  const [hop, setHop] = useState(false);
  const ngays = Array.from({ length: 7 }, (_, i) => congNgay(d.tuanBatDau, i));
  const doi = (k) => setChon((s) => { const x = new Set(s); if (!x.delete(k)) x.add(k); return x; });
  const luu = () => http.put("/nhan-vien/dang-ky-ca/cua-toi", { tuanBatDau: d.tuanBatDau, ghiChu: chung.trim() || null, dong: [...chon].sort().map((k) => { const [n, c] = k.split("|"); return { ngay: n, caLamViecId: Number(c), ghiChu: (gc[n] || "").trim() || null }; }) });
  const nghi = ngays.filter((n) => ![...chon].some((k) => k.startsWith(n)));
  return (
    <div className="split-r">
      <The chan={!gui0 && <><Nut disabled={busy} onClick={() => lam(luu, "Đã lưu nháp")}>Lưu nháp</Nut><span className="grow" /><Nut loai="primary" icon="send" disabled={busy || !chon.size} onClick={() => setHop(true)}>Gửi đăng ký</Nut></>}>
        {gui0 && <div className="mb-4"><Nhac loai={d.dungHan === false ? "warning" : "success"} icon="check-circle-2">Đã gửi {ngayGio(d.thoiDiemGui)}{d.dungHan === false ? ", muộn hơn hạn" : ""}. Phiếu đã gửi không sửa được; cần đổi thì báo quản lý ca.</Nhac></div>}
        <Bang khoa={(n) => n} ds={ngays} cot={[
          { t: "Ngày", b: 1, r: (n) => `${thuNgan(n)} ${ngay(n).slice(0, 5)}` },
          ...d.caCoTheDangKy.map((c) => ({ t: `Ca ${c.ma}, ${c.gioBatDau}–${c.gioKetThuc}`, r: (n) => <Tich disabled={gui0} gt={chon.has(n + "|" + c.caLamViecId)} onDoi={() => doi(n + "|" + c.caLamViecId)}><span className="sr-only">{`Ca ${c.ma} ${ngay(n)}`}</span></Tich> })),
          { t: "Ghi chú", r: (n) => (gui0 ? gc[n] : [...chon].some((k) => k.startsWith(n)) ? <Chu nho aria-label={"Ghi chú " + ngay(n)} gt={gc[n]} onDoi={(v) => setGc({ ...gc, [n]: v })} /> : <span className="sm muted">Xin nghỉ</span>) },
        ]} />
        <div className="mt-4"><Truong nhan="Ghi chú chung"><Dai disabled={gui0} gt={chung} onDoi={setChung} placeholder="Ví dụ: muốn làm khu sân" /></Truong></div>
      </The>
      <The tieuDe="Tóm tắt"><Kv ds={[["Nhân viên", who], ["Số ca đăng ký", `${chon.size} ca, ${7 - nghi.length} ngày`], ["Ngày nghỉ", nghi.map((n) => `${thuNgan(n)} ${ngay(n).slice(0, 5)}`).join(", ") || "Không"]]} /><p className="hint mt-3">Đăng ký là mong muốn, không phải lịch chính thức. Quản lý ca xem đăng ký khi lập lịch tuần.</p></The>
      {hop && <XacNhan tieuDe="Gửi đăng ký ca" moTa="Gửi rồi không sửa được. Bạn đã kiểm tra các ca đã chọn?" nut="Gửi" busy={busy} onDong={() => setHop(false)} onOk={() => lam(async () => { await luu(); return http.post("/nhan-vien/dang-ky-ca/cua-toi/gui", { tuanBatDau: d.tuanBatDau }); }, (r) => ["Đã gửi đăng ký ca", ...r.canhBao].join(". "))} />}
    </div>
  );
}
