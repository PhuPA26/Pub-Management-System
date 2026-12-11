import { Icon, CtxLine } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-2-3.html */
export const meta = { screen: "F1.2.3", time: "20:21" };

export default function ScreenF1_2_3() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Duyệt hủy món sau chế biến</h1>
          <p className="ctx">
            <CtxLine extra="3 đề nghị chờ duyệt" />
          </p>
        </div>
      </header>
      <div className="toolbar">
        <div className="chips">
          <span className="chip on">
            Chờ duyệt <span className="n">3</span>
          </span>
          <span className="chip">
            Đã duyệt trong ca <span className="n">2</span>
          </span>
          <span className="chip">
            Đã từ chối <span className="n">0</span>
          </span>
        </div>
      </div>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="li on">
              <div className="t1">
                B05 · Ngô chiên bơ × 1 <span className="tag s-success">Đã xong</span>
              </div>
              <div className="t2">Trần Văn Nam · 20:20 · khách gọi trùng</div>
            </div>
            <div className="li">
              <div className="t1">
                S03 · Gà rang muối × 1 <span className="tag s-info">Đang làm</span>
              </div>
              <div className="t2">Nguyễn Thị Mai · 20:17 · khách đổi ý, chờ lâu</div>
            </div>
            <div className="li">
              <div className="t1">
                B10 · Nem chua rán × 1 <span className="tag s-success">Đã xong</span>
              </div>
              <div className="t2">Phạm Thu Trang · 20:12 · rơi khi bưng</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <div>
                <h2>B05 · Ngô chiên bơ × 1</h2>
                <div className="muted sm">Order OD-20261114-031 · dòng 8 · gửi 20:10 · bếp xong 20:17</div>
              </div>
              <span className="tag s-success">Đã xong</span>
            </div>
            <div className="card-b">
              <dl className="kv">
                <dt>Người đề nghị</dt>
                <dd>Trần Văn Nam (phục vụ tầng 1)</dd>
                <dt>Lý do</dt>
                <dd>Khách gọi trùng, món đã làm xong khi phát hiện</dd>
                <dt>Giá bán</dt>
                <dd>50.000 đ · không tính vào hóa đơn nếu duyệt</dd>
              </dl>
              <div className="fs mt-6">
                <div className="fs-t">Ảnh hưởng kho khi duyệt</div>
              </div>
              <div className="tbl-wrap">
                <table className="tbl compact">
                  <thead>
                    <tr>
                      <th>Nguyên liệu theo định mức</th>
                      <th className="num">Lượng</th>
                      <th>Xử lý</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>Ngô ngọt hạt đông lạnh</td>
                      <td className="num">0,1 kg</td>
                      <td className="sm">Lượng đang giữ chuyển thành xuất hao hụt</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <p className="hint mt-2">
                Khoản này hiện trên báo cáo kiểm soát thất thoát theo người đề nghị và người duyệt.
              </p>
              <div className="field mt-4">
                <label>
                  Lý do từ chối <span className="opt">(bắt buộc khi từ chối)</span>
                </label>
                <div className="textarea">
                  <span className="ph-t">Ví dụ: món còn nguyên, giữ lại tính tiền</span>
                </div>
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-danger-o">Từ chối</button>
              <span className="grow" />
              <button className="btn btn-primary">
                <Icon name="check" />
                Duyệt hủy món
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
