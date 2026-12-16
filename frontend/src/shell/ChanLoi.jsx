import { Component } from "react";

/* Một màn lỗi lúc vẽ thì chỉ hiện thông báo, không trắng cả ứng dụng. key = đường dẫn nên sang màn khác là hết */
export default class ChanLoi extends Component {
  state = { loi: null };
  static getDerivedStateFromError(loi) { return { loi }; }
  render() {
    if (!this.state.loi) return this.props.children;
    return (
      <div style={{ padding: 40, maxWidth: 560, margin: "0 auto" }}>
        <h1>Màn này gặp lỗi</h1>
        <p className="mt-2 muted">Dữ liệu đã lưu không bị ảnh hưởng. Tải lại trang, nếu vẫn lỗi thì báo người quản trị.</p>
        <p className="errmsg mt-2">{String(this.state.loi.message)}</p>
        <button type="button" className="btn btn-primary mt-4" onClick={() => window.location.reload()}>Tải lại trang</button>
      </div>
    );
  }
}
