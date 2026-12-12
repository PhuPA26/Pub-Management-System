import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-1.html */
export const meta = { screen: "F1.4.1", time: "09:15" };

export default function ScreenF1_4_1() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Nguyên liệu và vật tư</h1>
          <p className="ctx">
            Loại hàng quyết định cách theo dõi: hàng tươi về 0 cuối ngày, hàng có hạn sử dụng theo lô
          </p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="plus" />
            Thêm nguyên liệu
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="search">
          <Icon name="search" />
          <input className="input" placeholder="Tìm nguyên liệu" />
        </div>
        <div className="chips">
          <span className="chip on">
            Tất cả <span className="n">64</span>
          </span>
          <span className="chip">
            Tươi trong ngày <span className="n">18</span>
          </span>
          <span className="chip">
            Có hạn sử dụng <span className="n">31</span>
          </span>
          <span className="chip">
            Vật tư <span className="n">15</span>
          </span>
        </div>
      </div>
      <div className="content">
        <div className="split-r">
          <div className="tbl-wrap">
            <table className="tbl">
              <thead>
                <tr>
                  <th>Nguyên liệu</th>
                  <th>Loại</th>
                  <th>ĐVT kho</th>
                  <th>Quy đổi</th>
                  <th className="num">Tồn tối thiểu</th>
                  <th className="num">Cảnh báo cận hạn</th>
                </tr>
              </thead>
              <tbody>
                <tr className="sel">
                  <td className="b">Bia Hà Nội chai 450 ml</td>
                  <td>
                    <span className="tag s-info nodot">Có HSD</span>
                  </td>
                  <td>chai</td>
                  <td className="sm">1 két = 24 chai</td>
                  <td className="num">120 chai</td>
                  <td className="num">30 ngày</td>
                </tr>
                <tr>
                  <td className="b">Coca-Cola lon</td>
                  <td>
                    <span className="tag s-info nodot">Có HSD</span>
                  </td>
                  <td>lon</td>
                  <td className="sm">1 thùng = 24 lon</td>
                  <td className="num">48 lon</td>
                  <td className="num">30 ngày</td>
                </tr>
                <tr>
                  <td className="b">Tôm sú đông lạnh</td>
                  <td>
                    <span className="tag s-info nodot">Có HSD</span>
                  </td>
                  <td>kg</td>
                  <td className="sm">—</td>
                  <td className="num">2 kg</td>
                  <td className="num">7 ngày</td>
                </tr>
                <tr>
                  <td className="b">Ngô ngọt hạt đông lạnh</td>
                  <td>
                    <span className="tag s-info nodot">Có HSD</span>
                  </td>
                  <td>kg</td>
                  <td className="sm">—</td>
                  <td className="num">2 kg</td>
                  <td className="num">7 ngày</td>
                </tr>
                <tr>
                  <td className="b">Đậu phộng rang túi 500 g</td>
                  <td>
                    <span className="tag s-info nodot">Có HSD</span>
                  </td>
                  <td>túi</td>
                  <td className="sm">1 thùng = 20 túi</td>
                  <td className="num">12 túi</td>
                  <td className="num">15 ngày</td>
                </tr>
                <tr>
                  <td className="b">Mực ống tươi</td>
                  <td>
                    <span className="tag s-warning nodot">Tươi trong ngày</span>
                  </td>
                  <td>kg</td>
                  <td className="sm">—</td>
                  <td className="num muted">—</td>
                  <td className="num muted">—</td>
                </tr>
                <tr>
                  <td className="b">Thịt ba chỉ</td>
                  <td>
                    <span className="tag s-warning nodot">Tươi trong ngày</span>
                  </td>
                  <td>kg</td>
                  <td className="sm">—</td>
                  <td className="num muted">—</td>
                  <td className="num muted">—</td>
                </tr>
                <tr>
                  <td className="b">Bóng bay xanh dương</td>
                  <td>
                    <span className="tag s-neutral nodot">Vật tư</span>
                  </td>
                  <td>cái</td>
                  <td className="sm">1 túi = 50 cái</td>
                  <td className="num">50 cái</td>
                  <td className="num muted">—</td>
                </tr>
                <tr>
                  <td className="b">Bóng bay trắng</td>
                  <td>
                    <span className="tag s-neutral nodot">Vật tư</span>
                  </td>
                  <td>cái</td>
                  <td className="sm">1 túi = 50 cái</td>
                  <td className="num">50 cái</td>
                  <td className="num muted">—</td>
                </tr>
                <tr>
                  <td className="b">Nến bàn</td>
                  <td>
                    <span className="tag s-neutral nodot">Vật tư</span>
                  </td>
                  <td>cái</td>
                  <td className="sm">1 hộp = 12 cái</td>
                  <td className="num">24 cái</td>
                  <td className="num muted">—</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Bia Hà Nội chai 450 ml</h3>
              <span className="tag s-success">Đang dùng</span>
            </div>
            <div className="card-b stack">
              <div className="field">
                <label>
                  Tên <span className="req">*</span>
                </label>
                <input className="input" defaultValue="Bia Hà Nội chai 450 ml" />
              </div>
              <div className="field">
                <label>
                  Loại <span className="req">*</span>
                </label>
                <div className="select">Có hạn sử dụng</div>
                <span className="hint">Có hạn sử dụng: nhập theo lô, bắt buộc hạn dùng, xuất lô hết hạn trước.</span>
              </div>
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    ĐVT kho <span className="req">*</span>
                  </label>
                  <div className="select">chai</div>
                </div>
                <div className="field c6">
                  <label>ĐVT nhập</label>
                  <div className="select">két</div>
                </div>
                <div className="field c12">
                  <label>
                    Quy đổi <span className="req">*</span>
                  </label>
                  <div className="row">
                    <span className="sm">1 két =</span>
                    <input className="input num" style={{ width: "90px" }} defaultValue="24" />
                    <span className="sm">chai</span>
                  </div>
                </div>
                <div className="field c6">
                  <label>Tồn tối thiểu</label>
                  <input className="input num" defaultValue="120" />
                </div>
                <div className="field c6">
                  <label>Ngưỡng cận hạn</label>
                  <div className="row">
                    <input className="input num" defaultValue="30" />
                    <span className="sm muted">ngày</span>
                  </div>
                </div>
              </div>
              <p className="hint">
                Hàng tươi trong ngày không có mức tồn tối thiểu cuối ngày và không theo dõi hạn dùng.
              </p>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Hủy</button>
              <button className="btn btn-primary">Lưu nguyên liệu</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
