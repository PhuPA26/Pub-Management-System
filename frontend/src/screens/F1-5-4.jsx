import { Icon, CtxLine } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-5-4.html */
export const meta = { screen: "F1.5.4", time: "21:05" };

export default function ScreenF1_5_4() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Duyệt giảm giá ngoài chương trình</h1>
          <p className="ctx">
            <CtxLine extra="Bạn duyệt đến 20% tổng tạm tính; trên mức đó chuyển chủ quán" />
          </p>
        </div>
      </header>
      <div className="toolbar">
        <div className="chips">
          <span className="chip on">
            Chờ tôi duyệt <span className="n">1</span>
          </span>
          <span className="chip">
            Chờ chủ quán <span className="n">0</span>
          </span>
          <span className="chip">
            Đã duyệt trong ngày <span className="n">2</span>
          </span>
          <span className="chip">Đã từ chối</span>
        </div>
      </div>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="li on">
              <div className="t1">
                S08 · −150.000 đ <span className="tag s-warning">Chờ duyệt</span>
              </div>
              <div className="t2">HD-20261114-0041 · 10,7% · món chậm 40 phút</div>
            </div>
            <div className="li">
              <div className="t1 muted">
                B11 · −120.000 đ <span className="tag s-success">Đã duyệt</span>
              </div>
              <div className="t2">HD-20261114-0035 · Đỗ Minh Tuấn 20:15</div>
            </div>
            <div className="li">
              <div className="t1 muted">
                S01 · −150.000 đ <span className="tag s-success">Đã duyệt</span>
              </div>
              <div className="t2">HD-20261114-0022 · Đỗ Minh Tuấn 19:30</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <div>
                <h2>S08 · HD-20261114-0041</h2>
                <div className="muted sm">Đề nghị bởi Lê Thị Hoa · 21:04</div>
              </div>
              <span className="tag s-warning">Chờ duyệt</span>
            </div>
            <div className="card-b">
              <div className="grid g3">
                <div className="card kpi">
                  <div className="k">Tổng tạm tính</div>
                  <div className="v">1.400.000 đ</div>
                </div>
                <div className="card kpi">
                  <div className="k">Mức giảm đề nghị</div>
                  <div className="v">−150.000 đ</div>
                  <div className="d muted">10,7% · trong quyền quản lý ca</div>
                </div>
                <div className="card kpi">
                  <div className="k">Sau giảm</div>
                  <div className="v">1.250.000 đ</div>
                  <div className="d muted">thay cho KM-11 −45.000 đ</div>
                </div>
              </div>
              <dl className="kv mt-4">
                <dt>Lý do</dt>
                <dd>Khiếu nại món chậm: lẩu thái ra sau 40 phút</dd>
                <dt>Bằng chứng</dt>
                <dd>Dòng lẩu thái quá hạn 28 phút trên màn Theo dõi ra món</dd>
              </dl>
              <div className="banner b-info mt-4">
                <Icon name="info" />
                <div className="grow">
                  Mỗi hóa đơn một ưu đãi: duyệt mức này thì KM-11 không áp nữa. Không nhận lý do "khách quen" – khách
                  quen dùng voucher.
                </div>
              </div>
              <div className="field mt-4">
                <label>
                  Lý do từ chối <span className="opt">(bắt buộc khi từ chối)</span>
                </label>
                <div className="textarea">
                  <span className="ph-t">Ví dụ: chỉ giảm món bị chậm</span>
                </div>
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-danger-o">Từ chối</button>
              <span className="grow" />
              <button className="btn btn-primary">
                <Icon name="check" />
                Duyệt giảm 150.000 đ
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
