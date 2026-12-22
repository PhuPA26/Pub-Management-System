import { useEffect, useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Chon, Chu, Cong, DanhSach, Hop, Icon, Nhac, Nut, SoLuong, Tabs, Tag, Tai, The, Tich, Tim, Trang, Truong, XacNhan, Bang, useForm, useLam } from "../shell";
import { ngay, ngayGio } from "../shell/tien";

export const meta = { screen: "F1.0.2", api: true };

const ICON_MAY = { "Thu ngân": "monitor", "Phục vụ": "tablet-smartphone", "Bếp": "chef-hat", "Quầy bar": "beer", Kho: "package", "Chấm công": "fingerprint" };
const maVai = (t) => t.vaiTro.map((v) => v.ma);
const boDau = (s) => String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/gi, "d").toLowerCase();
const khop = (t, k) => [t.tenDangNhap, t.nhanVien && t.nhanVien.hoTen, t.nhanVien && t.nhanVien.ma, t.loaiMay].some((x) => boDau(x).includes(boDau(k.trim())));

export default function ScreenF1_0_2() {
  const [tab, setTab] = useState("Cá nhân");
  const [chon, setChon] = useState(null);
  const [hop, setHop] = useState(null);
  const [tim, setTim] = useState("");
  const q = useApi(() => http.get("/quan-tri/tai-khoan", { soDong: 200 }), []);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Tài khoản và phân quyền" tb={tb} ctx="Mỗi người một tài khoản cá nhân; máy đặt tại quán dùng tài khoản máy"
      acts={tab === "Máy" ? <Nut icon="monitor-smartphone" onClick={() => setHop("thiet-bi")}>Thêm máy</Nut> : <Nut icon="user-plus" onClick={() => setHop("tao")}>Tạo tài khoản cá nhân</Nut>}
      toolbar={q.data && <><Tim gt={tim} onDoi={setTim} goiY="Tìm tên, tên đăng nhập" /><Tabs gt={tab} onDoi={(k) => { setTab(k); setChon(null); }} ds={["Cá nhân", "Máy"].map((l) => [l, l === "Máy" ? "Máy của quán" : "Tài khoản cá nhân", q.data.duLieu.filter((t) => t.loai === l).length])} /></>}>
      <Tai q={q}>{(d) => {
        const ds = d.duLieu.filter((t) => t.loai === tab && khop(t, tim));
        const t = ds.find((x) => x.id === chon) || ds[0];
        return (
          <div className="split">
            <DanhSach tieuDe={tab === "Máy" ? "Máy đặt tại quán" : "Tài khoản cá nhân"} trong="Không có tài khoản nào khớp." chon={t && t.id} onChon={setChon} ds={ds.map((x) => ({
              k: x.id,
              t1: tab === "Máy" ? <span><Icon name={ICON_MAY[x.loaiMay]} className="ic-sm" /> Máy {x.loaiMay.toLowerCase()}</span> : x.nhanVien.hoTen,
              t2: tab === "Máy" ? `${x.tenDangNhap}, ${x.thietBi.filter((m) => m.dangDung).length} thiết bị` : `${x.tenDangNhap}, ${x.nhanVien.viTri}`,
              tag: x.trangThai === "Hoạt động" ? (tab === "Máy" ? null : <span className="cap muted">{x.vaiTro.map((v) => v.ten).join(", ")}</span>) : <Tag>{x.trangThai}</Tag>,
            }))} />
            {t && (tab === "Máy" ? <May key={t.id} t={t} lam={lam} busy={busy} setHop={setHop} /> : <CaNhan key={t.id} t={t} vaiTro={d.vaiTro} lam={lam} busy={busy} setHop={setHop} />)}
            {hop === "tao" && <TaoTaiKhoan d={d} lam={lam} busy={busy} onDong={() => setHop(null)} onXong={setChon} />}
            {hop === "thiet-bi" && <ThemThietBi may={d.duLieu.filter((x) => x.loai === "Máy")} dau={t} lam={lam} busy={busy} onDong={() => setHop(null)} />}
            {hop === "dat-lai" && <DatLai t={t} lam={lam} busy={busy} onDong={() => setHop(null)} />}
            {hop === "khoa" && <XacNhan tieuDe={"Khóa tài khoản " + t.tenDangNhap} moTa="Tài khoản bị khóa không đăng nhập được, phiên đang mở bị ngắt. Dữ liệu cũ giữ nguyên." lyDo nut="Khóa" nguyHiem busy={busy} onDong={() => setHop(null)}
              onOk={(lyDo) => lam(() => http.post(`/quan-tri/tai-khoan/${t.id}/khoa`, { lyDo }), "Đã khóa " + t.tenDangNhap)} />}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function NutKhoa({ t, lam, busy, setHop }) {
  return t.trangThai === "Hoạt động"
    ? <Nut icon="lock" loai="danger-o" onClick={() => setHop("khoa")}>Khóa {t.loai === "Máy" ? "máy" : "tài khoản"}</Nut>
    : <Nut icon="lock-open" disabled={busy} onClick={() => lam(() => http.post(`/quan-tri/tai-khoan/${t.id}/mo-khoa`), "Đã mở khóa " + t.tenDangNhap)}>Mở khóa</Nut>;
}

function CaNhan({ t, vaiTro, lam, busy, setHop }) {
  const [vai, setVai] = useState(maVai(t));
  const [bt, setBt] = useState(t.quyenBepTruong);
  const doi = vai.slice().sort().join() !== maVai(t).sort().join() || bt !== t.quyenBepTruong;
  return (
    <The tieuDe={t.nhanVien.hoTen} phu={`Hồ sơ ${t.nhanVien.ma}, ${t.nhanVien.viTri}, ${t.nhanVien.trangThai}`} tag={<Tag>{t.trangThai}</Tag>}
      chan={<>
        <NutKhoa t={t} lam={lam} busy={busy} setHop={setHop} />
        <Nut icon="key-round" onClick={() => setHop("dat-lai")}>Đặt lại mật khẩu, PIN</Nut>
        <span className="grow" />
        <Nut loai="primary" disabled={busy || !doi || !vai.length} onClick={() => lam(() => http.put(`/quan-tri/tai-khoan/${t.id}/vai-tro`, { vaiTro: vai, quyenBepTruong: bt }), "Đã lưu vai trò của " + t.nhanVien.hoTen)}>Lưu vai trò</Nut>
      </>}>
      <dl className="kv">
        <dt>Tên đăng nhập</dt><dd>{t.tenDangNhap}</dd>
        <dt>Mã PIN trực máy</dt><dd>{t.daDatPin ? "Đã đặt" : "Chưa đặt"}</dd>
        <dt>Đăng nhập gần nhất</dt><dd>{t.lanDangNhapCuoi ? ngayGio(t.lanDangNhapCuoi) : "Chưa đăng nhập"}</dd>
      </dl>
      <div className="fs mt-6"><div className="fs-t">Vai trò</div></div>
      <div className="checklist">
        {vaiTro.map((v) => {
          const cap = t.vaiTro.find((x) => x.ma === v.ma);
          return (
            <div className="ci" key={v.ma}>
              <Tich gt={vai.includes(v.ma)} onDoi={(b) => { setVai((x) => (b ? [...x, v.ma] : x.filter((m) => m !== v.ma))); if (v.ma === "BEP_BAR" && !b) setBt(false); }}><b>{v.ten}</b>, {v.heThongCon}</Tich>
              <span className="grow" />
              <span className="cap muted">{cap ? "cấp " + ngay(cap.ngayCap) : ""}{v.gioiHanCa ? ", chỉ trong ca" : ""}</span>
            </div>
          );
        })}
        <div className="ci"><Tich gt={bt} disabled={!vai.includes("BEP_BAR")} onDoi={setBt}>Quyền bếp trưởng (đề xuất định mức, thời gian chuẩn)</Tich></div>
      </div>
      <p className="hint mt-3">Chức năng của máy dùng chung đi theo loại máy và vị trí của người đang trực, không cấp ở đây.</p>
    </The>
  );
}

function May({ t, lam, busy, setHop }) {
  const vt = useApi(() => http.get("/nhan-vien/vi-tri"), []);
  const khongKhoa = ["Bếp", "Quầy bar"].includes(t.loaiMay), khongTruc = t.loaiMay === "Chấm công";
  const [f, dat] = useForm({ phutTuKhoa: t.phutTuKhoa, cachDoiNguoiTruc: t.cachDoiNguoiTruc, viTri: (t.viTriNhanMay || []).map((v) => v.id) });
  const luu = () => lam(() => http.patch(`/quan-tri/tai-khoan-may/${t.id}`, {
    ...(khongKhoa || khongTruc ? {} : { phutTuKhoa: f.phutTuKhoa }),
    ...(khongTruc ? {} : { cachDoiNguoiTruc: f.cachDoiNguoiTruc, viTriNhanMay: f.viTri }),
  }), "Đã lưu máy " + t.tenDangNhap);
  return (
    <The tieuDe={"Máy " + t.loaiMay.toLowerCase()} phu={`Tài khoản máy ${t.tenDangNhap}, dùng chung trong ca`} tag={<Tag>{t.trangThai}</Tag>}
      chan={<>
        <NutKhoa t={t} lam={lam} busy={busy} setHop={setHop} />
        <Nut icon="key-round" onClick={() => setHop("dat-lai")}>Đặt lại mật khẩu máy</Nut>
        <span className="grow" />
        {!khongTruc && <Nut loai="primary" disabled={busy || !f.viTri.length} onClick={luu}>Lưu</Nut>}
      </>}>
      <div className="fs"><div className="fs-t">Thiết bị được đăng nhập</div></div>
      <Bang gon ds={t.thietBi} trong="Chưa gắn thiết bị nào." cot={[
        { t: "Mã", b: 1, r: (x) => x.ma },
        { t: "Tên thiết bị", r: (x) => x.ten },
        { t: "Mã định danh", r: (x) => x.maDinhDanh },
        { t: "Được dùng", r: (x) => <Cong nhan={"Dùng " + x.ma} gt={x.dangDung} disabled={busy} onDoi={(v) => lam(() => http.patch(`/quan-tri/thiet-bi/${x.id}`, { dangDung: v }), v ? `Đã cho ${x.ten} đăng nhập` : `Đã gỡ ${x.ten}`)} /> },
      ]} />
      <p className="hint mt-2">Tài khoản máy chỉ đăng nhập được trên thiết bị đã gắn ở đây. Lần đầu mở máy phải nhập mã định danh.</p>
      {!khongTruc && (
        <>
          <div className="fs mt-6"><div className="fs-t">Người được trực máy</div></div>
          <div className="row wrap" style={{ gap: 12 }}>
            {(vt.data || []).map((v) => <Tich key={v.id} gt={f.viTri.includes(v.id)} onDoi={(b) => dat("viTri")(b ? [...f.viTri, v.id] : f.viTri.filter((x) => x !== v.id))}>{v.ten}</Tich>)}
          </div>
          <div className="form-grid mt-4">
            <Truong nhan="Khi đổi người trực" c={6}><Chon gt={f.cachDoiNguoiTruc} onDoi={dat("cachDoiNguoiTruc")} ds={[["PIN cá nhân", "Nhập mã PIN cá nhân"], ["Mật khẩu cá nhân", "Nhập mật khẩu cá nhân"]]} /></Truong>
            {!khongKhoa && <Truong nhan="Tự khóa màn hình khi không thao tác" c={6}><span className="row"><SoLuong gt={f.phutTuKhoa} onDoi={dat("phutTuKhoa")} /><span className="sm muted">phút</span></span></Truong>}
          </div>
        </>
      )}
      {khongTruc && <div className="mt-4"><Nhac>Máy chấm công không có người trực; nhân viên chấm bằng tài khoản cá nhân.</Nhac></div>}
    </The>
  );
}

function TaoTaiKhoan({ d, lam, busy, onDong, onXong }) {
  const nv = useApi(() => http.get("/nhan-vien/ho-so", { soDong: 200 }), []);
  const [f, dat] = useForm({ nhanVienId: null, tenDangNhap: "", matKhauTam: "", maPinTam: "", vaiTro: [], quyenBepTruong: false });
  const chuaCo = (nv.data ? nv.data.duLieu : []).filter((n) => !n.taiKhoan && n.trangThai !== "Đã nghỉ");
  return (
    <Hop tieuDe="Tạo tài khoản cá nhân" nut="Tạo tài khoản" busy={busy} onDong={onDong} khoa={!f.nhanVienId || f.matKhauTam.length < 8 || !f.vaiTro.length}
      onOk={async () => {
        const r = await lam(() => http.post("/quan-tri/tai-khoan", { ...f, tenDangNhap: f.tenDangNhap.trim() || null, maPinTam: f.maPinTam || null }), (x) => "Đã tạo tài khoản " + x.tenDangNhap);
        if (r) onXong(r.id);
        return r;
      }}>
      <Truong nhan="Nhân viên" bb goi={nv.data && !chuaCo.length ? "Mọi nhân viên đang làm đã có tài khoản. Thêm hồ sơ ở màn Hồ sơ nhân viên trước." : null}>
        <Chon gt={f.nhanVienId} onDoi={dat("nhanVienId")} ds={chuaCo.map((n) => [n.id, `${n.ma}, ${n.hoTen}, ${n.viTri.ten}`])} /></Truong>
      <Truong nhan="Tên đăng nhập" goi="Để trống thì lấy mã nhân viên"><Chu gt={f.tenDangNhap} onDoi={dat("tenDangNhap")} autoComplete="off" /></Truong>
      <div className="form-grid">
        <Truong nhan="Mật khẩu tạm" bb c={6} goi="Ít nhất 8 ký tự"><Chu type="password" autoComplete="new-password" gt={f.matKhauTam} onDoi={dat("matKhauTam")} /></Truong>
        <Truong nhan="Mã PIN tạm" c={6} goi="4–6 chữ số"><Chu type="password" autoComplete="new-password" inputMode="numeric" maxLength={6} gt={f.maPinTam} onDoi={(v) => dat("maPinTam")(v.replace(/\D/g, ""))} /></Truong>
      </div>
      <Truong nhan="Vai trò" bb>{d.vaiTro.map((v) => <Tich key={v.ma} gt={f.vaiTro.includes(v.ma)} onDoi={(b) => dat("vaiTro")(b ? [...f.vaiTro, v.ma] : f.vaiTro.filter((x) => x !== v.ma))}>{v.ten}</Tich>)}</Truong>
      {f.vaiTro.includes("BEP_BAR") && <Tich gt={f.quyenBepTruong} onDoi={dat("quyenBepTruong")}>Quyền bếp trưởng</Tich>}
    </Hop>
  );
}

function ThemThietBi({ may, dau, lam, busy, onDong }) {
  const [f, dat] = useForm({ ma: "", ten: "", maDinhDanh: "", taiKhoanId: dau && dau.loai === "Máy" ? dau.id : null });
  return (
    <Hop tieuDe="Gắn thêm máy" nut="Gắn máy" busy={busy} onDong={onDong} khoa={!f.ma.trim() || !f.ten.trim() || !f.maDinhDanh.trim() || !f.taiKhoanId}
      onOk={() => lam(() => http.post("/quan-tri/thiet-bi", f), "Đã gắn " + f.ten)}>
      <Truong nhan="Loại máy" bb><Chon gt={f.taiKhoanId} onDoi={dat("taiKhoanId")} ds={may.map((m) => [m.id, "Máy " + m.loaiMay.toLowerCase()])} /></Truong>
      <div className="form-grid">
        <Truong nhan="Mã thiết bị" bb c={4}><Chu gt={f.ma} onDoi={dat("ma")} placeholder="TB12" /></Truong>
        <Truong nhan="Tên, vị trí đặt" bb c={8}><Chu gt={f.ten} onDoi={dat("ten")} placeholder="Máy POS quầy 2" /></Truong>
      </div>
      <Truong nhan="Mã định danh" bb goi="Nhập đúng mã này ở lần mở máy đầu tiên trên thiết bị"><Chu gt={f.maDinhDanh} onDoi={dat("maDinhDanh")} placeholder="DEV-POS-02" /></Truong>
    </Hop>
  );
}

function DatLai({ t, lam, busy, onDong }) {
  const [f, dat] = useForm({ mk: "", pin: "" });
  return (
    <Hop tieuDe={"Đặt lại cho " + t.tenDangNhap} nut="Đặt lại" busy={busy} onDong={onDong} khoa={!f.mk && !f.pin}
      onOk={() => lam(() => http.post(`/quan-tri/tai-khoan/${t.id}/dat-lai`, { matKhauMoi: f.mk || null, maPinMoi: f.pin || null }), "Đã đặt lại cho " + t.tenDangNhap)}>
      <Truong nhan="Mật khẩu mới" goi="Ít nhất 8 ký tự; để trống nếu không đổi"><Chu type="password" autoComplete="new-password" gt={f.mk} onDoi={dat("mk")} /></Truong>
      {t.loai !== "Máy" && <Truong nhan="Mã PIN mới" goi="4–6 chữ số; để trống nếu không đổi"><Chu type="password" autoComplete="new-password" inputMode="numeric" maxLength={6} gt={f.pin} onDoi={(v) => dat("pin")(v.replace(/\D/g, ""))} /></Truong>}
    </Hop>
  );
}
