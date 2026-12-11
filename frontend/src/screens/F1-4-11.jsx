import { Icon, CtxLine } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-11.html */
export const meta = { screen: "F1.4.11", persona: "qlB", time: "18:44" };

export default function ScreenF1_4_11() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Tồn kho hiện tại</h1>
          <p className="ctx">
            <CtxLine extra="Tồn khả dụng = tồn sổ sách − lượng đang giữ cho order chưa thanh toán" />
          </p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="file-spreadsheet" />
            Xuất Excel
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="search">
          <Icon name="search" />
          <div className="input">
            <span className="ph-t">Tìm nguyên liệu</span>
          </div>
        </div>
        <div className="chips">
          <span className="chip on">Tất cả</span>
          <span className="chip">
            Dưới tối thiểu <span className="n">1</span>
          </span>
          <span className="chip">Hàng tươi</span>
          <span className="chip">Có hạn sử dụng</span>
          <span className="chip">Vật tư</span>
        </div>
      </div>
      <div className="content stack-lg">
        <div className="banner b-warning">
          <Icon name="party-popper" />
          <div className="grow">
            <b>Thiếu vật tư cho tiệc đã xác nhận:</b> P02 ngày 15/11 cần 30 bóng bay xanh dương, tồn khả dụng 24. Nhập
            thêm trước 17:30 15/11.
          </div>
          <button className="btn btn-secondary btn-sm">Lập đề nghị nhập</button>
        </div>
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th>Nguyên liệu</th>
                <th>Lô · hạn dùng</th>
                <th className="num">Tồn sổ sách</th>
                <th className="num">Đang giữ</th>
                <th className="num">Tồn khả dụng</th>
                <th className="num">Tối thiểu</th>
                <th>Cảnh báo</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="b">Bia Hà Nội chai 450 ml</td>
                <td className="sm">
                  BHN-260926 · 20/03/2027 · 214
                  <br />
                  BHN-261114 · 05/10/2027 · 120
                </td>
                <td className="num">334 chai</td>
                <td className="num">66</td>
                <td className="num b">268 chai</td>
                <td className="num">120</td>
                <td />
              </tr>
              <tr>
                <td className="b">Coca-Cola lon</td>
                <td className="sm">
                  COC-261020 · 05/12/2026 · 52
                  <br />
                  COC-261114 · 20/06/2027 · 48
                </td>
                <td className="num">100 lon</td>
                <td className="num">6</td>
                <td className="num b">94 lon</td>
                <td className="num">48</td>
                <td>
                  <span className="tag s-warning">Cận hạn 1 lô</span>
                </td>
              </tr>
              <tr>
                <td className="b">Mực ống tươi</td>
                <td className="sm muted">Hàng tươi</td>
                <td className="num">2,1 kg</td>
                <td className="num">0,6</td>
                <td className="num b">1,5 kg</td>
                <td className="num muted">—</td>
                <td />
              </tr>
              <tr>
                <td className="b">Thịt ba chỉ</td>
                <td className="sm muted">Hàng tươi</td>
                <td className="num">5,0 kg</td>
                <td className="num">0,8</td>
                <td className="num b">4,2 kg</td>
                <td className="num muted">—</td>
                <td />
              </tr>
              <tr>
                <td className="b">Tôm sú đông lạnh</td>
                <td className="sm">
                  TOM-261110 · 10/12/2026 · 0,6
                  <br />
                  TOM-261114 · 14/02/2027 · 3,0
                </td>
                <td className="num">3,6 kg</td>
                <td className="num">0,3</td>
                <td className="num b">3,3 kg</td>
                <td className="num">2</td>
                <td />
              </tr>
              <tr className="warn">
                <td className="b">Đậu phộng rang túi 500 g</td>
                <td className="sm">DP-261101 · 10/02/2027 · 10</td>
                <td className="num">10 túi</td>
                <td className="num">1</td>
                <td className="num b">9 túi</td>
                <td className="num">12</td>
                <td>
                  <span className="tag s-warning">Dưới tối thiểu</span>
                </td>
              </tr>
              <tr>
                <td className="b">Bóng bay xanh dương</td>
                <td className="sm muted">Vật tư</td>
                <td className="num">24 cái</td>
                <td className="num">0</td>
                <td className="num b">24 cái</td>
                <td className="num">50</td>
                <td>
                  <span className="tag s-danger">Thiếu cho tiệc</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <p className="hint">
          Số liệu bia lúc 18:44 khớp mẫu 01: 240 tồn đầu + 120 nhập − 26 đã trừ theo hóa đơn = 334; các bàn đang giữ 66.
        </p>
      </div>
    </>
  );
}
