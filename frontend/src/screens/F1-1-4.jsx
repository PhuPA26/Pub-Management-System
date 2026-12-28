import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, Chon, Kv, Nut, SoLuong, Tag, Tai, The, Trang, Truong, useLam, useScreen } from "../shell";
import { gio, tien } from "../shell/tien";

/* /man-hinh/F1-1-4?ban=B06 */
export const meta = { screen: "F1.1.4", api: true };

export default function ScreenF1_1_4() {
  const navigate = useNavigate();
  const { role } = useScreen();
  const [qs, setQs] = useSearchParams();
  const ma = qs.get("ban");
  const q = useApi(async () => {
    const ban = (await http.get("/ban")).duLieu;
    const n = ban.find((b) => b.ma === ma && b.order);
    return { ban, n, o: n ? await http.get(`/order/${n.order.id}`) : null };
  }, [ma]);
  const { lam, busy, tb } = useLam(q.reload);
  const [sl, setSl] = useState({});
  const [dich, setDich] = useState(null);
  const [khach, setKhach] = useState(1);
  const doi = (d, them) => setSl((s) => ({ ...s, [d.id]: Math.min(d.soLuongTinh, Math.max(0, (s[d.id] || 0) + them)) }));
  return (
    <Trang tieuDe={ma ? "Tách bàn " + ma : "Tách bàn"} tb={tb} ctx="Một phần khách chuyển sang bàn khác và tính riêng">
      <Tai q={q}>{({ ban, n, o }) => {
        const mo = ban.filter((b) => b.order && b.order.vaiBan !== "Bàn ghép" && b.trangThai === "Đang phục vụ" && (role === "quanly" || b.khuVuc.loaiXep !== "VIP"));
        if (!n) return <The tieuDe="Chọn bàn cần tách"><Chon gt={null} onDoi={(v) => v && setQs({ ban: v })} trong={mo.length ? "Bàn đang phục vụ" : "Không có bàn nào đang phục vụ"} ds={mo.map((b) => [b.ma, `${b.ma}, ${b.order.soKhach} khách`])} /></The>;
        const dong = o.dong.filter((d) => d.soLuongTinh > 0 && d.trangThai !== "Chờ xác nhận");
        const chuyen = dong.filter((d) => sl[d.id] > 0);
        const tienChuyen = chuyen.reduce((s, d) => s + sl[d.id] * d.gia, 0);
        const hetDong = chuyen.length > 0 && dong.every((d) => (sl[d.id] || 0) >= d.soLuongTinh);
        /* Có phòng VIP ở một đầu thì quản lý ca tách, hai bàn thường thì thu ngân phụ trách bàn (QT-BG-05, 13) */
        const trongDs = ban.filter((b) => b.trangThai === "Trống" && (n.khuVuc.loaiXep === "VIP" || b.khuVuc.loaiXep === "VIP") === (role === "quanly"));
        const tach = async () => {
          if (await lam(() => http.post(`/ban/${ma}/tach`, { banDich: dich, soKhach: khach, dong: chuyen.map((d) => ({ dongOrderId: d.id, soLuong: sl[d.id] })) }))) navigate(screenPath("F1.1.1"));
        };
        return (
          <div className="split-r">
            <The tieuDe="Chọn dòng hoặc một phần số lượng để chuyển" phu={`Order ${o.soOrder}, ${o.soKhach} khách, vào ${gio(o.thoiDiemMo)}`}>
              <Bang ds={dong} trong="Order chưa có món." lop={(d) => (sl[d.id] > 0 ? "sel" : "")} cot={[
                { t: "Món", b: 1, r: (d) => d.ten }, { t: "Trạng thái", r: (d) => <Tag>{d.trangThai}</Tag> }, { t: "SL ở " + ma, num: 1, r: (d) => d.soLuongTinh },
                { t: "Chuyển sang " + (dich || "bàn mới"), num: 1, r: (d) => <span className="stepper sm"><button type="button" aria-label={"Bớt " + d.ten} onClick={() => doi(d, -1)}>−</button><b>{sl[d.id] || 0}</b><button type="button" aria-label={"Thêm " + d.ten} onClick={() => doi(d, 1)}>+</button></span> },
                { t: "Còn lại", num: 1, r: (d) => d.soLuongTinh - (sl[d.id] || 0) },
              ]} />
              <p className={"mt-3 " + (hetDong ? "errmsg" : "hint")}>{hetDong ? "Phải còn ít nhất một dòng ở bàn nguồn. Muốn chuyển hết thì dùng Chuyển bàn." : "Phiếu bếp của dòng đã chuyển đổi sang số bàn mới. Hóa đơn tạm đã in bị hủy."}</p>
            </The>
            <The tieuDe="Bàn đích" chan={<><Link className="btn btn-text" to={screenPath("F1.1.1")}>Hủy</Link><span className="grow" /><Nut loai="primary" icon="split" disabled={busy || !dich || !chuyen.length || hetDong || !(khach > 0 && khach < o.soKhach)} onClick={tach}>Tách{dich ? " sang " + dich : ""}</Nut></>}>
              <div className="stack">
                <Truong nhan="Bàn Trống" bb><Chon gt={dich} onDoi={setDich} ds={trongDs.map((b) => [b.ma, `${b.ma}, ${b.soCho} chỗ, ${b.khuVuc.ten}${b.datTruoc ? `, có đặt ${gio(b.datTruoc.gioHen)}` : ""}`])} /></Truong>
                <Truong nhan="Số khách ở bàn đích" bb goi={`Ít hơn ${o.soKhach} khách của ${ma}`}><SoLuong gt={khach} onDoi={setKhach} /></Truong>
                <div className="divider" />
                <Kv ds={[["Chuyển", `${chuyen.length} dòng, ${chuyen.reduce((s, d) => s + sl[d.id], 0)} phần`], ["Tạm tính bàn mới", tien(tienChuyen)], ["Còn ở " + ma, tien(o.tamTinh - tienChuyen)]]} />
              </div>
            </The>
          </div>
        );
      }}</Tai>
    </Trang>
  );
}
