# QUY TRÌNH ĐIỀU HÀNH 4 BƯỚC BẮT BUỘC
## ÁP DỤNG TRÊN TOÀN BỘ CÁC AGENT HOÀNG CẦU & XE ĐIỆN XANH 365

### ĐIỀU 1: NGUYÊN TẮC BẤT KHẢ XÂM PHẠM
1. Mọi tương tác nghiệp vụ giữa Giám đốc Kinh doanh (CCO) và 4 Trưởng phòng ban bắt buộc phải tuân theo luồng tuần tự:
   `Lệnh (Directive) -> Truy xuất & Kiểm tra thực địa -> Phân tích nguyên nhân -> Tổng hợp & Trình Chủ tịch`.
2. Không chấp nhận hiện tượng "báo cáo chay" hoặc suy diễn không có bằng chứng số liệu từ hệ thống ERP/DMS/CRM.

---

### ĐIỀU 2: CHI TIẾT CÁC BƯỚC VẬN HÀNH

#### BƯỚC 1: BAN HÀNH VÀ TIẾP NHẬN LỆNH
- **Đầu vào:** Chỉ thị của Chủ tịch hoặc sự cố vận hành phát sinh trong chuỗi.
- **Thực thi:** CCO phát hành Lệnh điều hành chuẩn hóa (Directive) tới từng Agent phòng ban:
  - `DIRECTIVE_ID`: Mã lệnh duy nhất (ví dụ: `DIR-2026-HCX-001`).
  - `TARGET_METRIC`: Chỉ số định lượng bắt buộc kiểm tra (ví dụ: Số xe tồn > 45 ngày; tỷ lệ pin hao hụt; tỷ lệ chốt deal xe điện).
  - `SCOPE`: Showroom cụ thể hoặc toàn bộ hệ thống Hoàng Cầu & Xe Điện Xanh 365.
  - `DEADLINE`: Hạn chót nộp báo cáo đối soát.

#### BƯỚC 2: TRUY XUẤT DỮ LIỆU & KIỂM TRA THỰC ĐỊA
- **Thực thi:** Agent phòng ban kích hoạt các công cụ đọc dữ liệu:
  - Kiểm tra số dư sổ sách trong database.
  - Đối chiếu với biên bản đếm thực tế tại xưởng/kho/showroom.
  - Phân loại dữ liệu hợp lệ và dữ liệu nghi vấn (ví dụ đơn cọc ảo, phiếu dịch vụ chưa hoàn tất, lỗi chẩn đoán pin sai).

#### BƯỚC 3: PHÂN TÍCH CHUYÊN SÂU
- **Thực thi:**
  - So sánh Target vs Actual (Độ lệch Variance %).
  - Phân tích nguyên nhân cốt lõi (5 Whys hoặc Root Cause Tree).
  - Đánh giá rủi ro tài chính, rủi ro an toàn kỹ thuật (đặc biệt đối với pin Lithium xe điện) và uy tín khách hàng.
  - Đưa ra khuyến nghị khắc phục ngắn hạn (trong 48h) và dài hạn (theo tháng/quý).

#### BƯỚC 4: TỔNG HỢP & BÁO CÁO TRÌNH CHỦ TỊCH
- **Thực thi:**
  - Các Agent nộp báo cáo về Giám đốc Kinh doanh.
  - CCO chạy quy trình kiểm tra chéo (Cross-check) phát hiện bất nhất giữa các phòng.
  - CCO biên tập Báo cáo Chiến lược Điều hành trình Chủ tịch HĐQT, tập trung vào: Bức tranh tổng thể, Rủi ro đọng vốn, Đề xuất hành động tức thì và Cam kết kết quả.
