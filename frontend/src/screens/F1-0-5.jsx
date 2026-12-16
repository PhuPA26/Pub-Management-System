import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chu, Cong, Hop, Icon, Nut, Tag, Tai, Tich, Trang, Truong, useForm, useLam } from "../shell";

export const meta = { screen: "F1.0.5", api: true };
const ICON = { TM: "banknote", CK: "qr-code", THE: "credit-card" };

export default function ScreenF1_0_5() {
  const [sua, setSua] = useState(null);
  const q = useApi(() => http.get("/quan-tri/phuong-thuc-tt"), []);
  const { lam, busy, tb } = useLam(q.reload);
  const doi = (p, d, xong) => lam(() => http.patch(`/quan-tri/phuong-thuc-tt/${p.id}`, d), xong);
  return (
    <Trang tieuDe="Phương thức thanh toán" tb={tb} ctx="Một hóa đơn được trả bằng nhiều phương thức; tổng các khoản phải bằng tổng phải trả" acts={<Nut icon="plus" onClick={() => setSua({})}>Thêm phương thức</Nut>}>
      <Tai q={q}>{(ds) => <Bang ds={ds} lop={(p) => (p.dangDung ? "" : "off")} cot={[
        { t: "Phương thức", b: 1, r: (p) => <span className="row"><Icon name={ICON[p.ma] || "wallet"} />{p.ten}</span> },
        { t: "Cần mã giao dịch", r: (p) => (p.batBuocMaGd ? "Có" : "Không") },
        { t: "Tài khoản nhận", sm: 1, r: (p) => (p.laTienMat ? "Két quầy thu ngân · tính tiền thừa" : p.soTaiKhoan ? `${p.nganHang} · ${p.soTaiKhoan} · ${p.chuTaiKhoan}` : "Không ghi tài khoản") },
        { t: "Hiện trên màn thanh toán", r: (p) => <Cong nhan={"Hiện " + p.ten} gt={p.hienTrenManTt} disabled={busy} onDoi={(v) => doi(p, { hienTrenManTt: v }, v ? `Đã hiện ${p.ten}` : `Đã ẩn ${p.ten}`)} /> },
        { t: "Đang dùng", r: (p) => <span className="row"><Cong nhan={"Dùng " + p.ten} gt={p.dangDung} disabled={busy} onDoi={(v) => doi(p, { dangDung: v }, v ? `Dùng lại ${p.ten}` : `Ngừng dùng ${p.ten}`)} /><Tag>{p.dangDung ? "Đang dùng" : "Ngừng dùng"}</Tag></span> },
        { t: "", r: (p) => <Nut nho loai="text" onClick={() => setSua(p)}>Sửa</Nut> },
      ]} />}</Tai>
      <p className="hint">Ngừng dùng một phương thức không xóa các khoản đã thu trước đó.</p>
      {sua && <Sua p={sua} lam={lam} busy={busy} onDong={() => setSua(null)} />}
    </Trang>
  );
}

function Sua({ p, lam, busy, onDong }) {
  const moi = !p.id;
  const [f, dat] = useForm({ ma: "", ten: p.ten || "", batBuocMaGd: p.batBuocMaGd ?? true, nganHang: p.nganHang || "", soTaiKhoan: p.soTaiKhoan || "", chuTaiKhoan: p.chuTaiKhoan || "", mauNoiDungCk: p.mauNoiDungCk || "" });
  const luu = () => {
    const d = { ten: f.ten.trim() };
    if (!p.laTienMat) Object.assign(d, { batBuocMaGd: f.batBuocMaGd, nganHang: f.nganHang.trim() || null, soTaiKhoan: f.soTaiKhoan.trim() || null, chuTaiKhoan: f.chuTaiKhoan.trim() || null, mauNoiDungCk: f.mauNoiDungCk.trim() || null });
    if (moi) d.ma = f.ma.trim();
    return lam(() => (moi ? http.post("/quan-tri/phuong-thuc-tt", d) : http.patch(`/quan-tri/phuong-thuc-tt/${p.id}`, d)), "Đã lưu " + d.ten);
  };
  return (
    <Hop tieuDe={moi ? "Thêm phương thức" : "Sửa phương thức: " + p.ten} nut="Lưu phương thức" busy={busy} onDong={onDong} khoa={!f.ten.trim() || (moi && !f.ma.trim())} onOk={luu}>
      <div className="form-grid">
        {moi && <Truong nhan="Mã" bb c={4}><Chu gt={f.ma} onDoi={(v) => dat("ma")(v.toUpperCase())} placeholder="MOMO" /></Truong>}
        <Truong nhan="Tên hiển thị" bb c={moi ? 8 : 12}><Chu gt={f.ten} onDoi={dat("ten")} /></Truong>
      </div>
      {!p.laTienMat && (
        <>
          <Tich gt={f.batBuocMaGd} onDoi={dat("batBuocMaGd")}>Bắt buộc nhập mã giao dịch khi xác nhận khoản</Tich>
          <div className="form-grid">
            <Truong nhan="Ngân hàng" c={6}><Chu gt={f.nganHang} onDoi={dat("nganHang")} /></Truong>
            <Truong nhan="Số tài khoản" c={6}><Chu gt={f.soTaiKhoan} onDoi={dat("soTaiKhoan")} inputMode="numeric" /></Truong>
            <Truong nhan="Chủ tài khoản" c={6}><Chu gt={f.chuTaiKhoan} onDoi={dat("chuTaiKhoan")} /></Truong>
            <Truong nhan="Mẫu nội dung chuyển khoản" c={6} goi="{so_hoa_don} được thay bằng số hóa đơn"><Chu gt={f.mauNoiDungCk} onDoi={dat("mauNoiDungCk")} placeholder="{so_hoa_don}" /></Truong>
          </div>
        </>
      )}
    </Hop>
  );
}
