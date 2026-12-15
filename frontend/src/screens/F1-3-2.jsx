import { useState } from "react";
import { Link } from "react-router-dom";
import { Icon, useScreen } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-3-2.html.
   Màn có hai phần theo tài khoản đang dùng (QT-NV-01):
   - chủ quán, quản lý ca: danh mục món; chủ quán duyệt hoặc từ chối đề xuất thời gian chuẩn ngay trên form
   - bếp trưởng (tài khoản cá nhân): xem món, gửi hoặc rút đề xuất thời gian chuẩn, không sửa trực tiếp
   Đề xuất ứng với bảng de_xuat_thoi_gian_chuan (thiết kế CSDL 3.3, 7.19). */
export const meta = { screen: "F1.3.2", day: "Chủ nhật 15/11/2026", time: "11:30" };

const MON = [
  { ma: "M012", ten: "Nem chua rán", gia: "65.000", nhom: "Mồi nhậu", tram: "Bếp nóng", phut: 10 },
  { ma: "M015", ten: "Ngô chiên bơ", gia: "50.000", nhom: "Mồi nhậu", tram: "Bếp nóng", phut: 8 },
  { ma: "M021", ten: "Gà rang muối (nửa con)", gia: "180.000", nhom: "Mồi nhậu", tram: "Bếp nóng", phut: 20 },
  { ma: "M030", ten: "Ba chỉ nướng", gia: "120.000", nhom: "Nướng", tram: "Bếp nướng", phut: 14 },
  { ma: "M034", ten: "Mực nướng sa tế", gia: "150.000", nhom: "Nướng", tram: "Bếp nướng", phut: 8 },
  { ma: "M041", ten: "Lẩu thái hải sản", gia: "280.000", nhom: "Lẩu", tram: "Bếp nóng", phut: 12 },
  { ma: "D001", ten: "Bia Hà Nội chai 450 ml", gia: "18.000", nhom: "Bia & đồ uống", tram: "bar", phut: 3 },
];
const CHON = "M021";

/* Đề xuất đang chờ duyệt của món đang chọn (dữ liệu mẫu khớp db/seed.sql) */
const DE_XUAT_MAU = {
  tu: 20, den: 22, luc: "14/11 23:10", nguoi: "Hoàng Văn Bình",
  lyDo: "Giờ cao điểm 14/11 trễ 6 lần (19:30–20:30); rang mẻ đầy chảo cần thêm 2 phút.",
};

export default function ScreenF1_3_2() {
  const { role, time } = useScreen();
  const [phut, setPhut] = useState(20);            // mon.thoi_gian_chuan_phut của món đang chọn
  const [deXuat, setDeXuat] = useState(DE_XUAT_MAU); // null: không có đề xuất chờ duyệt
  const [ketQua, setKetQua] = useState(null);      // kết quả lần xử lý gần nhất để hiện thông báo

  const props = { phut, setPhut, deXuat, setDeXuat, ketQua, setKetQua, time };
  return role === "beptruong" ? <BepTruong {...props} /> : <QuanLy {...props} chuQuan={role === "chuquan"} />;
}

function DanhSachMon({ phut, choDuyet, hienGia }) {
  return (
    <div className="list">
      {MON.map((m) => (
        <div key={m.ma} className={"li" + (m.ma === CHON ? " on" : "")}>
          <div className="t1">
            {m.ma} {m.ten}{" "}
            {hienGia && <span className="sm">{m.gia} đ</span>}
            {m.ma === CHON && choDuyet && <span className="tag s-warning">Chờ duyệt</span>}
          </div>
          <div className="t2">
            {m.nhom} · {m.tram} · {m.ma === CHON ? phut : m.phut} phút
          </div>
        </div>
      ))}
    </div>
  );
}

/* ---------- Chủ quán và quản lý ca ---------- */
function QuanLy({ chuQuan, phut, setPhut, deXuat, setDeXuat, ketQua, setKetQua, time }) {
  const duyet = () => {
    setPhut(deXuat.den);
    setKetQua({ loai: "duyet", tu: deXuat.tu, den: deXuat.den });
    setDeXuat(null);
  };
  const tuChoi = () => {
    setKetQua({ loai: "tuchoi", den: deXuat.den });
    setDeXuat(null);
  };

  return (
    <>
      <header className="ph">
        <div>
          <h1>Món</h1>
          <p className="ctx">113 món · 110 đang kinh doanh (80 món ăn, 30 đồ uống), 3 ngừng · giá bán sửa qua phiếu ban hành giá</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="plus" />
            Thêm món
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="search">
          <Icon name="search" />
          <input className="input" placeholder="Tìm tên hoặc mã món" />
        </div>
        <div className="chips">
          <span className="chip on">Tất cả</span>
          <span className="chip">
            Đề xuất thời gian chuẩn <span className="n">{deXuat ? 1 : 0}</span>
          </span>
          <span className="chip">Bia &amp; đồ uống</span>
          <span className="chip">Mồi nhậu</span>
          <span className="chip">Nướng</span>
          <span className="chip">Lẩu</span>
          <span className="chip">
            Ngừng kinh doanh <span className="n">3</span>
          </span>
        </div>
      </div>
      <div className="content">
        <div className="split">
          <DanhSachMon phut={phut} choDuyet={!!deXuat} hienGia />
          <div className="card">
            <div className="card-h">
              <div>
                <h2>Gà rang muối (nửa con)</h2>
                <div className="muted sm">M021 · tạo 05/01/2025</div>
              </div>
              <span className="tag s-success nodot">Đang kinh doanh</span>
            </div>
            <div className="card-b">
              {deXuat && (
                <div className="banner b-info">
                  <Icon name="chef-hat" />
                  <div className="grow">
                    <b>Bếp trưởng {deXuat.nguoi} đề xuất</b> thời gian chuẩn {deXuat.den} phút (hiện {deXuat.tu} phút),
                    gửi {deXuat.luc}. Lý do: {deXuat.lyDo}
                    {!chuQuan && <div className="cap mt-2">Chỉ chủ quán duyệt hoặc từ chối đề xuất này.</div>}
                  </div>
                  {chuQuan && (
                    <>
                      <button className="btn btn-secondary btn-sm" onClick={duyet}>
                        <Icon name="check" />
                        Duyệt {deXuat.den} phút
                      </button>
                      <button className="btn btn-text btn-sm" onClick={tuChoi}>
                        Từ chối
                      </button>
                    </>
                  )}
                </div>
              )}
              {ketQua && ketQua.loai === "duyet" && (
                <div className="banner b-success">
                  <Icon name="check" />
                  <div className="grow">
                    <b>Đã duyệt lúc {time}:</b> thời gian chuẩn {ketQua.tu} → {ketQua.den} phút. Order gửi từ giờ dùng hạn
                    ra món mới; các dòng đã gửi giữ hạn cũ.
                  </div>
                </div>
              )}
              {ketQua && ketQua.loai === "tuchoi" && (
                <div className="banner">
                  <Icon name="x" />
                  <div className="grow">
                    <b>Đã từ chối</b> đề xuất {ketQua.den} phút. Bếp trưởng thấy kết quả trên tài khoản của mình; món giữ{" "}
                    {phut} phút.
                  </div>
                </div>
              )}
              <div className="form-grid mt-4">
                <div className="field c6">
                  <label>
                    Tên món <span className="req">*</span>
                  </label>
                  <input className="input" defaultValue="Gà rang muối (nửa con)" />
                </div>
                <div className="field c3">
                  <label>
                    Mã món <span className="req">*</span>
                  </label>
                  <input className="input" defaultValue="M021" />
                </div>
                <div className="field c3">
                  <label>
                    Nhóm món <span className="req">*</span>
                  </label>
                  <div className="select">Mồi nhậu</div>
                </div>
                <div className="field c3">
                  <label>
                    Đơn vị bán <span className="req">*</span>
                  </label>
                  <div className="select">Đĩa</div>
                </div>
                <div className="field c3">
                  <label>
                    Trạm chế biến <span className="req">*</span>
                  </label>
                  <div className="select">Bếp nóng</div>
                </div>
                <div className="field c3">
                  <label>
                    Thời gian chuẩn <span className="req">*</span>
                  </label>
                  <div className="row">
                    <div className="input num">{phut}</div>
                    <span className="sm muted">phút</span>
                  </div>
                  <span className="hint">Hạn ra món = giờ gọi + thời gian chuẩn.</span>
                </div>
                <div className="field c3">
                  <label>Giá bán hiện hành</label>
                  <input className="input num" style={{ background: "var(--bg)" }} defaultValue="180.000 đ" />
                  <Link className="cap" to="/man-hinh/F1-3-3">
                    Đổi giá qua phiếu ban hành giá →
                  </Link>
                </div>
                <div className="field c12">
                  <label>
                    Mô tả cho khách <span className="opt">(không bắt buộc)</span>
                  </label>
                  <textarea className="textarea" defaultValue="Gà ta chặt miếng, rang muối hạt và lá chanh, giòn da, chấm muối tiêu chanh." />
                </div>
                <div className="field c4">
                  <label>Ảnh món</label>
                  <div className="row">
                    <span className="thumb">
                      <Icon name="image" />
                    </span>
                    <button className="btn btn-text btn-sm">Đổi ảnh</button>
                  </div>
                </div>
                <div className="field c4">
                  <label>Ngừng kinh doanh</label>
                  <div className="row">
                    <span className="toggle" />
                    <span className="sm muted">Ẩn khỏi thực đơn, không xóa</span>
                  </div>
                </div>
                <div className="field c4">
                  <label>Ẩn khỏi Bán chạy</label>
                  {chuQuan ? (
                    <div className="row">
                      <span className="toggle" />
                      <span className="sm muted">Chỉ chủ quán</span>
                    </div>
                  ) : (
                    <div className="row sm muted">
                      <Icon name="lock" />
                      Đang hiện · chỉ chủ quán bật/tắt
                    </div>
                  )}
                </div>
              </div>
              <p className="hint mt-3">
                Định mức nguyên liệu của món sửa ở màn <Link to="/man-hinh/F1-3-4">Định mức món</Link> (bếp trưởng lập,
                chủ quán duyệt). Bếp trưởng không sửa trực tiếp thời gian chuẩn mà gửi đề xuất từ tài khoản của mình.
              </p>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Hủy thay đổi</button>
              <button className="btn btn-primary">Lưu món</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

/* ---------- Bếp trưởng ---------- */
function BepTruong({ phut, deXuat, setDeXuat, ketQua, setKetQua, time }) {
  const [soPhut, setSoPhut] = useState(String(phut + 2));
  const [lyDo, setLyDo] = useState("");
  const [loi, setLoi] = useState("");
  /* Đánh dấu ô bị lỗi (UI-11) */
  const loiPhut = !!loi && !loi.startsWith("Ghi lý do");
  const loiLyDo = !!loi && loi.startsWith("Ghi lý do");

  const gui = () => {
    const n = parseInt(soPhut, 10);
    if (!n || n <= 0) return setLoi("Nhập số phút lớn hơn 0.");
    if (n === phut) return setLoi("Số phút đề xuất phải khác thời gian chuẩn hiện tại.");
    if (!lyDo.trim()) return setLoi("Ghi lý do để chủ quán có căn cứ duyệt.");
    setLoi("");
    setKetQua(null);
    setDeXuat({ tu: phut, den: n, luc: "15/11 " + time, nguoi: "Hoàng Văn Bình", lyDo: lyDo.trim() });
  };
  const rutLai = () => {
    setKetQua({ loai: "rut", den: deXuat.den });
    setDeXuat(null);
  };

  return (
    <>
      <header className="ph">
        <div>
          <h1>Món</h1>
          <p className="ctx">Xem món của bếp và đề xuất thời gian chế biến chuẩn · chủ quán duyệt</p>
        </div>
      </header>
      <div className="toolbar">
        <div className="search">
          <Icon name="search" />
          <input className="input" placeholder="Tìm tên hoặc mã món" />
        </div>
        <div className="chips">
          <span className="chip on">Tất cả</span>
          <span className="chip">
            Đề xuất đang chờ <span className="n">{deXuat ? 1 : 0}</span>
          </span>
          <span className="chip">Bếp</span>
          <span className="chip">Bếp nướng</span>
          <span className="chip">Bar</span>
        </div>
      </div>
      <div className="content">
        <div className="split">
          <DanhSachMon phut={phut} choDuyet={!!deXuat} />
          <div className="card">
            <div className="card-h">
              <div>
                <h2>Gà rang muối (nửa con)</h2>
                <div className="muted sm">M021 · Mồi nhậu · đĩa · trạm bếp</div>
              </div>
              <span className="tag s-success nodot">Đang kinh doanh</span>
            </div>
            <div className="card-b">
              <dl className="kv">
                <dt>Thời gian chuẩn hiện hành</dt>
                <dd>{phut} phút</dd>
                <dt>Thời gian ra món 14/11</dt>
                <dd>
                  Trung bình 21,5 phút · trễ hạn 6/14 dòng, dồn vào 19:30–20:30{" "}
                  <Link className="cap" to="/man-hinh/F1-7-5">
                    Xem báo cáo →
                  </Link>
                </dd>
                <dt>Lần đổi gần nhất</dt>
                <dd>10/09/2026 · 18 → 20 phút · chủ quán duyệt</dd>
              </dl>

              <h3 className="mt-6">Đề xuất thời gian chuẩn</h3>
              {deXuat ? (
                <div className="banner b-warning mt-2">
                  <Icon name="hourglass" />
                  <div className="grow">
                    <b>Chờ chủ quán duyệt:</b> {deXuat.tu} → {deXuat.den} phút, gửi {deXuat.luc}.
                    <div className="mt-2">Lý do: {deXuat.lyDo}</div>
                  </div>
                  <button className="btn btn-text btn-sm" onClick={rutLai}>
                    <Icon name="undo-2" />
                    Rút lại đề xuất
                  </button>
                </div>
              ) : (
                <>
                  {ketQua && ketQua.loai === "rut" && (
                    <div className="banner mt-2">
                      <Icon name="undo-2" />
                      <div className="grow">Đã rút đề xuất {ketQua.den} phút. Món giữ {phut} phút.</div>
                    </div>
                  )}
                  {ketQua && ketQua.loai === "duyet" && (
                    <div className="banner b-success mt-2">
                      <Icon name="check" />
                      <div className="grow">
                        Chủ quán đã duyệt: thời gian chuẩn {ketQua.tu} → {ketQua.den} phút.
                      </div>
                    </div>
                  )}
                  {ketQua && ketQua.loai === "tuchoi" && (
                    <div className="banner b-danger mt-2">
                      <Icon name="x" />
                      <div className="grow">Chủ quán đã từ chối đề xuất {ketQua.den} phút.</div>
                    </div>
                  )}
                  <div className="form-grid mt-3">
                    <div className="field c4">
                      <label htmlFor="so-phut">
                        Số phút đề xuất <span className="req">*</span>
                      </label>
                      <div className="row">
                        <input
                          id="so-phut"
                          className={"input num" + (loiPhut ? " err" : "")}
                          inputMode="numeric"
                          value={soPhut}
                          onChange={(e) => setSoPhut(e.target.value.replace(/\D/g, ""))}
                        />
                        <span className="sm muted">phút</span>
                      </div>
                      <span className="hint">Hiện {phut} phút.</span>
                    </div>
                    <div className="field c8">
                      <label htmlFor="ly-do">
                        Lý do <span className="req">*</span>
                      </label>
                      <textarea
                        id="ly-do"
                        className={"textarea" + (loiLyDo ? " err" : "")}
                        placeholder="Căn cứ đề xuất, ví dụ số dòng trễ hạn trên báo cáo thời gian ra món"
                        value={lyDo}
                        onChange={(e) => setLyDo(e.target.value)}
                      />
                    </div>
                  </div>
                  {loi && <p className="errmsg mt-2" role="alert"><Icon name="alert-circle" />{loi}</p>}
                </>
              )}
              <p className="hint mt-3">
                Thời gian chuẩn dùng tính hạn ra món và số món trễ (QT-BG-09, QT-BC-05), nên bếp trưởng chỉ đề xuất; số
                mới có hiệu lực khi chủ quán duyệt. Giá bán không hiện ở đây.
              </p>
            </div>
            {!deXuat && (
              <div className="card-f">
                <button className="btn btn-primary" onClick={gui}>
                  <Icon name="send" />
                  Gửi chủ quán duyệt
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </>
  );
}
