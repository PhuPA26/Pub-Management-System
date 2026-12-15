import { ICONS } from "./icons";

/* Biểu tượng Lucide theo tên kiểu "calendar-check", thay cho <i data-lucide="…"> của bản HTML.
   Thêm biểu tượng mới: khai báo trong ./icons.js. */
export function Icon({ name, ...rest }) {
  const C = ICONS[name];
  if (!C) {
    if (import.meta.env.DEV) console.warn(`Icon "${name}" chưa khai báo trong src/shell/icons.js`);
    return null;
  }
  return <C {...rest} />;
}
