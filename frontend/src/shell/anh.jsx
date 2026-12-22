import { useState } from "react";
import { anh } from "../api/client";
import { Icon } from "./Icon";
import { gio } from "./tien";

/* Ảnh do máy chủ giữ; file không còn (dữ liệu mẫu chỉ có đường dẫn) thì hiện khung trống */
export function Anh({ src, alt = "", ...r }) {
  const [loi, setLoi] = useState(false);
  if (!src || loi) return <span className="thumb" {...r}><Icon name="image" /></span>;
  return <img src={anh(src)} alt={alt} onError={() => setLoi(true)} {...r} />;
}

export function AnhPhong({ ds }) {
  if (!ds.length) return <p className="sm muted mt-2">Chưa có ảnh.</p>;
  return <div className="row wrap mt-2">{ds.map((a, i) => (
    <a key={a.id} href={anh(a.duongDan)} target="_blank" rel="noreferrer">
      <Anh src={a.duongDan} alt={"Ảnh phòng " + (i + 1)} style={{ width: 96, height: 72, objectFit: "cover", borderRadius: 8, display: "grid", placeItems: "center" }} />
      {a.nguoiTai && <span className="cap muted" style={{ display: "block", maxWidth: 96 }}>{a.nguoiTai.hoTen}, {gio(a.thoiDiem)}</span>}
    </a>
  ))}</div>;
}
