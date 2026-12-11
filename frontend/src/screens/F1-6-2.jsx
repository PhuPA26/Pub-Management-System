import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-6-2.html */
export const meta = { screen: "F1.6.2", day: "Thứ Năm 19/11/2026", time: "17:30" };

export default function ScreenF1_6_2() {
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
          <span className="tag s-warning">Nháp</span>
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
            <span className="cell-pill">B · Tầng 1</span>
          </div>
          <div>
            <span className="cell-pill">B · Tầng 1</span>
          </div>
          <div>
            <span className="cell-pill off">Nghỉ</span>
          </div>
          <div>
            <span className="cell-pill">B · Tầng 1</span>
          </div>
          <div>
            <span className="cell-pill">B · Tầng 1</span>
          </div>
          <div>
            <span className="cell-pill">B · Tầng 1</span>
          </div>
          <div>
            <span className="cell-pill">B · Sân</span>
          </div>
          <div className="b">Phạm Thu Trang</div>
          <div>
            <span className="cell-pill a">A · Tầng 1</span>
          </div>
          <div>
            <span className="cell-pill a">A · Tầng 1</span>
          </div>
          <div>
            <span className="cell-pill a">A · Tầng 1</span>
          </div>
          <div>
            <span className="cell-pill off">Nghỉ</span>
          </div>
          <div>
            <span className="cell-pill">B · Tầng 1</span>
          </div>
          <div>
            <span className="cell-pill">B · Tầng 2</span>
          </div>
          <div>
            <span className="cell-pill">B · Tầng 1</span>
          </div>
          <div className="b">Hoàng Đức Long</div>
          <div>
            <span className="cell-pill">B · Sân</span>
          </div>
          <div>
            <span className="cell-pill off">Nghỉ</span>
          </div>
          <div>
            <span className="cell-pill">B · Sân</span>
          </div>
          <div>
            <span className="cell-pill">B · Sân</span>
          </div>
          <div>
            <span className="cell-pill">B · Sân</span>
          </div>
          <div>
            <span className="cell-pill a">A · Tầng 1</span>
          </div>
          <div>
            <span className="cell-pill a">A · Tầng 1</span>
          </div>
          <div className="b">Nguyễn Thị Mai</div>
          <div>
            <span className="cell-pill a">A · Sân</span>
          </div>
          <div>
            <span className="cell-pill a">A · Sân</span>
          </div>
          <div style={{ background: "var(--danger-bg)" }}>
            <span className="cell-pill a">A · Sân</span>
            <span className="cell-pill">B · Sân</span>
            <span className="cap danger-t b">Trùng ca</span>
          </div>
          <div>
            <span className="cell-pill a">A · Sân</span>
          </div>
          <div>
            <span className="cell-pill off">Nghỉ</span>
          </div>
          <div>
            <span className="cell-pill">B · Sân</span>
          </div>
          <div>
            <span className="cell-pill">B · Sân</span>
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
            <span className="cell-pill">B · Sân</span>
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
        <div className="row" style={{ justifyContent: "flex-end" }}>
          <button className="btn btn-secondary">Lưu nháp</button>
          <button className="btn btn-primary">
            <Icon name="send" />
            Gửi chủ quán duyệt
          </button>
        </div>
      </div>
    </>
  );
}
