import json

with open('data/vinfast_inventory_20261109.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

records = data['all_records']
models = data['models_inventory']

md = []
md.append('# BÁO CÁO KIỂM KÊ & QUẢN TRỊ TỒN KHO XE MÁY ĐIỆN VINFAST')
md.append('**Hệ thống điều hành:** Hoàng Cầu & Xe Điện Xanh 365  ')
md.append('**Thời điểm ghi nhận:** Ngày 09/11/2026  ')
md.append('**Cơ quan phụ trách:** Phòng Kho vận & Chuỗi cung ứng phối hợp Phòng Kinh doanh Bán lẻ  ')
md.append('**Quy chuẩn áp dụng:** Nguyên tắc Zero-Assumption & Quy trình 4 bước AGENTS.md  ')
md.append('')
md.append('---')
md.append('')
md.append('## I. BẢNG TỔNG KẾT CHỈ HUY (EXECUTIVE SUMMARY)')
md.append('')
md.append('| Chỉ số nghiệp vụ | Giá trị ghi nhận thực tế | Diễn giải & Đánh giá vận hành |')
md.append('| :--- | :---: | :--- |')
md.append(f"| **Tổng số lượng tồn kho thực tế** | **{data['total_stock_units']:,} xe** | Tồn kho tại toàn bộ hệ thống kho vận và showroom Hoàng Cầu & Xanh 365 |")
md.append(f"| **Tổng số dòng xe quản lý** | **{data['total_models']} dòng xe** | Bao gồm cả xe đang kinh doanh, xe xả hàng và các model thế hệ mới |")
md.append(f"| **Tổng số SKU (Mẫu xe x Màu)** | **{data['total_skus']} SKU** | Danh mục quản trị chi tiết theo từng mã màu |")
md.append(f"| **Số SKU còn hàng trong kho** | **{data['in_stock_skus']} SKU** ({data['in_stock_skus']/data['total_skus']*100:.1f}%) | Phục vụ kinh doanh thực tế |")
md.append(f"| **Số SKU đã hết hàng (Tồn = 0)** | **{data['out_of_stock_skus']} SKU** ({data['out_of_stock_skus']/data['total_skus']*100:.1f}%) | Đang thiếu hụt hoặc model cũ đã dừng nhập |")
md.append(f"| **Tổng nhập kho trong 60 ngày** | **{data['total_inflows_60d']:,} xe** | Tốc độ nhập hàng phục vụ chuỗi |")
md.append(f"| **Tổng bán lẻ trong 60 ngày** | **{data['total_retail_60d']:,} xe** | Tốc độ tiêu thụ trực tiếp qua các showroom |")
md.append(f"| **Tổng bán sỉ trong 60 ngày** | **{data['total_wholesale_60d']:,} xe** | Xuất cho các đại lý liên kết / B2B |")
md.append('| **Tốc độ bán / Nhập ròng 60 ngày** | **+51 xe** | Bán ra (709 xe) vượt nhập vào (649 xe), giải phóng dần tồn kho |')
md.append('')
md.append('> [!IMPORTANT]')
md.append('> **3 KẾT LUẬN VẬN HÀNH CỐT LÕI TẠI THỜI ĐIỂM NGÀY 09/11/2026:**')
md.append('> 1. **Áp lực tồn kho tập trung cục bộ vào Feliz 2025:** Dòng `Feliz 2025` chiếm tới **356 xe (46.6% tổng tồn kho)**, trong đó riêng màu Đen (133 xe), Xanh Oliu (78 xe) và Trắng (75 xe).')
md.append('> 2. **Cháy hàng ở các dòng bán chạy nhất:** `EVO GRAND LITE+1` bán tới 121 xe/60 ngày nhưng hiện chỉ còn tồn vỏn vẹn **4 xe** (màu Đen và Trắng hết sạch hàng); `EVO LITE (MỚI)` bán 65 xe/60 ngày hiện chỉ còn **10 xe**.')
md.append('> 3. **Xe tồn đọng dài ngày (DSI > 200 - 500 ngày):** Cần chỉ đạo giải phóng gấp các lô `Feliz Neo` (509 ngày), `EVO Neo` (474 ngày), `EVO GRAND` (375 ngày), `EVO GRAND LITE` (378 ngày), `MOTIO` (292 ngày).')
md.append('')
md.append('---')
md.append('')
md.append('## II. BẢNG PHÂN BỔ TỒN KHO THEO DÒNG XE (XẾP HẠNG TỒN GIẢM DẦN)')
md.append('')
md.append('| STT | Mã dòng xe | Tên gọi phân loại | Số lượng tồn (xe) | Tỷ trọng tồn (%) | Nhập 60d (xe) | Bán lẻ 60d (xe) | Bán sỉ 60d (xe) | SKU còn hàng / Tổng SKU |')
md.append('| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |')

stt = 1
for m_code, info in models.items():
    share = (info['total_stock'] / data['total_stock_units']) * 100
    v_type_sample = info['items'][0]['vehicle_type'] if info['items'] else ''
    # Shorten type
    v_type_clean = v_type_sample.replace('Xe Gắn Máy Điện VINFAST ', '').replace('Xe Mô Tô Điện VINFAST ', '').replace('Xe đạp điện VINFAST ', '')
    md.append(f"| {stt} | **{m_code}** | {v_type_clean} | **{info['total_stock']:,}** | {share:.1f}% | {info['total_inflows_60d']} | {info['total_retail_60d']} | {info['total_wholesale_60d']} | {info['skus_in_stock']} / {len(info['items'])} |")
    stt += 1

md.append('')
md.append('---')
md.append('')
md.append('## III. BẢNG CHI TIẾT TỪNG SKU CÒN TỒN KHO THỰC TẾ (SỐ LƯỢNG TỒN > 0)')
md.append('')
md.append('| STT | Mã xe | Màu xe | Số lượng tồn | Nhập 60 ngày | Bán lẻ 60 ngày | Bán sỉ 60 ngày | Số ngày tồn TB | Tình trạng vận hành |')
md.append('| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |')

stt_sku = 1
# Sort in-stock items by stock desc, then code
in_stock_sorted = sorted([r for r in records if r['stock'] > 0], key=lambda x: (x['stock'], x['retail_60d']), reverse=True)

for r in in_stock_sorted:
    note = 'Bình thường'
    if r['avg_days_in_inventory'] >= 200:
        note = 'Cảnh báo tồn lâu (DSI > 200)'
    elif r['avg_days_in_inventory'] <= 15 and r['retail_60d'] > 0:
        note = 'Vòng quay siêu nhanh (Hot)'
    elif r['stock'] >= 30:
        note = 'Tồn kho tập trung lớn'
    md.append(f"| {stt_sku} | **{r['code']}** | {r['color']} | **{r['stock']}** | {r['inflows_60d']} | {r['retail_60d']} | {r['wholesale_60d']} | {r['avg_days_in_inventory']} ngày | {note} |")
    stt_sku += 1

md.append('')
md.append('---')
md.append('')
md.append('## IV. BẢNG DANH MỤC CÁC SKU ĐÃ HẾT HÀNG (TỒN KHO = 0)')
md.append('*(Cần đối chiếu với phòng Kinh doanh và Kế hoạch đặt hàng)*')
md.append('')
md.append('| STT | Mã xe | Loại xe chi tiết | Màu xe | Đã bán lẻ 60d | Ghi chú nhu cầu |')
md.append('| :---: | :--- | :--- | :--- | :---: | :--- |')

stt_zero = 1
zero_stock = [r for r in records if r['stock'] == 0]
for r in zero_stock:
    demand = 'Cần nhập bổ sung gấp (Cháy hàng)' if r['retail_60d'] > 0 else 'Tồn 0 / Không có biến động'
    md.append(f"| {stt_zero} | {r['code']} | {r['vehicle_type']} | {r['color']} | {r['retail_60d']} | {demand} |")
    stt_zero += 1

md_text = '\n'.join(md)
with open('data/VINFAST_INVENTORY_REPORT_20261109.md', 'w', encoding='utf-8') as f:
    f.write(md_text)

print('Generated data/VINFAST_INVENTORY_REPORT_20261109.md successfully.')
