import { useState } from "react";
import { Icon, useScreen } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-6-2.html.
   Lá F1.6.2: quản lý ca lập, chủ quán duyệt và công bố (QT-NV-02). Quản lý ca mở màn khi lịch còn nháp;
   chủ quán mở màn khi lịch đã gửi duyệt (khớp thông báo "Lịch ca tuần 23–29/11 chờ duyệt"). */
export const meta = { screen: "F1.6.2", day: "Thứ Năm 19/11/2026", time: "17:30" };

const TT = {
  nhap: ["s-warning", "Nháp"],
  "cho-duyet": ["s-info", "Chờ chủ quán duyệt"],
  "tra-lai": ["s-danger", "Trả lại sửa"],
  "cong-bo": ["s-success", "Đã công bố"],
};

/* Ô lịch ca (CN-61): quản lý ca bấm để đổi lần lượt ca và khu; ngoài lúc sửa nháp thì chỉ xem */
const CA_KHU = ["B · Tầng 1", "B · Sân", "B · Tầng 2", "A · Tầng 1", "A · Sân", "Nghỉ"];
const lopO = (v) => "cell-pill" + (v === "Nghỉ" ? " off" : v.startsWith("A") ? " a" : "");
function O({ v, sua }) {
  const [gt, setGt] = useState(v);
  if (!sua) return <span className={lopO(gt)}>{gt}</span>;
  return (
    <button type="button" className={lopO(gt)} title="Bấm để đổi ca, khu" style={{ border: 0, font: "inherit", cursor: "pointer" }}
      onClick={() => setGt((x) => CA_KHU[(CA_KHU.indexOf(x) + 1) % CA_KHU.length])}>
      {gt}
    </button>
  );
}
export default function ScreenF1_6_2() {
  const { role, time } = useScreen();
  const chuQuan = role === "chuquan";
  const [tt, setTt] = useState(chuQuan ? "cho-duyet" : "nhap");
  const suaDuoc = role === "quanly" && (tt === "nhap" || tt === "tra-lai");
  const [moTraLai, setMoTraLai] = useState(false);
  const [lyDo, setLyDo] = useState("");
  const [ketQua, setKetQua] = useState("");
  const [tag, tenTt] = TT[tt];
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Lịch ca › <b>Tuần 23/11 – 29/11/2026</b>
          </div>
          <h1 className="mt-2">Lịch ca tuần · Phục vụ</h1>
          <p className="ctx">Quản lý ca lập · chủ quán duyệt và công bố · 9/10 nhân viên đã đăng ký ca</p>
        </div>
        <div className="acts">
          <span className={"tag " + tag}>{tenTt}</span>
        </div>
      </header>
      <div className="toolbar">
        <div className="chips">
          <span className="chip">Quản lý ca</span>
          <span className="chip">Thu ngân</span>
          <span className="chip on">Phục vụ</span>
          <span className="chip">Bếp</span>
          <span className="chip">Pha chế</span>
        </div>
        <span className="grow" />{" "}
        <span className="row sm">
          <span className="toggle on" />
          Hiện ca nhân viên đã đăng ký
        </span>
      </div>
      <div className="content stack-lg">
        <div className="banner b-warning">
          <Icon name="alert-triangle" />
          <div className="grow">
            <b>2 cảnh báo:</b> ca B thứ Bảy 28/11 thiếu 1 phục vụ (6/7) · Nguyễn Thị Mai xếp cả ca A và ca B ngày 25/11
            (trùng ca).
          </div>
        </div>
        <div className="cal" style={{ gridTemplateColumns: "200px repeat(7,1fr)" }}>
          <div className="ch">Nhân viên</div>
          <div className="ch">T2 23/11</div>
          <div className="ch">T3 24/11</div>
          <div className="ch">T4 25/11</div>
          <div className="ch">T5 26/11</div>
          <div className="ch">T6 27/11</div>
          <div className="ch">T7 28/11</div>
          <div className="ch">CN 29/11</div>
          <div className="b">Trần Văn Nam</div>
          <div>
            <O v="B · Tầng 1" sua={suaDuoc} />
          </div>
          <div>
            <O v="B · Tầng 1" sua={suaDuoc} />
          </div>
          <div>
            <O v="Nghỉ" sua={suaDuoc} />
          </div>
          <div>
            <O v="B · Tầng 1" sua={suaDuoc} />
          </div>
          <div>
            <O v="B · Tầng 1" sua={suaDuoc} />
          </div>
          <div>
            <O v="B · Tầng 1" sua={suaDuoc} />
          </div>
          <div>
            <O v="B · Sân" sua={suaDuoc} />
          </div>
          <div className="b">Phạm Thu Trang</div>
          <div>
            <O v="A · Tầng 1" sua={suaDuoc} />
          </div>
          <div>
            <O v="A · Tầng 1" sua={suaDuoc} />
          </div>
          <div>
            <O v="A · Tầng 1" sua={suaDuoc} />
          </div>
          <div>
            <O v="Nghỉ" sua={suaDuoc} />
          </div>
          <div>
            <O v="B · Tầng 1" sua={suaDuoc} />
          </div>
          <div>
            <O v="B · Tầng 2" sua={suaDuoc} />
          </div>
          <div>
            <O v="B · Tầng 1" sua={suaDuoc} />
          </div>
          <div className="b">Hoàng Đức Long</div>
          <div>
            <O v="B · Sân" sua={suaDuoc} />
          </div>
          <div>
            <O v="Nghỉ" sua={suaDuoc} />
          </div>
          <div>
            <O v="B · Sân" sua={suaDuoc} />
          </div>
          <div>
            <O v="B · Sân" sua={suaDuoc} />
          </div>
          <div>
            <O v="B · Sân" sua={suaDuoc} />
          </div>
          <div>
            <O v="A · Tầng 1" sua={suaDuoc} />
          </div>
          <div>
            <O v="A · Tầng 1" sua={suaDuoc} />
          </div>
          <div className="b">Nguyễn Thị Mai</div>
          <div>
            <O v="A · Sân" sua={suaDuoc} />
          </div>
          <div>
            <O v="A · Sân" sua={suaDuoc} />
          </div>
          <div style={{ background: "var(--danger-bg)" }}>
            <O v="A · Sân" sua={suaDuoc} />
            <O v="B · Sân" sua={suaDuoc} />
            <span className="cap danger-t b">Trùng ca</span>
          </div>
          <div>
            <O v="A · Sân" sua={suaDuoc} />
          </div>
          <div>
            <O v="Nghỉ" sua={suaDuoc} />
          </div>
          <div>
            <O v="B · Sân" sua={suaDuoc} />
          </div>
          <div>
            <O v="B · Sân" sua={suaDuoc} />
          </div>
          <div className="b">
            Đinh Thu Hà <span className="cap muted">bán thời gian</span>
          </div>
          <div />
          <div />
          <div />
          <div />
          <div>
            <span className="cell-pill chg">Đăng ký B</span>
          </div>
          <div>
            <O v="B · Sân" sua={suaDuoc} />
          </div>
          <div>
            <span className="cell-pill chg">Đăng ký B</span>
          </div>
          <div className="b muted">… 5 phục vụ khác</div>
          <div />
          <div />
          <div />
          <div />
          <div />
          <div />
          <div />
          <div className="b">Phục vụ ca A / ca B</div>
          <div className="b">3 / 5</div>
          <div className="b">3 / 5</div>
          <div className="b">3 / 5</div>
          <div className="b">3 / 5</div>
          <div className="b">3 / 7</div>
          <div className="b danger-t" style={{ background: "var(--danger-bg)" }}>
            3 / 6 · thiếu 1
          </div>
          <div className="b">3 / 7</div>
        </div>
        <div className="legend">
          <span>Ca B</span>
          <span className="prev">Nghỉ</span>
          <span style={{ color: "var(--info)" }}>Ca A (xanh dương)</span>
          <span style={{ color: "var(--warning)" }}>Ca nhân viên đăng ký, chưa xếp (vàng)</span>
        </div>
        <p className="hint">Bấm một ô để xếp ca, vị trí, khu vực của phục vụ hoặc vai trong ca của thu ngân.</p>
        {ketQua && (
          <div className={"banner " + (tt === "tra-lai" ? "b-danger" : "b-success")}>
            <Icon name={tt === "tra-lai" ? "alert-triangle" : "check-circle-2"} />
            <div className="grow">{ketQua}</div>
          </div>
        )}
        {chuQuan && moTraLai && (
          <div className="field">
            <label htmlFor="ly-do-tra-lai">Lý do trả lại <span className="req">*</span></label>
            <textarea id="ly-do-tra-lai" className="textarea" rows={2} value={lyDo} onChange={(e) => setLyDo(e.target.value)}
              placeholder="Ví dụ: bổ sung 1 phục vụ ca B thứ Bảy 28/11, bỏ ca trùng của Nguyễn Thị Mai" />
          </div>
        )}
        <div className="row" style={{ justifyContent: "flex-end" }}>
          {chuQuan ? (
            tt === "cho-duyet" ? (
              moTraLai ? (
                <>
                  <button className="btn btn-text" onClick={() => setMoTraLai(false)}>Hủy</button>
                  <button className="btn btn-danger-o" disabled={!lyDo.trim()}
                    onClick={() => { setTt("tra-lai"); setMoTraLai(false); setKetQua(`Đã trả lại quản lý ca lúc ${time}. Lý do: ${lyDo.trim()}`); }}>
                    Xác nhận trả lại
                  </button>
                </>
              ) : (
                <>
                  <button className="btn btn-danger-o" onClick={() => setMoTraLai(true)}>Trả lại sửa</button>
                  <button className="btn btn-primary"
                    onClick={() => { setTt("cong-bo"); setKetQua(`Đã duyệt và công bố lúc ${time}. Nhân viên xem lịch tuần 23–29/11 trên trang cá nhân.`); }}>
                    <Icon name="check" />
                    Duyệt và công bố
                  </button>
                </>
              )
            ) : (
              <span className="sm muted">{tt === "cong-bo" ? "Lịch đã công bố." : "Lịch đang ở quản lý ca, chưa gửi duyệt."}</span>
            )
          ) : tt === "nhap" || tt === "tra-lai" ? (
            <>
              <button className="btn btn-secondary" onClick={() => setKetQua(`Đã lưu nháp lúc ${time}.`)}>Lưu nháp</button>
              <button className="btn btn-primary" onClick={() => { setTt("cho-duyet"); setKetQua(`Đã gửi chủ quán duyệt lúc ${time}.`); }}>
                <Icon name="send" />
                Gửi chủ quán duyệt
              </button>
            </>
          ) : (
            <span className="sm muted">{tt === "cong-bo" ? "Lịch đã công bố." : "Đang chờ chủ quán duyệt."}</span>
          )}
        </div>
      </div>
    </>
  );
}
