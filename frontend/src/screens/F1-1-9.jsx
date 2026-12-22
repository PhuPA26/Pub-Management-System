import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Chon, Chu, Dai, DanhSach, Nhac, Nut, SoLuong, Tag, Tai, The, Tien, Trang, Truong, useForm, useLam } from "../shell";
import { tien } from "../shell/tien";

export const meta = { screen: "F1.1.9", api: true };
const MOI = { id: "moi", ma: "", ten: "", noiDung: "", gia: null, datTruocToiThieuGio: 24, thoiGianChuanBiPhut: 60, dangDung: true, vatTu: [], hangMuc: [""] };

export default function ScreenF1_1_9() {
  const [chon, setChon] = useState(null);
  const q = useApi(async () => { const [goi, nl] = await Promise.all([http.get("/decor/goi"), http.get("/kho/nguyen-lieu", { soDong: 200 })]); return { goi, vatTu: nl.duLieu.filter((x) => x.loai === "Vật tư") }; }, []);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Gói decor và danh mục vật tư" tb={tb} ctx="Giá gói dùng để tính phí decor và tiền cọc trên phiếu đặt phòng VIP" acts={<Nut icon="plus" onClick={() => setChon("moi")}>Thêm gói</Nut>}>
      <Tai q={q}>{(d) => {
        const g = chon === "moi" ? MOI : d.goi.find((x) => x.id === chon) || d.goi[0];
        return (
          <div className="split">
            <DanhSach chon={g.id} onChon={setChon} ds={d.goi.map((x) => ({ k: x.id, t1: x.ten, tag: x.dangDung ? <span>{tien(x.gia)}</span> : <Tag>Ngừng dùng</Tag>, t2: `Đặt trước ${x.datTruocToiThieuGio} giờ, chuẩn bị ${x.thoiGianChuanBiPhut} phút` }))} />
            <Goi key={g.id} g={g} vatTu={d.vatTu} lam={lam} busy={busy} onXong={setChon} />
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Goi({ g, vatTu, lam, busy, onXong }) {
  const moi = g.id === "moi";
  const [f, dat] = useForm({ ma: g.ma, ten: g.ten, noiDung: g.noiDung || "", gia: g.gia, datTruocToiThieuGio: g.datTruocToiThieuGio, thoiGianChuanBiPhut: g.thoiGianChuanBiPhut, vatTu: g.vatTu.map((v) => ({ nguyenLieuId: v.nguyenLieuId, soLuongMoiLan: v.soLuongMoiLan })), hangMuc: g.hangMuc });
  const sua = (k, i, v) => dat(k)(f[k].map((x, j) => (j === i ? v : x)));
  const bo = (k, i) => dat(k)(f[k].filter((_, j) => j !== i));
  const luu = async () => {
    const d = { ...f, ten: f.ten.trim(), noiDung: f.noiDung.trim() || null, hangMuc: f.hangMuc.map((x) => x.trim()).filter(Boolean), vatTu: f.vatTu.filter((v) => v.nguyenLieuId && v.soLuongMoiLan > 0) };
    if (!moi) delete d.ma;
    const r = await lam(() => (moi ? http.post("/decor/goi", d) : http.patch(`/decor/goi/${g.id}`, d)), "Đã lưu gói " + d.ten);
    if (r && moi) onXong(r.id);
  };
  const du = f.ten.trim() && (!moi || f.ma.trim()) && f.gia != null && f.datTruocToiThieuGio != null && f.thoiGianChuanBiPhut > 0;
  return (
    <The tieuDe={moi ? "Gói decor mới" : "Gói " + g.ten} tag={!moi && <Tag>{g.dangDung ? "Đang dùng" : "Ngừng dùng"}</Tag>}
      chan={<>{!moi && <Nut loai="text" disabled={busy} onClick={() => lam(() => http.patch(`/decor/goi/${g.id}`, { dangDung: !g.dangDung }), g.dangDung ? "Đã ngừng dùng gói" : "Đã dùng lại gói")}>{g.dangDung ? "Ngừng dùng gói" : "Dùng lại gói"}</Nut>}<span className="grow" /><Nut loai="primary" disabled={busy || !du} onClick={luu}>Lưu gói decor</Nut></>}>
      {g.canhBao && g.canhBao.length > 0 && <div className="mb-4"><Nhac loai="warning" icon="alert-triangle">{g.canhBao.join(". ")}.</Nhac></div>}
      <div className="form-grid">
        {moi && <Truong nhan="Mã gói" bb c={3}><Chu gt={f.ma} onDoi={(v) => dat("ma")(v.toUpperCase())} placeholder="GD04" /></Truong>}
        <Truong nhan="Tên gói" bb c={3}><Chu gt={f.ten} onDoi={dat("ten")} /></Truong><Truong nhan="Giá gói (đ)" bb c={3}><Tien gt={f.gia} onDoi={dat("gia")} /></Truong>
        <Truong nhan="Đặt trước tối thiểu" bb c={3}><span className="row"><SoLuong gt={f.datTruocToiThieuGio} onDoi={dat("datTruocToiThieuGio")} /><span className="sm muted">giờ</span></span></Truong>
        <Truong nhan="Thời gian chuẩn bị" bb c={3}><span className="row"><SoLuong gt={f.thoiGianChuanBiPhut} onDoi={dat("thoiGianChuanBiPhut")} /><span className="sm muted">phút</span></span></Truong>
        <Truong nhan="Nội dung gói (hiện cho khách)" c={12}><Dai gt={f.noiDung} onDoi={dat("noiDung")} /></Truong>
      </div>
      <div className="grid g2 mt-6">
        <div>
          <div className="row between"><h4>Hạng mục cho việc decor</h4><Nut nho loai="text" onClick={() => dat("hangMuc")([...f.hangMuc, ""])}>+ Thêm</Nut></div>
          <div className="stack mt-2">{f.hangMuc.map((h, i) => <div className="row" key={i}><span className="muted sm" style={{ width: 20 }}>{i + 1}</span><Chu nho gt={h} aria-label={"Hạng mục " + (i + 1)} onDoi={(v) => sua("hangMuc", i, v)} /><Nut nho loai="text" onClick={() => bo("hangMuc", i)}>Bỏ</Nut></div>)}</div>
          <p className="hint mt-2">Phụ kiện thêm (ví dụ bóng số) tự thêm thành hạng mục riêng.</p>
        </div>
        <div>
          <div className="row between"><h4>Vật tư tiêu hao mỗi lần dùng</h4><Nut nho loai="text" onClick={() => dat("vatTu")([...f.vatTu, { nguyenLieuId: null, soLuongMoiLan: 1 }])}>+ Thêm</Nut></div>
          <div className="stack mt-2">{f.vatTu.map((v, i) => <div className="row" key={i}><Chon nho aria-label={"Vật tư " + (i + 1)} gt={v.nguyenLieuId} onDoi={(x) => sua("vatTu", i, { ...v, nguyenLieuId: x })} ds={vatTu.map((n) => [n.id, `${n.ten} (${n.dvtKho})`])} /><SoLuong rong={70} gt={v.soLuongMoiLan} onDoi={(x) => sua("vatTu", i, { ...v, soLuongMoiLan: x })} aria-label="Lượng" /><Nut nho loai="text" onClick={() => bo("vatTu", i)}>Bỏ</Nut></div>)}</div>
          <p className="hint mt-2">Bộ chữ dán, cổng bóng khung và khăn trải bàn là đồ dùng lại, không xuất kho.</p>
        </div>
      </div>
    </The>
  );
}
