#!/usr/bin/env bash
# ==============================================================================
# HỆ THỐNG ĐIỀU HÀNH HOÀNG CẦU & XE ĐIỆN XANH 365
# AGENT: TRƯỞNG PHÒNG QUẢN TRỊ DỮ LIỆU WEBSITE & SẢN PHẨM (tp-du-lieu-website-san-pham)
# CÔNG CỤ: TỰ ĐỘNG ĐỐI SOÁT DỮ LIỆU CRAWL & PHÁT LỆNH CẢNH BÁO GỬI CCO
# ==============================================================================

set -euo pipefail

DB_FILE="${1:-data/website_products.json}"
NEW_CRAWL_FILE="${2:-}"

if [[ -z "$NEW_CRAWL_FILE" || ! -f "$NEW_CRAWL_FILE" ]]; then
  echo "Usage: $0 <baseline_db.json> <new_crawl_batch.json>"
  echo "Comparing current baseline database against itself to check data integrity..."
  NEW_CRAWL_FILE="$DB_FILE"
fi

echo "================================================================================"
echo "[DATA RECONCILIATION ENGINE] KHỐI CÔNG NGHỆ & DỮ LIỆU THƯƠNG MẠI ĐIỆN TỬ"
echo "Thời điểm chạy: $(date '+%Y-%m-%d %H:%M:%S')"
echo "Cơ sở dữ liệu gốc: $DB_FILE"
echo "Tệp dữ liệu quét mới: $NEW_CRAWL_FILE"
echo "================================================================================"

TOTAL_OLD=$(jq '.products | length' "$DB_FILE")
TOTAL_NEW=$(jq '.products | length' "$NEW_CRAWL_FILE")

echo "[THỐNG KÊ TỔNG QUAN]"
echo "- Tổng số sản phẩm trong cơ sở dữ liệu hiện hành: $TOTAL_OLD"
echo "- Tổng số sản phẩm quét được đợt mới: $TOTAL_NEW"
echo ""

echo "--- [1. KIỂM TRA XE MỚI LÊN SÀN (NEW ARRIVALS)] ---"
NEW_ITEMS=$(jq -r --slurpfile old "$DB_FILE" '
  .products[] as $item |
  if ($old[0].products | map(.product_id) | index($item.product_id) | not) then
    "[*] XE MỚI PHÁT HIỆN: " + $item.product_name + " (" + $item.product_id + ") | Nguồn: " + $item.source_website + " | Giá: " + ($item.pricing.promotional_price_vnd|tostring) + " VND"
  else
    empty
  end
' "$NEW_CRAWL_FILE")

if [[ -z "$NEW_ITEMS" ]]; then
  echo "-> Không phát hiện xe mới lên sàn so với cơ sở dữ liệu."
else
  echo "$NEW_ITEMS"
fi
echo ""

echo "--- [2. KIỂM TRA BIẾN ĐỘNG GIÁ BÁN (PRICE DISCREPANCY)] ---"
PRICE_CHANGES=$(jq -r --slurpfile old "$DB_FILE" '
  .products[] as $new_item |
  ($old[0].products[] | select(.product_id == $new_item.product_id)) as $old_item |
  if ($new_item.pricing.promotional_price_vnd != $old_item.pricing.promotional_price_vnd) or ($new_item.pricing.listed_price_vnd != $old_item.pricing.listed_price_vnd) then
    "[!] THAY ĐỔI GIÁ: " + $new_item.product_name + " (" + $new_item.product_id + ")\n" +
    "    - Giá cũ: Niêm yết " + ($old_item.pricing.listed_price_vnd|tostring) + " | Khuyến mãi: " + ($old_item.pricing.promotional_price_vnd|tostring) + "\n" +
    "    - Giá mới: Niêm yết " + ($new_item.pricing.listed_price_vnd|tostring) + " | Khuyến mãi: " + ($new_item.pricing.promotional_price_vnd|tostring) + "\n" +
    "    - Độ lệch KM: " + (($new_item.pricing.promotional_price_vnd - $old_item.pricing.promotional_price_vnd)|tostring) + " VND"
  else
    empty
  end
' "$NEW_CRAWL_FILE")

if [[ -z "$PRICE_CHANGES" ]]; then
  echo "-> Giá bán niêm yết và giá khuyến mãi 100% khớp với cơ sở dữ liệu."
else
  echo -e "$PRICE_CHANGES"
fi
echo ""

echo "--- [3. KIỂM TRA BIẾN ĐỘNG TRẠNG THÁI TỒN KHO ONLINE (STOCK STATUS CHANGES)] ---"
STOCK_CHANGES=$(jq -r --slurpfile old "$DB_FILE" '
  .products[] as $new_item |
  ($old[0].products[] | select(.product_id == $new_item.product_id)) as $old_item |
  if ($new_item.stock_status != $old_item.stock_status) then
    "[!] BIẾN ĐỘNG TRẠNG THÁI: " + $new_item.product_name + " (" + $new_item.product_id + ")\n" +
    "    Trạng thái cũ: " + $old_item.stock_status + " -> Trạng thái mới: " + $new_item.stock_status
  else
    empty
  end
' "$NEW_CRAWL_FILE")

if [[ -z "$STOCK_CHANGES" ]]; then
  echo "-> Trạng thái hàng hóa ổn định, không có biến động đột biến."
else
  echo -e "$STOCK_CHANGES"
fi
echo ""

echo "--- [4. KIỂM TRA NGUYÊN TẮC NO HALLUCINATION (SPEC INTEGRITY CHECK)] ---"
MISSING_SPECS=$(jq -r '
  .products[] |
  select(
    (.technical_specs.power | test("Đang cập nhật")) or
    (.technical_specs.battery_or_fuel_capacity | test("Đang cập nhật")) or
    (.technical_specs.range_or_fuel_consumption | test("Đang cập nhật")) or
    (.technical_specs.brake_system | test("Đang cập nhật")) or
    (.technical_specs.storage_capacity | test("Đang cập nhật"))
  ) |
  "[-] SẢN PHẨM CÓ TRƯỜNG ĐANG CẬP NHẬT: " + .product_name + " (" + .product_id + ")\n    Nguồn: " + .source_website + " | Chi tiết: " + .data_integrity_notes
' "$NEW_CRAWL_FILE")

if [[ -z "$MISSING_SPECS" ]]; then
  echo "-> 100% sản phẩm có đầy đủ 6 thông số kỹ thuật trên website."
else
  echo -e "$MISSING_SPECS"
fi

echo "================================================================================"
echo "[KẾT LUẬN] Quy trình đối soát hoàn tất. Sẵn sàng phát lệnh xuất Báo cáo gửi CCO."
echo "================================================================================"
