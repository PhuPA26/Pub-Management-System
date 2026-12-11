/* Lỗi trả về từ API: status là mã HTTP, message là câu báo cho người dùng */
export class ApiError extends Error {
  constructor(status, message, data) {
    super(message);
    this.status = status;
    this.data = data;
  }
}
