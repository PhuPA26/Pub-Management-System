import { useState } from "react";
import { Link } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, Chon, Chu, Kpi, Kv, Nut, Tai, The, Trang, useNgayKd } from "../shell";
import { ngay, so } from "../shell/tien";

export const meta = { screen: "F1.8.10", api: true };

export default function ScreenF1_8_10() {
  const homNay = useNgayKd();
  const [tu, setTu] = useState("");
  const [den, setDen] = useState("");
  const [lau, setLau] = useState(60);
  const a = tu || (homNay && homNay.slice(0, 8) + "01"), b = den || homNay;
  const q = useApi(() => (a && b ? http.get("/khach-hang/bao-cao", { tuNgay: a, denNgay: b, khongGheNgay: lau }) : null), [a, b, lau]);
  return (
    <Trang tieuDe="Báo cáo khách hàng thân thiết" ctx="Hiệu quả chương trình điểm, hạng và voucher" acts={<Nut icon="printer" onClick={() => window.print()}>In</Nut>}
      toolbar={<><Chu type="date" aria-label="Từ ngày" style={{ width: 160 }} gt={a} onDoi={setTu} /><Chu type="date" aria-label="Đến ngày" style={{ width: 160 }} gt={b} onDoi={setDen} /><Chon aria-label="Lâu chưa quay lại" style={{ width: 240 }} gt={lau} onDoi={(v) => v && setLau(v)} ds={[30, 60, 90, 180].map((n) => [n, `Chưa quay lại trên ${n} ngày`])} /></>}>
      <Tai q={q}>{(d) => {
        const tong = d.thanhVienTheoHang.reduce((s, h) => s + h.soThanhVien, 0);
        return (
          <>
            <Kpi ds={[["Thành viên", so(tong), "Gồm cả tài khoản chưa kích hoạt"], ["Doanh thu từ thành viên", so(d.doanhThuThanhVien.doanhThu), `${d.doanhThuThanhVien.soHoaDon} hóa đơn, ${d.doanhThuThanhVien.tyLe.toLocaleString("vi-VN")}% doanh thu kỳ`], ["Giảm giá qua voucher", so(d.voucher.giaTriGiam), `${so(d.voucher.dung)} đã dùng / ${so(d.voucher.phat)} đã phát`], ["Khách quen lâu chưa quay lại", d.khachQuenLauChuaQuayLai.length, `Trên ${lau} ngày`, d.khachQuenLauChuaQuayLai.length ? "warning-t" : ""]]} />
            <div className="grid g2">
              <The tieuDe="Thành viên theo hạng">{d.thanhVienTheoHang.map((h) => <div className="hbar" key={h.hang} style={{ gridTemplateColumns: "110px 1fr 60px" }}><span>{h.hang}</span><span className="tr"><i style={{ width: (tong ? (h.soThanhVien / tong) * 100 : 0) + "%" }} /></span><span className="right b">{so(h.soThanhVien)}</span></div>)}<p className="hint mt-3">Chưa kích hoạt: {so(d.chuaKichHoat)} tài khoản, không tính vào các hạng.</p></The>
              <The tieuDe="Điểm trong kỳ"><Kv ds={[["Điểm phát", so(d.diem.phat)], ["Điểm đổi voucher", so(d.diem.tieuDoiVoucher)], ["Điểm trừ do hoàn tiền", so(d.diem.truHoanTien)], ["Điểm hết hạn", so(d.diem.hetHan)]]} /></The>
            </div>
            <The tieuDe="Khách quen lâu chưa quay lại" tag={d.khachQuenLauChuaQuayLai.length > 0 && <Link className="btn btn-text btn-sm" to={screenPath("F1.8.9")}>Lập đợt phát voucher</Link>}><Bang gon ds={d.khachQuenLauChuaQuayLai} trong="Không có khách quen nào vắng lâu." cot={[{ t: "Khách", b: 1, r: (k) => k.hoTen || k.sdt }, { t: "Số điện thoại", r: (k) => k.sdt }, { t: "Hạng", r: (k) => k.hang.ten }, { t: "Chi tiêu 12 tháng", num: 1, r: (k) => so(k.chiTieu12Thang) }, { t: "Ghé gần nhất", r: (k) => ngay(k.lanGheGanNhat) || "Chưa ghé" }]} /></The>
          </>
        );
      }}</Tai>
    </Trang>
  );
}
