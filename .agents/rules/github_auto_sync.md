# QUY TẮC TỰ ĐỘNG ĐỒNG BỘ GITHUB
## ÁP DỤNG KHI NGƯỜI DÙNG RA LỆNH CẬP NHẬT LÊN GITHUB

Khi người dùng yêu cầu:
- "Cập nhật lên GitHub" / "Đẩy lên GitHub" / "Push lên GitHub" / "Sync GitHub"
- Hoặc yêu cầu chỉnh sửa dữ liệu, giao diện chatbot, agent rồi "cập nhật lên GitHub"

Agent bắt buộc thực hiện tuần tự:
1. Thực hiện các chỉnh sửa được yêu cầu (nếu có) trong `data/`, `agents/`, `index.html`, `styles.css`, `app.js`.
2. Chạy lệnh đồng bộ chuẩn:
   ```bash
   ./scripts/sync_github.sh "<mô tả ngắn gọn nội dung cập nhật>"
   ```
   Lệnh này sẽ tự động chạy `python3 scripts/build_chatbot_bundle.py`, `git add -A`, `git commit`, và `git push -u origin main`.
3. Báo cáo lại cho người dùng mã commit mới nhất (`git log -1 --oneline`) và trạng thái push.
