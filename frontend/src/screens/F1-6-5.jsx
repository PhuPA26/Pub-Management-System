import { useState } from "react";
import { useLocation } from "react-router-dom";
import { Icon, useScreen } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-6-5.html.
   Lá F1.6.5: nhân viên đề nghị, quản lý ca duyệt (QT-NV-05).
   Nhân viên, bếp trưởng, hoặc ai mở từ nút "Xin đổi ca" (#lap) thấy form lập phiếu;
   quản lý ca mở từ menu thấy phiếu chờ duyệt. */
export const meta = { screen: "F1.6.5", day: "Thứ Năm 12/11/2026", time: "16:20" };

/* Ca sắp tới của người đang đăng nhập và đồng nghiệp cùng vị trí (khi có backend: lấy từ lịch ca đã công bố) */
const CA_CUA_TOI = ["Ca B · T7 14/11 · Tầng 1", "Ca B · CN 15/11 · Tầng 1"];
const CUNG_VI_TRI = ["Phạm Thu Trang · Phục vụ Tầng 1", "Hoàng Đức Long · Phục vụ", "Nguyễn Thị Mai · Phục vụ Sân", "Đinh Thu Hà · Phục vụ Tầng 2"];

export default function ScreenF1_6_5() {
  const { role } = useScreen();
  const { hash } = useLocation();
  const lap = hash === "#lap" || role === "nhanvien" || role === "beptruong";
  return lap ? <LapPhieu /> : <DuyetPhieu />;
}

function LapPhieu() {
  const { who, time, day } = useScreen();
  const [ca, setCa] = useState(CA_CUA_TOI[1]);
  const [nguoiNhan, setNguoiNhan] = useState("");
  const [caNhan, setCaNhan] = useState("Không nhận lại ca nào");
  const [lyDo, setLyDo] = useState("");
  const [daGui, setDaGui] = useState(null);
  const hopLe = nguoiNhan && lyDo.trim();
  const tenNhan = nguoiNhan.split(" · ")[0];
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Phiếu đổi ca › <b>{daGui ? daGui.so : "Phiếu mới"}</b>
          </div>
          <h1 className="mt-2">Xin đổi ca</h1>
          <p className="ctx">Người xin: {who} · người nhận phải cùng vị trí · quản lý ca duyệt</p>
        </div>
        <div className="acts">
          {daGui ? <span className="tag s-warning">Chờ duyệt</span> : <span className="tag s-neutral">Nháp</span>}
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="card">
            <div className="card-b stack">
              <div className="field">
                <label htmlFor="dc-ca">Ca xin đổi <span className="req">*</span></label>
                <select id="dc-ca" className="select" value={ca} disabled={!!daGui} onChange={(e) => setCa(e.target.value)}>
                  {CA_CUA_TOI.map((c) => <option key={c}>{c}</option>)}
                </select>
                <span className="hint">Chỉ hiện ca trong lịch đã công bố.</span>
              </div>
              <div className="field">
                <label htmlFor="dc-nhan">Người nhận ca <span className="req">*</span></label>
                <select id="dc-nhan" className="select" value={nguoiNhan} disabled={!!daGui} onChange={(e) => setNguoiNhan(e.target.value)}>
                  <option value="">Chọn người cùng vị trí</option>
                  {CUNG_VI_TRI.map((n) => <option key={n}>{n}</option>)}
                </select>
              </div>
              <div className="field">
                <label htmlFor="dc-ca-nhan">Ca nhận lại của người đó <span className="opt">(không bắt buộc)</span></label>
                <select id="dc-ca-nhan" className="select" value={caNhan} disabled={!!daGui} onChange={(e) => setCaNhan(e.target.value)}>
                  <option>Không nhận lại ca nào</option>
                  <option>Ca A cùng ngày</option>
                </select>
              </div>
              <div className="field">
                <label htmlFor="dc-lydo">Lý do <span className="req">*</span></label>
                <textarea id="dc-lydo" className="textarea" rows={2} value={lyDo} disabled={!!daGui} onChange={(e) => setLyDo(e.target.value)}
                  placeholder="Ví dụ: có việc gia đình buổi tối" />
              </div>
              {daGui && (
                <div className="banner b-info">
                  <Icon name="hourglass" />
                  <div className="grow">
                    Đã gửi phiếu {daGui.so} lúc {daGui.luc}. Chờ {tenNhan} đồng ý trên app, sau đó quản lý ca duyệt.
                    Trong lúc chờ, bạn vẫn làm {ca}.
                  </div>
                </div>
              )}
            </div>
            <div className="card-f">
              {daGui ? (
                <>
                  <span className="grow" />
                  <button className="btn btn-text" onClick={() => setDaGui(null)}>Rút lại phiếu</button>
                </>
              ) : (
                <>
                  <span className="grow" />
                  <button className="btn btn-primary" disabled={!hopLe} onClick={() => setDaGui({ so: ca.includes("15/11") ? "DOICA-20261115-01" : "DOICA-20261114-02", luc: `${time} ${day}` })}>
                    <Icon name="send" />
                    Gửi đề nghị
                  </button>
                </>
              )}
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <h3>Khi gửi</h3>
              <p className="sm mt-2">
                Hệ thống kiểm tra người nhận cùng vị trí, không trùng ca khác và định biên ca giữ nguyên (QT-NV-05).
                Người nhận đồng ý trên app rồi quản lý ca mới duyệt; lịch ca chỉ đổi sau khi duyệt.
              </p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

function DuyetPhieu() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Phiếu đổi ca › <b>DOICA-20261114-01</b>
          </div>
          <h1 className="mt-2">Phiếu đổi ca</h1>
          <p className="ctx">Nhân viên đề nghị · quản lý ca duyệt</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Chờ duyệt</span>
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="card">
            <div className="card-b">
              <div className="grid" style={{ gridTemplateColumns: "1fr 60px 1fr", alignItems: "center" }}>
                <div className="card">
                  <div className="card-b">
                    <div className="cap muted b">NGƯỜI XIN ĐỔI</div>
                    <h3 className="mt-2">Hoàng Đức Long</h3>
                    <p className="sm muted">Phục vụ</p>
                    <div className="mt-3">
                      <span
                        className="cell-pill"
                        style={{
                          display: "inline-block",
                          borderRadius: "6px",
                          padding: "4px 10px",
                          background: "var(--brand-100)",
                          color: "var(--brand-700)",
                          fontWeight: "600",
                        }}
                      >
                        Bỏ: ca B · T7 14/11
                      </span>
                    </div>
                    <div className="mt-2">
                      <span
                        style={{
                          display: "inline-block",
                          borderRadius: "6px",
                          padding: "4px 10px",
                          background: "var(--info-bg)",
                          color: "var(--info)",
                          fontWeight: "600",
                        }}
                      >
                        Nhận: ca A · T7 14/11 · Tầng 1
                      </span>
                    </div>
                  </div>
                </div>
                <div className="center">
                  <Icon name="arrow-left-right" />
                </div>
                <div className="card">
                  <div className="card-b">
                    <div className="cap muted b">NGƯỜI NHẬN</div>
                    <h3 className="mt-2">Phạm Thu Trang</h3>
                    <p className="sm muted">Phục vụ</p>
                    <div className="mt-3">
                      <span
                        style={{
                          display: "inline-block",
                          borderRadius: "6px",
                          padding: "4px 10px",
                          background: "var(--info-bg)",
                          color: "var(--info)",
                          fontWeight: "600",
                        }}
                      >
                        Bỏ: ca A · T7 14/11 · Tầng 1
                      </span>
                    </div>
                    <div className="mt-2">
                      <span
                        style={{
                          display: "inline-block",
                          borderRadius: "6px",
                          padding: "4px 10px",
                          background: "var(--brand-100)",
                          color: "var(--brand-700)",
                          fontWeight: "600",
                        }}
                      >
                        Nhận: ca B · T7 14/11
                      </span>
                    </div>
                  </div>
                </div>
              </div>
              <div className="field mt-4">
                <label>
                  Lý do <span className="req">*</span>
                </label>
                <input className="input" defaultValue="Long có việc gia đình buổi tối" />
              </div>
              <h4 className="mt-4">Kiểm tra tự động</h4>
              <div className="checklist sm">
                <div className="ci">
                  <Icon name="check-circle-2" className="success-t" />
                  <span className="grow">Cùng vị trí Phục vụ</span>
                </div>
                <div className="ci">
                  <Icon name="check-circle-2" className="success-t" />
                  <span className="grow">Không trùng ca: Trang chưa có ca B 14/11, Long chưa có ca A 14/11</span>
                </div>
                <div className="ci">
                  <Icon name="check-circle-2" className="success-t" />
                  <span className="grow">Định biên giữ nguyên: ca A 3, ca B 7</span>
                </div>
                <div className="ci">
                  <Icon name="check-circle-2" className="success-t" />
                  <span className="grow">Người nhận đã đồng ý trên app 12/11 15:40</span>
                </div>
              </div>
              <div className="field mt-4">
                <label>
                  Lý do từ chối <span className="opt">(bắt buộc khi từ chối)</span>
                </label>
                <textarea className="textarea" />
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-danger-o">Từ chối</button>
              <span className="grow" />
              <button className="btn btn-primary">
                <Icon name="check" />
                Duyệt đổi ca
              </button>
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <h3>Khi duyệt</h3>
              <p className="sm mt-2">
                Lịch ca tuần 09/11–15/11 tự cập nhật: ca, vai trong ca và khu vực của người xin chuyển sang người nhận.
                Quản lý ca có thể đổi khu vực của Trang bằng chức năng Điều chuyển vai và khu vực.
              </p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
