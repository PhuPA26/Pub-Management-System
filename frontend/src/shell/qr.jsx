import { useEffect, useState } from "react";
import QRCode from "qrcode";
import { inKhung } from "./tien";

/* Địa chỉ in trên mã QR dán ở bàn: mở thẳng màn gọi món của đúng bàn (QT-KQ-08) */
export const diaChiQrBan = (maQr) => `${window.location.origin}/man-hinh/F1-8-5?ban=${encodeURIComponent(maQr)}`;

export function MaQr({ noiDung, co = 160, nhan = "Mã QR" }) {
  const [src, setSrc] = useState("");
  useEffect(() => {
    let con = true;
    QRCode.toDataURL(noiDung, { width: co * 2, margin: 1 }).then((x) => con && setSrc(x));
    return () => { con = false; };
  }, [noiDung, co]);
  return src ? <img src={src} width={co} height={co} alt={nhan} /> : <span style={{ display: "inline-block", width: co, height: co }} />;
}

/* In tem QR để dán tại bàn: ds [{ ma, maQr }] */
export async function inQrBan(ds) {
  const khung = document.createElement("div");
  khung.id = "in-trang";
  khung.className = "in-qr";
  for (const b of ds) {
    const o = document.createElement("div");
    const anh = document.createElement("img");
    anh.src = await QRCode.toDataURL(diaChiQrBan(b.maQr), { width: 480, margin: 1 });
    const ten = document.createElement("b");
    ten.textContent = "Bàn " + b.ma;
    const loi = document.createElement("span");
    loi.textContent = "Quét để xem thực đơn và gọi món";
    o.append(ten, anh, loi);
    khung.appendChild(o);
  }
  inKhung(khung);
}
