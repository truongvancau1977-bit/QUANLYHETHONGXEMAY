# Trợ lý Điều hành AI — Hoàng Cầu & Xe Điện Xanh 365

Web Chatbot tĩnh (HTML/CSS/JS) xây dựng từ hệ thống **Hierarchical Multi-Agent** của **Hoàng Cầu & Xe Điện Xanh 365**, sẵn sàng triển khai trực tiếp trên **GitHub Pages**.

## Tính năng chính
- **7 Agent Điều hành chuyên trách:**
  - `giam-doc-kinh-doanh`: Giám đốc Kinh doanh (CCO) — Tổng chỉ huy Điều hành
  - `tp-kinh-doanh-ban-le`: Trưởng phòng Kinh doanh & Bán lẻ Showroom
  - `tp-kho-van-cung-ung`: Trưởng phòng Kho vận & Chuỗi cung ứng
  - `tp-dich-vu-ky-thuat`: Trưởng phòng Dịch vụ Kỹ thuật & Bảo hành
  - `tp-marketing-cskh`: Trưởng phòng Marketing & CSKH (CRM)
  - `tp-du-lieu-website-san-pham`: Trưởng phòng Quản trị Dữ liệu Website & Sản phẩm
  - `tp-nghien-cuu-thi-truong-chien-luoc`: Trưởng phòng Nghiên cứu Thị trường & Định hướng Chiến lược
- **2 chế độ vận hành:**
  1. **Tra cứu Nội bộ (Offline, không cần API Key):** Truy xuất trực tiếp bảng số liệu doanh số, tồn kho VinFast, giá nhập/chiết khấu, sức khỏe pin, dịch vụ CSI, Marketing/TikTok và nghiên cứu thị trường miền Nam từ `chatbot_kb.json`.
  2. **Gemini AI (Tùy chọn):** Nhập Gemini API Key ngay trên giao diện (lưu cục bộ tại `localStorage` của trình duyệt, không lưu lên GitHub) để trò chuyện tự do với các Agent dựa trên dữ liệu thực tế.
- **Nguyên tắc Zero-Assumption:** Mọi con số đều trích xuất từ dữ liệu gốc trong `data/` và ghi rõ tệp nguồn.

## Chạy thử trên máy (Local)
```bash
python3 -m http.server 8080
```
Sau đó mở trình duyệt tại `http://localhost:8080`.

## Cập nhật dữ liệu Chatbot
Khi bạn thay đổi dữ liệu trong `data/` hoặc `agents/`, chạy lại lệnh sau trước khi commit:
```bash
python3 scripts/build_chatbot_bundle.py
```

## Đưa lên GitHub & bật GitHub Pages
1. Tạo repository mới trên GitHub (ví dụ: `hoang-cau-xanh365-chatbot`).
2. Kết nối và đẩy code từ thư mục dự án:
   ```bash
   git remote add origin https://github.com/<username>/<ten-repo>.git
   git branch -M main
   git push -u origin main
   ```
3. Trên GitHub, vào **Settings → Pages → Build and deployment**:
   - **Source:** `Deploy from a branch`
   - **Branch:** `main` / `/ (root)` → bấm **Save**.
4. Sau 1–2 phút, chatbot sẽ hoạt động tại `https://<username>.github.io/<ten-repo>/`.
