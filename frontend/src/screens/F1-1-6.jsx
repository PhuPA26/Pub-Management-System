import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-1-6.html */
export const meta = { screen: "F1.1.6", day: "Thứ Sáu 13/11/2026", time: "09:30" };

export default function ScreenF1_1_6() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Duyệt phụ kiện decor ngoài bảng giá</h1>
          <p className="ctx">2 dòng chờ duyệt · yêu cầu decor chỉ xác nhận được khi không còn dòng chờ</p>
        </div>
      </header>
      <div className="toolbar">
        <div className="chips">
          <span className="chip on">
            Chờ duyệt <span className="n">2</span>
          </span>
          <span className="chip">Đã duyệt</span>
          <span className="chip">Đã từ chối</span>
        </div>
      </div>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="li on">
              <div className="t1">
                Pháo kim tuyến cầm tay <span className="tag s-warning">Chờ duyệt</span>
              </div>
              <div className="t2">YCD-20261112-09 · P03 · tiệc 14/11 19:30 · 4 cái</div>
            </div>
            <div className="li">
              <div className="t1">
                Backdrop in logo khổ 2 × 3 m <span className="tag s-warning">Chờ duyệt</span>
              </div>
              <div className="t2">YCD-20261113-02 · P01 · sự kiện 18/11 18:00 · 1 bộ</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <div>
                <h2>Pháo kim tuyến cầm tay</h2>
                <div className="muted sm">Đề nghị bởi Bùi Thanh Sơn (quản lý ca) · 12/11/2026 16:40</div>
              </div>
              <span className="tag s-warning">Chờ duyệt</span>
            </div>
            <div className="card-b">
              <dl className="kv">
                <dt>Yêu cầu decor</dt>
                <dd>YCD-20261112-09 · gói Sinh nhật · phòng P03</dd>
                <dt>Giờ khách đến</dt>
                <dd>19:30 Thứ Bảy 14/11/2026</dd>
                <dt>Số lượng</dt>
                <dd>4 cái</dd>
                <dt>Mô tả của khách</dt>
                <dd>Pháo kim tuyến loại an toàn trong nhà, bắn lúc thổi nến</dd>
                <dt>Trạng thái yêu cầu</dt>
                <dd>
                  <span className="tag s-warning">Chờ cọc</span> · chưa xác nhận được vì còn dòng chờ duyệt
                </dd>
              </dl>
              <div className="form-grid mt-6">
                <div className="field c4">
                  <label>
                    Đơn giá duyệt <span className="req">*</span>
                  </label>
                  <div className="input num focus">45.000 đ</div>
                </div>
                <div className="field c4">
                  <label>Thành tiền</label>
                  <div className="input num">180.000 đ</div>
                </div>
                <div className="field c4">
                  <label>Vật tư kho tương ứng</label>
                  <div className="select">
                    <span className="ph-t">Không xuất kho</span>
                  </div>
                  <span className="hint">Không bắt buộc</span>
                </div>
                <div className="field c12">
                  <label>
                    Lý do từ chối <span className="opt">(bắt buộc khi từ chối)</span>
                  </label>
                  <div className="textarea">
                    <span className="ph-t">Ví dụ: không dùng pháo trong phòng kín</span>
                  </div>
                </div>
              </div>
              <p className="hint mt-2">Sau khi duyệt, phí decor và tiền cọc của YCD-20261112-09 được tính lại.</p>
            </div>
            <div className="card-f">
              <button className="btn btn-danger-o">Từ chối</button>
              <span className="grow" />
              <button className="btn btn-primary">
                <Icon name="check" />
                Duyệt giá 45.000 đ
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
