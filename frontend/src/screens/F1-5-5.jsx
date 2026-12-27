import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, Chips, Chu, DanhSach, Icon, Nhac, Nut, Tag, Tai, The, Tim, Trang, Trangs, useCham, useLam, useScreen } from "../shell";
import { gio, inHoaDon, ngay, ngayGio, so, tien } from "../shell/tien";

/* /man-hinh/F1-5-5?id=<hóa đơn> */
export const meta = { screen: "F1.5.5", api: true };

export default function ScreenF1_5_5() {
  const { role } = useScreen();
  const [qs, setQs] = useSearchParams();
  const [tim, setTim] = useState("");
  const [ban, setBan] = useState("");
  const [ngayKd, setNgay] = useState("");
  const [tt, setTt] = useState("");
  const [ca, setCa] = useState("");
  const [trang, setTrang] = useState(1);
  const s = useCham(tim), b = useCham(ban);
  const q = useApi(() => http.get("/hoa-don", { so: s.trim(), ban: b.trim().toUpperCase(), ngayKd, ca, trangThai: tt, trang, soDong: 30 }), [s, b, ngayKd, ca, tt, trang]);
  const { lam, busy, tb } = useLam();
  const doi = (f) => (v) => { f(v); setTrang(1); };
  const dem = (q.data && q.data.demTheo) || {};
  return (
    <Trang tieuDe="Tra cứu và in lại hóa đơn" tb={tb} ctx="Hóa đơn đã thanh toán không sửa, không xóa; sai sót xử lý bằng phiếu hoàn tiền"
      toolbar={<>
        <Tim gt={tim} onDoi={doi(setTim)} goiY="Số hóa đơn" />
        <Chu aria-label="Bàn" placeholder="Bàn" gt={ban} onDoi={doi(setBan)} style={{ width: 90 }} />
        <Chu aria-label="Ngày kinh doanh" type="date" gt={ngayKd} onDoi={doi(setNgay)} style={{ width: 160 }} />
        <Chips gt={ca} onDoi={doi(setCa)} ds={[["", "Mọi ca"], ["A", "Ca A"], ["B", "Ca B"]]} />
        <Chips gt={tt} onDoi={doi(setTt)} ds={[["", "Tất cả"], ["Đã thanh toán", "Đã thanh toán", tt ? null : dem["Đã thanh toán"]], ["Tạm", "Tạm", tt ? null : dem["Tạm"]], ["Đã hủy", "Đã hủy", tt ? null : dem["Đã hủy"]]]} />
      </>}>
      <Tai q={q}>{(d) => {
        const id = Number(qs.get("id")) || (d.duLieu[0] && d.duLieu[0].id);
        return (
          <div className="split">
            <div>
              <DanhSach chon={id} onChon={(k) => setQs({ id: k }, { replace: true })} trong="Không tìm thấy hóa đơn." ds={d.duLieu.map((h) => ({ k: h.id, t1: h.soHoaDon, tag: <Tag>{h.trangThai}</Tag>, t2: [h.ban, ngayGio(h.thoiDiemThanhToan) || ngay(h.ngayKd), tien(h.tongPhaiTra), h.coHoanTien && "có hoàn tiền"].filter(Boolean).join(", ") }))} />
              <Trangs d={d} onDoi={setTrang} />
            </div>
            {id ? <HoaDon key={id} id={id} role={role} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Chọn một hóa đơn.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

export function DongTien({ h }) {
  return (
    <div className="grid g2 mt-4">
      <div className="totals">
        <div className="ln"><span>Tiền món</span><span>{tien(h.tamTinh)}</span></div>
        {h.tienGiamUuDai > 0 && <div className="ln"><span>{h.voucher ? "Voucher " + h.voucher.ma : h.chuongTrinh ? h.chuongTrinh.ma : "Ưu đãi"}</span><span>−{tien(h.tienGiamUuDai)}</span></div>}
        {h.tienGiamNgoaiCt > 0 && <div className="ln"><span>Giảm ngoài chương trình</span><span>−{tien(h.tienGiamNgoaiCt)}</span></div>}
        {h.phuThuPhongRieng > 0 && <div className="ln"><span>Phụ thu phòng riêng</span><span>{tien(h.phuThuPhongRieng)}</span></div>}
        {h.phuThuNgayLe > 0 && <div className="ln"><span>Phụ thu ngày lễ</span><span>{tien(h.phuThuNgayLe)}</span></div>}
        {h.phiDecor > 0 && <div className="ln"><span>Phí decor</span><span>{tien(h.phiDecor)}</span></div>}
        {h.truCoc > 0 && <div className="ln"><span>Trừ cọc</span><span>−{tien(h.truCoc)}</span></div>}
        <div className="ln sum"><span>Phải trả</span><span>{tien(h.tongPhaiTra)}</span></div>
        {h.cocDuTraKhach > 0 && <div className="ln"><span>Cọc dư trả lại khách</span><span>{tien(h.cocDuTraKhach)}</span></div>}
      </div>
      <div className="totals">
        {h.khoan.map((k) => <div className="ln" key={k.id}><span>{k.phuongThuc.ten}{k.maGiaoDich ? ", " + k.maGiaoDich : ""}</span><span>{tien(k.soTien)}</span></div>)}
        {h.khach && <div className="ln"><span>Khách {h.khach.hoTen}</span><span>+{so(h.diemCong)} điểm</span></div>}
        {h.lyDoHuy && <div className="ln"><span>Lý do hủy</span><span>{h.lyDoHuy}</span></div>}
      </div>
    </div>
  );
}

function HoaDon({ id, role, lam, busy }) {
  const q = useApi(async () => { const [h, ht] = await Promise.all([http.get(`/hoa-don/${id}`), http.get("/hoan-tien")]); return { h, ht: ht.filter((x) => x.hoaDon.id === id) }; }, [id]);
  return (
    <Tai q={q}>{({ h, ht }) => (
      <The tieuDe={`${h.soHoaDon}, ${h.ban}`} phu={`Ngày kinh doanh ${ngay(h.ngayKd)}, ${h.soKhach} khách, lập ${gio(h.thoiDiemLap)} bởi ${h.nguoiLap.hoTen}${h.phucVu && h.phucVu.length ? ", phục vụ " + h.phucVu.join(", ") : ""}${h.thoiDiemThanhToan ? ", thanh toán " + ngayGio(h.thoiDiemThanhToan) : ""}`} tag={<Tag>{h.trangThai}</Tag>}
        chan={h.trangThai === "Đã hủy" ? null : <>
          <Nut icon="printer" disabled={busy} onClick={async () => { const r = await lam(() => http.post(`/hoa-don/${id}/in`), (x) => `Đã in lần ${x.soLanIn}`); if (r) { inHoaDon(r); q.reload(); } }}>In lại 80 mm</Nut>
          <span className="sm muted">Đã in {h.soLanIn} lần</span><span className="grow" />
          {role === "thungan" && h.trangThai === "Đã thanh toán" && <Link className="btn btn-primary" to={screenPath("F1.5.6") + "?hoaDon=" + id}><Icon name="undo-2" />Lập phiếu hoàn tiền</Link>}
        </>}>
        <Bang gon ds={h.dong} cot={[{ t: "Món", r: (d) => d.ten }, { t: "SL", num: 1, r: (d) => d.soLuong }, { t: "Đơn giá", num: 1, r: (d) => so(d.donGia) }, { t: "Thành tiền", num: 1, r: (d) => so(d.thanhTien) }]} />
        <DongTien h={h} />
        {ht.length > 0 && <div className="mt-4"><Nhac icon="undo-2">Phiếu hoàn liên quan: {ht.map((x) => <Link key={x.id} to={screenPath("F1.5.6") + "?id=" + x.id} style={{ marginRight: 8 }}>{x.soPhieu} ({tien(x.soTienHoan)}, {x.trangThai.toLowerCase()})</Link>)}</Nhac></div>}
      </The>
    )}</Tai>
  );
}
