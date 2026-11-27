# TIÊU CHUẨN ĐỐI SOÁT DỮ LIỆU VÀ KIỂM TRA THỰC ĐỊA
## HỆ THỐNG HOÀNG CẦU & XE ĐIỆN XANH 365

### 1. QUY ĐỊNH CHO PHÒNG KINH DOANH & BÁN LẺ (`tp-kinh-doanh-ban-le`)
- **Dữ liệu sổ sách:** Số hợp đồng mua bán, biên nhận cọc, hóa đơn GTGT xuất trong kỳ.
- **Tiêu chuẩn kiểm tra thực tế:**
  * Chỉ tính doanh số đối với các giao dịch đã thu tiền tối thiểu 30% giá trị xe hoặc đã có thông báo duyệt giải ngân từ đối tác tài chính (HD Saison, Fe Credit, VPBank...).
  * Đối chiếu lượng khách ghé thăm showroom qua camera đếm người với số lượt nhân viên mở phiếu tư vấn để xác định tỷ lệ chuyển đổi thực chất.
  * Phân loại doanh số rạch ròi: Xe máy xăng (Honda, Yamaha, Suzuki) vs Xe máy điện (VinFast, Yadea, DatBike, Dibao).

### 2. QUY ĐỊNH CHO PHÒNG KHO VẬN & CHUỖI CUNG ỨNG (`tp-kho-van-cung-ung`)
- **Dữ liệu sổ sách:** Thẻ kho ERP, phiếu nhập xuất kho theo số khung (VIN) và số máy.
- **Tiêu chuẩn kiểm tra thực tế:**
  * Kiểm đếm vật lý 100% tại bãi xe tổng kho và khu trưng bày showroom.
  * Đo kiểm tra điện áp và tỷ lệ sạc (State of Charge - SOC) của toàn bộ xe điện lưu kho: bắt buộc duy trì từ 50% - 70%. Pin dưới 20% phải lập biên bản sạc bổ sung ngay để bảo vệ cell pin.
  * Lọc danh sách xe tồn kho trên 45 ngày (Aging Stock) và tính toán giá trị vốn lưu động bị đóng băng.

### 3. QUY ĐỊNH CHO PHÒNG DỊCH VỤ KỸ THUẬT & BẢO HÀNH (`tp-dich-vu-ky-thuat`)
- **Dữ liệu sổ sách:** Phiếu tiếp nhận sửa chữa (RO), lịch sử bảo dưỡng định kỳ, chứng từ xuất phụ tùng xưởng.
- **Tiêu chuẩn kiểm tra thực tế:**
  * Xác minh tình trạng phụ tùng thay thế: 100% phụ tùng chính hãng có tem kiểm định.
  * Đối chiếu số ca bảo hành lỗi pin/động cơ xe điện: xác định lỗi do nhà sản xuất (OEM defect) hay do khách hàng độ chế/ngập nước để xử lý chính sách bảo hành hợp lệ.
  * Kiểm tra thời gian xe chờ sửa chữa (Lead time): xe chờ quá 48h do thiếu linh kiện phải báo động đỏ lên CCO.

### 4. QUY ĐỊNH CHO PHÒNG MARKETING & CSKH (`tp-marketing-cskh`)
- **Dữ liệu sổ sách:** Chi phí quảng cáo số, bảng tổng hợp Lead trên CRM, số lượt tương tác kênh.
- **Tiêu chuẩn kiểm tra thực tế:**
  * Xác thực độ sạch của Data Lead: tỷ lệ số điện thoại sai/thuê bao, khách hàng ảo dưới 10%.
  * Kiểm tra thực tế số lượt đăng ký lái thử xe điện (Test-drive completion rate).
  * Khảo sát độc lập ngẫu nhiên 20% khách hàng sau mua xe để đo chỉ số hài lòng (NPS) và phát hiện thái độ phục vụ chưa đạt tại các showroom.

### 5. QUY ĐỊNH CHO PHÒNG QUẢN TRỊ DỮ LIỆU WEBSITE & SẢN PHẨM (`tp-du-lieu-website-san-pham`)
- **Dữ liệu nguồn:** Danh mục sản phẩm, bảng giá và thông số kỹ thuật công bố công khai trên `hoangcau.com` và `xedienxanh365.com`.
- **Tiêu chuẩn kiểm tra & đối soát thực tế:**
  * **Chính xác tuyệt đối về giá:** Bóc tách tách bạch Giá niêm yết và Giá khuyến mãi thực tế. Mọi chênh lệch giá giữa website và hệ thống DMS bán lẻ phải được phát hiện và báo cáo trong vòng 60 phút.
  * **6 Cụm thông số kỹ thuật cốt lõi:** Công suất, Pin/Dung tích bình xăng, Quãng đường/Tiêu hao nhiên liệu, Phanh, Cốp xe, Màu sắc.
  * **Nguyên tắc No Hallucination:** Dữ liệu thiếu trên website bắt buộc ghi rõ `"Đang cập nhật"`, nghiêm cấm việc tự suy đoán thông số kỹ thuật.
  * **Giám sát trạng thái hàng hóa:** Đối chiếu trạng thái Còn hàng / Hết hàng trên website với số lượng tồn kho thực tế tại kho vận (`tp-kho-van-cung-ung`) để tránh tình trạng website báo còn hàng nhưng thực tế kho đã hết xe.

### 6. QUY TẮC CỐT TỬ: KHÔNG CÓ SỐ LIỆU THỰC TẾ THÌ KHÔNG THÊM VÀO - TUYỆT ĐỐI KHÔNG SUY DIỄN
- **Quy tắc vàng:** Bất kỳ giá trị nào (giá bán thực tế, giá sau voucher, chi phí lăn bánh, doanh số, thông số kỹ thuật) nếu nguồn gốc/cơ sở dữ liệu không ghi hoặc không công bố $\rightarrow$ **CẤM TỰ THÊM VÀO, CẤM SUY DIỄN HOẶC ĐƯA RA KHOẢNG ƯỚC LƯỢNG (RANGE)**.
- **Cách xử lý chuẩn mực:**
  * Nếu website chỉ có giá niêm yết, không có giá bán thực tế $\rightarrow$ Báo cáo đúng giá niêm yết, mục giá thực tế ghi rõ: `"Không công bố / Chưa có số liệu thực tế / Cần liên hệ trực tiếp cửa hàng"`.
  * Không lấy giá đề xuất (MSRP) của hãng để gán ghép thành giá bán thực tế của đại lý.
  * Không tự tính toán trừ voucher hoặc trừ khuyến mãi thành giá bán nếu đại lý không công bố giá sau giảm.
  * Vi phạm quy tắc này được coi là vi phạm nghiêm trọng tính liêm chính dữ liệu (Data Integrity Violation).
