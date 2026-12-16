# Trợ lý Điều hành AI — Công ty TNHH MTV TM DV Hoàng Cầu

- **Mã số doanh nghiệp:** `3700789258`
- **Địa chỉ:** Số 2, Đường DN 2, Khu Phố Thống Nhất 1, Phường Dĩ An, Thành Phố Hồ Chí Minh, Việt Nam
- **Nguồn dữ liệu gốc:** `DATA/KQKD THÁNG 10.2026 điều chỉnh ok 1.xlsx`

## Cấu trúc thư mục
- `DATA/`: Chứa file Excel gốc, `tmdv_hoang_cau_master_data.json` (dữ liệu đã bóc tách & kiểm chứng) và `BAO_CAO_DU_LIEU_TMDV_HOANG_CAU.md`.
- `scripts/extract_tmdv_data.py`: Script trích xuất toàn bộ các sheet (KQKD T9, KQKD T10, Tồn kho - Công nợ 10 tháng, TK 641, TK 642, Công nợ phải thu VF, Bù tồn 2026, Chi tiết bán hàng TK 511, Thu chi tiền mặt TK 111, Công nợ phải trả TK 331).
- `scripts/build_tmdv_assistant.py`: Script đóng gói `assistant_kb.json` cho Trợ lý Web & CLI.
- `scripts/tmdv_assistant_cli.py`: Trợ lý tra cứu nhanh trên Terminal/CLI.
- `index.html`, `styles.css`, `app.js`, `assistant_kb.json`: Giao diện Web Trợ lý Điều hành (hỗ trợ **Offline 100%** không cần API Key, hoặc kết nối **Gemini AI** tùy chọn).

## Cách sử dụng

### 1. Chạy Trợ lý Web (Giao diện trực quan)
Mở Terminal tại thư mục `QUẢN LÝ CTY TMDV HOÀNG CẦU` và chạy:
```bash
python3 -m http.server 8090
```
Sau đó mở trình duyệt tại `http://localhost:8090`.

### 2. Chạy Trợ lý CLI (Terminal)
```bash
python3 scripts/tmdv_assistant_cli.py "KQKD tháng 10"
python3 scripts/tmdv_assistant_cli.py --interactive
```

### 3. Cập nhật khi có file Excel mới trong `DATA/`
```bash
python3 scripts/extract_tmdv_data.py
python3 scripts/build_tmdv_assistant.py
```
