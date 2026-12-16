import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chon, Chu, Cong, DanhSach, Kv, Nhac, Nut, SoLuong, Tag, Tai, The, Tien, Trang, Truong, XacNhan, useForm, useLam, useNgayKd } from "../shell";
import { congNgay, ngay, ngayGio, tien } from "../shell/tien";

export const meta = { screen: "F1.8.7", api: true };

export default function ScreenF1_8_7() {
  const [chon, setChon] = useState(null);
  const [hop, setHop] = useState(false);
  const homNay = useNgayKd();
  const q = useApi(async () => { const [ds, hang, mau] = await Promise.all([http.get("/chinh-sach-diem"), http.get("/hang-thanh-vien"), http.get("/mau-voucher")]); return { ds, hang, mau: mau.filter((m) => m.nguon === "Lên hạng" && m.dangDung) }; }, []);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Chính sách điểm và hạng thành viên" tb={tb} ctx="Chính sách mới chỉ áp cho giao dịch từ ngày hiệu lực; chính sách đã ban hành không sửa" acts={<Nut loai="primary" icon="plus" onClick={() => setChon("moi")}>Lập chính sách mới</Nut>}>
      <Tai q={q}>{(d) => {
        const dung = d.ds.filter((c) => c.trangThai === "Đã ban hành" && homNay && c.hieuLucTu <= homNay).sort((a, b) => b.hieuLucTu.localeCompare(a.hieuLucTu))[0];
        const c = d.ds.find((x) => x.id === chon) || dung || d.ds[0];
        const tt = (x) => (dung && x.id === dung.id ? "Đang áp dụng" : x.trangThai === "Đã ban hành" && homNay && x.hieuLucTu > homNay ? "Sắp hiệu lực" : x.trangThai === "Đã ban hành" ? "Hết hiệu lực" : x.trangThai);
        return (
          <div className="split">
            <DanhSach chon={chon === "moi" ? null : c && c.id} onChon={setChon} ds={d.ds.map((x) => ({ k: x.id, t1: x.hieuLucTu ? "Từ " + ngay(x.hieuLucTu) : "Bản nháp " + x.id, tag: <Tag>{tt(x)}</Tag>, t2: `${tien(x.soTienMoiDiem)} = 1 điểm · điểm dùng trong ${x.hanDiemThang} tháng` }))} />
            {chon === "moi" ? (homNay && <Moi d={d} goc={dung || d.ds[0]} homNay={homNay} lam={lam} busy={busy} onXong={setChon} />) : c ? (
              <The tieuDe={c.hieuLucTu ? "Chính sách từ " + ngay(c.hieuLucTu) : "Bản nháp"} phu={c.thoiDiemBanHanh && "Ban hành " + ngayGio(c.thoiDiemBanHanh)} tag={<Tag>{tt(c)}</Tag>} chan={c.trangThai === "Nháp" && <><span className="grow" /><Nut loai="primary" disabled={busy} onClick={() => setHop(true)}>Ban hành</Nut></>}>
                <Kv ds={[["Tích điểm", `${tien(c.soTienMoiDiem)} = 1 điểm`], ["Hạn điểm", `${c.hanDiemThang} tháng từ ngày tích`], ["Xét hạng", `Ngày ${c.ngayXetHang} hằng tháng, theo chi tiêu ${c.soThangXetHang} tháng`]]} />
                <div className="mt-4"><Bang khoa="hangId" ds={c.nguong} trong="Chưa có ngưỡng hạng." cot={[{ t: "Hạng", b: 1, r: (n) => n.hang }, { t: "Chi tiêu từ", num: 1, r: (n) => tien(n.chiTieuToiThieu) }, { t: "Khách quen", r: (n) => { const h = d.hang.find((x) => x.id === n.hangId); return h && h.laKhachQuen ? <Tag mau="s-brand">Có</Tag> : "Không"; } }, { t: "Quà lên hạng", r: (n) => { const m = d.mau.find((x) => x.id === n.mauVoucherLenHangId); return m ? m.ten : "—"; } }, { t: "Hiện trên hóa đơn, đặt bàn", r: (n) => (n.hienTrenHdDatBan ? "Có" : "Không") }]} /></div>
                {hop && <XacNhan tieuDe="Ban hành chính sách" moTa={`Có hiệu lực từ ${c.hieuLucTu ? ngay(c.hieuLucTu) : "hôm nay"}. Ban hành rồi không sửa được.`} nut="Ban hành" busy={busy} onDong={() => setHop(false)} onOk={() => lam(() => http.post(`/chinh-sach-diem/${c.id}/ban-hanh`), "Đã ban hành chính sách")} />}
              </The>
            ) : null}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Moi({ d, goc, homNay, lam, busy, onXong }) {
  const [f, dat] = useForm({ tien: goc ? goc.soTienMoiDiem : 10000, han: goc ? goc.hanDiemThang : 12, thang: goc ? goc.soThangXetHang : 12, ngayXet: goc ? goc.ngayXetHang : 1, tu: congNgay(homNay, 1), nguong: d.hang.map((h, i) => { const n = goc && goc.nguong.find((x) => x.hangId === h.id); return { hangId: h.id, ten: h.ten, quen: h.laKhachQuen, muc: n ? n.chiTieuToiThieu : i ? null : 0, mau: n && d.mau.some((m) => m.id === n.mauVoucherLenHangId) ? n.mauVoucherLenHangId : null, hien: n ? n.hienTrenHdDatBan : true }; }) });
  const sua = (i, v) => dat("nguong")(f.nguong.map((x, j) => (j === i ? { ...x, ...v } : x)));
  const tang = f.nguong.every((n, i) => n.muc != null && (!i || n.muc > f.nguong[i - 1].muc));
  const du = f.tien > 0 && f.han > 0 && f.thang > 0 && f.ngayXet >= 1 && f.ngayXet <= 28 && f.tu >= homNay && tang;
  return (
    <The tieuDe="Chính sách mới" tag={<Tag>Nháp</Tag>} chan={<><span className="grow" /><Nut loai="primary" icon="save" disabled={busy || !du} onClick={async () => { const r = await lam(() => http.post("/chinh-sach-diem", { soTienMoiDiem: f.tien, hanDiemThang: Math.round(f.han), soThangXetHang: Math.round(f.thang), ngayXetHang: Math.round(f.ngayXet), hieuLucTu: f.tu, nguong: f.nguong.map((n) => ({ hangId: n.hangId, chiTieuToiThieu: n.muc, mauVoucherLenHangId: n.mau, hienTrenHdDatBan: n.hien })) }), "Đã lưu bản nháp, kiểm tra lại rồi ban hành"); if (r) onXong(r.id); }}>Lưu bản nháp</Nut></>}>
      <div className="form-grid">
        <Truong nhan="Số tiền được 1 điểm" bb c={4} goi="Tính trên tiền món sau giảm và phụ thu, không tính phí decor"><Tien gt={f.tien} onDoi={dat("tien")} /></Truong>
        <Truong nhan="Hạn điểm (tháng)" bb c={2}><SoLuong gt={f.han} onDoi={dat("han")} /></Truong>
        <Truong nhan="Xét chi tiêu (tháng)" bb c={2}><SoLuong gt={f.thang} onDoi={dat("thang")} /></Truong>
        <Truong nhan="Ngày xét hạng" bb c={2}><SoLuong gt={f.ngayXet} onDoi={dat("ngayXet")} /></Truong>
        <Truong nhan="Ngày hiệu lực" bb c={4}><Chu type="date" min={homNay} gt={f.tu} onDoi={dat("tu")} /></Truong>
      </div>
      <div className="mt-4"><Bang khoa="hangId" ds={f.nguong} cot={[{ t: "Hạng", b: 1, r: (n) => n.ten }, { t: "Chi tiêu từ (đ)", num: 1, r: (n, i) => (i ? <Tien nho rong={140} aria-label={"Ngưỡng " + n.ten} gt={n.muc} onDoi={(v) => sua(i, { muc: v })} /> : "0") }, { t: "Khách quen", r: (n) => (n.quen ? <Tag mau="s-brand">Có</Tag> : "Không") }, { t: "Voucher tặng khi lên hạng", r: (n, i) => i > 0 && <Chon nho aria-label={"Quà lên " + n.ten} gt={n.mau} trong="Không tặng" onDoi={(v) => sua(i, { mau: v })} ds={d.mau.map((m) => [m.id, m.ten])} /> }, { t: "Hiện trên hóa đơn, đặt bàn", r: (n, i) => <Cong nhan={"Hiện hạng " + n.ten} gt={n.hien} onDoi={(v) => sua(i, { hien: v })} /> }]} /></div>
      {!tang && <div className="mt-3"><Nhac loai="warning" icon="alert-triangle">Ngưỡng của hạng sau phải cao hơn hạng trước.</Nhac></div>}
      <p className="hint mt-3">Ưu đãi khách quen chỉ trao qua voucher. Mẫu quà lên hạng tạo ở màn Mẫu voucher, nguồn phát "Lên hạng".</p>
    </The>
  );
}
