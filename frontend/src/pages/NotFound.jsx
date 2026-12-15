import { Link } from "react-router-dom";

export default function NotFound() {
  return (
    <div style={{ maxWidth: 560, margin: "80px auto", padding: 24, textAlign: "center" }}>
      <h1>Không tìm thấy trang</h1>
      <p className="muted mt-2">Đường dẫn không đúng hoặc màn hình chưa có.</p>
      <p className="mt-4"><Link className="btn btn-primary" to="/">Về trang chủ</Link></p>
    </div>
  );
}
