# Trợ lý Điều hành AI — Công ty TNHH Ô Tô Xe Máy Hoàng Cầu

- **Địa chỉ:** 196 Nguyễn Trãi - P. Dĩ An - Tp. HCM
- **Chi nhánh quản lý:** `HC8`, `HC9`, `HC11`, `HC4` (và `HC10` phát sinh T09/2026)
- **Nguồn dữ liệu gốc:**
  - `DATA/KQKD QT HC8, HC9, HC11 NĂM 2026.xlsx` (BCQT 9 tháng T01–T09/2026, Phân bổ lãi vay & tồn kho `pb lãi vay`, Lịch thuê mặt bằng & thuế `Sheet2`, CTKM `bản lĩnh`)
  - `DATA/KQKD THÁNG 10.2026 điều chỉnh ok 1.xlsx` (Đối chiếu công nợ nội bộ TMHC ↔ Ô Tô Hoàng Cầu tại sheet `TỒN KHO -CN`)

## Cấu trúc thư mục
- `DATA/`: Chứa 2 file Excel gốc, `oto_hoang_cau_master_data.json` (dữ liệu đã bóc tách & kiểm chứng) và `BAO_CAO_DU_LIEU_OTO_HOANG_CAU.md`.
- `scripts/extract_oto_data.py`: Script trích xuất toàn bộ dữ liệu KQKD quản trị 9 tháng, phân bổ lãi vay, thuế mặt bằng, CTKM Bản lĩnh Exciter và công nợ nội bộ TMHC.
- `scripts/build_oto_assistant.py`: Script đóng gói `assistant_kb.json` cho Trợ lý Web & CLI (5 Trợ lý chuyên trách).
- `scripts/oto_assistant_cli.py`: Trợ lý tra cứu nhanh trên Terminal/CLI.
- `index.html`, `styles.css`, `app.js`, `assistant_kb.json`: Giao diện Web Trợ lý Điều hành (hỗ trợ **Offline 100%** không cần API Key, hoặc kết nối **Gemini AI** tùy chọn).

## Cách sử dụng

### 1. Chạy Trợ lý Web (Giao diện trực quan)
Mở Terminal tại thư mục `QUẢN LÝ CONG TY OTO HOÀNG CẦU` và chạy:
```bash
python3 -m http.server 8091
```
Sau đó mở trình duyệt tại `http://localhost:8091`.

### 2. Chạy Trợ lý CLI (Terminal)
```bash
python3 scripts/oto_assistant_cli.py "KQKD 9 tháng"
python3 scripts/oto_assistant_cli.py "Tháng 09"
python3 scripts/oto_assistant_cli.py "Phân bổ lãi vay"
python3 scripts/oto_assistant_cli.py --interactive
```

### 3. Cập nhật khi có file Excel mới trong `DATA/`
```bash
python3 scripts/extract_oto_data.py
python3 scripts/build_oto_assistant.py
```
