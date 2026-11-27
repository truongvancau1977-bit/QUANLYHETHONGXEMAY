#!/usr/bin/env bash
# ==============================================================================
# HỆ THỐNG ĐIỀU HÀNH HOÀNG CẦU & XE ĐIỆN XANH 365
# AGENT: TRƯỞNG PHÒNG NGHIÊN CỨU THỊ TRƯỜNG & ĐỊNH HƯỚNG CHIẾN LƯỢC (tp-nghien-cuu-thi-truong-chien-luoc)
# CÔNG CỤ: RADAR GIÁM SÁT THỊ TRƯỜNG MIỀN NAM & CẢNH BÁO CẠNH TRANH
# ==============================================================================

set -euo pipefail

DATA_FILE="${1:-data/market_research_southern_intelligence.json}"

if [[ ! -f "$DATA_FILE" ]]; then
  echo "Error: File $DATA_FILE does not exist!"
  exit 1
fi

echo "================================================================================"
echo "[RADAR THỊ TRƯỜNG MIỀN NAM] BỘ PHẬN NGHIÊN CỨU THỊ TRƯỜNG & CHIẾN LƯỢC CẠNH TRANH"
echo "Hệ thống: Hoàng Cầu & Xe Điện Xanh 365"
echo "Thời điểm rà soát: $(date '+%Y-%m-%d %H:%M:%S')"
echo "Tệp dữ liệu thị trường: $DATA_FILE"
echo "Nguyên tắc: Zero-Assumption & 100% Nguồn dữ liệu kiểm chứng"
echo "================================================================================"
echo ""

echo "--- [1. SO SÁNH GIÁ ĐỐI ĐẦU VỚI THỊ TRƯỜNG (xe2banh.com)] ---"
jq -r '.sources_summary.specialized_press.tracked_models[] | 
  "[*] Model: " + .model + " (" + .category + ")" +
  "\n    - Giá đại lý thị trường: " + (.market_dealer_price_vnd|tostring) + " VND" +
  "\n    - Giá tại Hoàng Cầu:    " + (.hoangcau_price_vnd|tostring) + " VND" +
  "\n    - Độ lệch (Δ Giá):      " + (.price_gap_vnd|tostring) + " VND" +
  "\n    - Nguồn tham chiếu:     " + .source_url +
  "\n    - Ghi chú thực tế:      " + .note + "\n"' "$DATA_FILE"

echo "--- [2. ĐO LƯỜNG THANH KHOẢN & GIÁ XE CŨ TP.HCM (chotot.com)] ---"
jq -r '.sources_summary.classifieds_c2c.tracked_listings[] |
  "[*] Phân khúc: " + .model +
  "\n    - Mức giá cũ phổ biến:   " + .market_used_price_range_vnd + " VND" +
  "\n    - Tỷ lệ giữ giá:        " + (.retention_rate_percent|tostring) + "%" +
  "\n    - Độ thanh khoản:       " + .liquidity_rating + " (Bán trung bình trong " + (.average_days_to_sell|tostring) + " ngày)" +
  "\n    - Số tin đăng rà soát:  " + (.active_listings_count|tostring) + " tin tại " + .source_reference +
  "\n    - Nhận định thị trường: " + .insight + "\n"' "$DATA_FILE"

echo "--- [3. XU HƯỚNG MUA SẮM LINH PHỤ KIỆN TRÊN TMĐT (Shopee/Lazada/Tiki)] ---"
jq -r '.sources_summary.ecommerce_accessories.trending_categories[] |
  "[*] Nhóm phụ kiện: " + .category_name +
  "\n    - Doanh số bán ra: " + (.monthly_sold_units|tostring) + " đơn/tháng trên " + .top_platforms +
  "\n    - Khoảng giá bán:  " + .price_range_vnd + " VND" +
  "\n    - Hành vi tiêu dùng: " + .customer_behavior + "\n"' "$DATA_FILE"

echo "--- [4. RADAR BẮT SÓNG TRÀO LƯU GIỚI TRẺ MIỀN NAM (TikTok)] ---"
jq -r '.sources_summary.social_trends.trending_topics[] |
  "[*] Hashtag: " + .hashtag + " (" + .total_video_views + " lượt xem, tăng trưởng " + (.weekly_growth_percent|tostring) + "%/tuần)" +
  "\n    - Tâm lý / Sở thích: " + (.core_preference // .core_concern // "N/A") +
  "\n    - CẢNH BÁO HÀNH ĐỘNG:  " + .actionable_alert + "\n"' "$DATA_FILE"

echo "================================================================================"
echo "-> KẾT THÚC QUY TRÌNH BƯỚC 2: DỮ LIỆU ĐÃ SẴN SÀNG CHO PHÂN TÍCH & BÁO CÁO CCO"
echo "================================================================================"
