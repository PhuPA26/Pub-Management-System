import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-9.html */
export const meta = { screen: "F1.4.9", day: "Chủ nhật 15/11/2026", time: "17:35" };

export default function ScreenF1_4_9() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Phiếu xuất vật tư decor › <b>XD-20261115-01</b>
          </div>
          <h1 className="mt-2">Phiếu xuất vật tư decor · P02</h1>
          <p className="ctx">Hệ thống lập lúc 17:30 khi phục vụ bấm Bắt đầu việc decor YCD-20261110-07</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Chờ xác nhận</span>
        </div>
      </header>
      <div className="content">
        <div className="card">
          <div className="doc-meta">
            <div>
              <div className="k">Số phiếu</div>
              <div className="v">XD-20261115-01</div>
            </div>
            <div>
              <div className="k">Việc decor</div>
              <div className="v">P02 · Sinh nhật · 18:30</div>
            </div>
            <div>
              <div className="k">Lập bởi</div>
              <div className="v">Hệ thống · 17:30</div>
            </div>
            <div>
              <div className="k">Người nhận vật tư</div>
              <div className="v">Nguyễn Thị Mai</div>
            </div>
          </div>
          <div className="card-b" style={{ paddingTop: "0" }}>
            <div className="tbl-wrap">
              <table className="tbl">
                <thead>
                  <tr>
                    <th>Vật tư</th>
                    <th>Nguồn</th>
                    <th className="num">Theo danh mục</th>
                    <th className="num">Thực xuất</th>
                    <th>Lý do chênh</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td className="b">Bóng bay xanh dương</td>
                    <td>Gói Sinh nhật · màu chủ đạo</td>
                    <td className="num">30 cái</td>
                    <td className="num edit">30 cái</td>
                    <td />
                  </tr>
                  <tr>
                    <td className="b">Bóng bay trắng</td>
                    <td>Gói Sinh nhật · màu chủ đạo</td>
                    <td className="num">20 cái</td>
                    <td className="num edit">20 cái</td>
                    <td />
                  </tr>
                  <tr>
                    <td className="b">Bóng số "30" kim loại</td>
                    <td>Phụ kiện thêm</td>
                    <td className="num">1 cái</td>
                    <td className="num edit">1 cái</td>
                    <td />
                  </tr>
                  <tr>
                    <td className="b">Nến bàn</td>
                    <td>Gói Sinh nhật</td>
                    <td className="num">6 cái</td>
                    <td className="num edit">6 cái</td>
                    <td />
                  </tr>
                  <tr>
                    <td className="b">Băng dính hai mặt</td>
                    <td>Gói Sinh nhật</td>
                    <td className="num">1 cuộn</td>
                    <td className="num edit">1 cuộn</td>
                    <td />
                  </tr>
                  <tr className="new">
                    <td>
                      <div className="select sm">
                        <span className="ph-t">Xuất thêm ngoài danh mục</span>
                      </div>
                    </td>
                    <td>Ngoài danh mục</td>
                    <td className="num">—</td>
                    <td className="num">
                      <div className="input sm num">0</div>
                    </td>
                    <td>
                      <div className="input sm">
                        <span className="ph-t">Bắt buộc khi xuất thêm</span>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            <p className="hint mt-2">Bộ chữ dán, cổng bóng khung và khăn trải bàn là đồ dùng lại, không xuất kho.</p>
          </div>
          <div className="card-f">
            <button className="btn btn-text">In phiếu</button>
            <button className="btn btn-primary">
              <Icon name="check" />
              Xác nhận xuất vật tư
            </button>
          </div>
        </div>
      </div>
    </>
  );
}
