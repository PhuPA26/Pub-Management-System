import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, CtxLine, Dai, Nut, Seg, Tag, Tai, The, Trang, Truong, useLam } from "../shell";
import { gio } from "../shell/tien";

export const meta = { screen: "F1.6.3", api: true };

export default function ScreenF1_6_3() {
  const [chon, setChon] = useState(null);
  const q = useApi(async () => { const [ca, khu] = await Promise.all([http.get("/nhan-vien/dieu-chuyen/ca-hien-tai"), http.get("/khu-vuc")]); return { ...ca, khu }; }, [], 60);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Điều chuyển vai và khu vực trong ca" tb={tb} ctx={<CtxLine extra="Chỉ ca đang diễn ra" />}>
      <Tai q={q}>{(d) => {
        const n = d.nhanVien.find((x) => x.phanCaId === chon);
        return (
          <div className="split-r">
            <div className="stack-lg">
              <Bang khoa="phanCaId" chon={chon} onChon={(x) => setChon(x.phanCaId)} ds={d.nhanVien} trong="Không có ca nào đang diễn ra." cot={[
                { t: "Nhân viên", b: 1, r: (x) => <>{x.hoTen}{x.hinhThuc !== "Chính thức" && <span className="sub">{x.hinhThuc.toLowerCase()}</span>}</> }, { t: "Vị trí", r: (x) => x.viTri },
                { t: "Vai trong ca, khu vực", r: (x) => (x.vaiHienTai ? <Tag mau="s-brand nodot">{x.vaiHienTai}</Tag> : x.khuVucHienTai ? x.khuVucHienTai.ten : "—") }, { t: "Từ", r: (x) => x.tu }, { t: "", num: 1, r: () => <Nut nho loai="text">Điều chuyển</Nut> },
              ]} />
              <The tieuDe="Đã điều chuyển trong ca"><Bang gon khoa={(x, i) => i} ds={d.daDieuChuyen} trong="Chưa có điều chuyển nào trong ca." cot={[{ t: "Lúc", r: (x) => gio(x.thoiDiem) }, { t: "Nhân viên", b: 1, r: (x) => x.hoTen }, { t: "Từ → sang", r: (x) => `${x.vaiCu || x.khuVucCu || "—"} → ${x.vaiMoi || x.khuVucMoi}` }, { t: "Lý do", sm: 1, r: (x) => x.lyDo }, { t: "Người duyệt", sm: 1, r: (x) => x.nguoi.hoTen }]} /></The>
            </div>
            {n ? <Doi key={n.phanCaId + (n.vaiHienTai || "") + (n.khuVucHienTai ? n.khuVucHienTai.id : "")} n={n} khu={d.khu} lam={lam} busy={busy} onDong={() => setChon(null)} /> : <div className="card"><div className="card-b muted">Bấm một nhân viên để điều chuyển.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Doi({ n, khu, lam, busy, onDong }) {
  const tn = !!n.vaiHienTai;
  const [moi, setMoi] = useState(null);
  const [lyDo, setLyDo] = useState("");
  const ds = tn ? ["Phụ trách bàn", "Thanh toán", "Cả hai"].filter((v) => v !== n.vaiHienTai).map((v) => [v, v]) : khu.filter((k) => !n.khuVucHienTai || k.id !== n.khuVucHienTai.id).map((k) => [k.id, k.ten]);
  return (
    <The tieuDe={`${n.hoTen}, ${n.viTri.toLowerCase()}`} lop="card-b stack" chan={<><Nut loai="text" onClick={onDong}>Hủy</Nut><span className="grow" /><Nut loai="primary" disabled={busy || !moi || !lyDo.trim()} onClick={async () => { if (await lam(() => http.post("/nhan-vien/dieu-chuyen", { phanCaId: n.phanCaId, [tn ? "vaiMoi" : "khuVucMoiId"]: moi, lyDo: lyDo.trim() }), (r) => [`Đã điều chuyển ${n.hoTen}`, ...r.canhBao].join(". "))) onDong(); }}>Lưu điều chuyển</Nut></>}>
      <Truong nhan={tn ? "Vai hiện tại" : "Khu vực hiện tại"}><b>{tn ? n.vaiHienTai : n.khuVucHienTai ? n.khuVucHienTai.ten : "Chưa có"}</b></Truong>
      <Truong nhan={tn ? "Vai mới" : "Khu vực mới"} bb><Seg gt={moi} onDoi={setMoi} ds={ds} /></Truong>
      <Truong nhan="Lý do" bb><Dai gt={lyDo} onDoi={setLyDo} /></Truong>
      <p className="hint">{tn ? "Có hiệu lực ngay. Mỗi ca chỉ một người phụ trách bàn: muốn đổi chéo thì chuyển người đang phụ trách bàn trước." : "Có hiệu lực ngay: ứng dụng của nhân viên chỉ nhận thông báo của khu mới."}</p>
    </The>
  );
}
