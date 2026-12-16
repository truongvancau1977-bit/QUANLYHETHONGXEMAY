# Trợ lý Điều hành AI — Công ty TNHH Xuất Nhập Khẩu Vinatrade

- **Mã số thuế:** `3703318842`
- **Địa chỉ:** 192 Nguyễn Trãi, Phường Dĩ An, TP Hồ Chí Minh
- **Tài khoản ngân hàng nhận hoàn thuế:** `37386666` — Ngân hàng TMCP Kỹ thương Việt Nam (Techcombank) - Chi nhánh Chợ Lớn
- **Nguồn dữ liệu gốc hiện có trong `DATA/`:**
  - `DATA/IMG_3479.JPG`: Quyết định về việc hoàn thuế số `10827/QĐ-TCS26-KDT` ngày `11/12/2026` của Thuế cơ sở 26 Thành phố Hồ Chí Minh (Hoàn thuế GTGT kỳ `Q2/2025-Q3/2026`, số tiền `15.485.492.909 đồng`).

## Cấu trúc thư mục
- `DATA/`: Chứa chứng từ gốc (`IMG_3479.JPG`), `vinatrade_master_data.json` (dữ liệu đã trích xuất & kiểm chứng) và `BAO_CAO_DU_LIEU_VINATRADE.md`.
- `scripts/extract_vinatrade_data.py`: Script quét `DATA/` và chuẩn hóa dữ liệu thực tế theo nguyên tắc Zero-Assumption.
- `scripts/build_vinatrade_assistant.py`: Script đóng gói `assistant_kb.json` cho Trợ lý Web & CLI (5 Trợ lý chuyên trách).
- `scripts/vinatrade_assistant_cli.py`: Trợ lý tra cứu nhanh trên Terminal/CLI.
- `index.html`, `styles.css`, `app.js`, `assistant_kb.json`: Giao diện Web Trợ lý Điều hành (hỗ trợ **Offline 100%** không cần API Key, hoặc kết nối **Gemini AI** tùy chọn).

## Cách sử dụng

### 1. Chạy Trợ lý Web (Giao diện trực quan)
Mở Terminal tại thư mục `QUẢN LÝ CTY VINATRADE` và chạy:
```bash
python3 -m http.server 8092
```
Sau đó mở trình duyệt tại `http://localhost:8092`.

### 2. Chạy Trợ lý CLI (Terminal)
```bash
python3 scripts/vinatrade_assistant_cli.py "Tổng quan"
python3 scripts/vinatrade_assistant_cli.py "Hoàn thuế 10827"
python3 scripts/vinatrade_assistant_cli.py "Tài khoản ngân hàng"
python3 scripts/vinatrade_assistant_cli.py "Dữ liệu chưa có"
python3 scripts/vinatrade_assistant_cli.py --interactive
```

### 3. Cập nhật khi bổ sung tệp mới vào `DATA/`
```bash
python3 scripts/extract_vinatrade_data.py
python3 scripts/build_vinatrade_assistant.py
```
