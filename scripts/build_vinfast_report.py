import json

with open('data/vinfast_pricing_master.json', 'r', encoding='utf-8') as f:
    db = json.load(f)

models = db['models']

md = []
md.append('# BẢNG TỔNG HỢP GIÁ NHẬP, TỶ LỆ LỢI NHUẬN, DÒNG XE & MÀU SẮC VINFAST')
md.append('**Hệ thống:** Hoàng Cầu & Xe Điện Xanh 365  ')
md.append('**Nguồn dữ liệu:** Bảng giá chiết khấu đại lý & Dữ liệu phân bổ thực tế VinFast  ')
md.append('**Quy chuẩn áp dụng:** Nguyên tắc Không suy diễn (Zero-Assumption) & Quy trình 4 bước AGENTS.md  ')
md.append('')
md.append('---')
md.append('')
md.append('## I. TỔNG QUAN CHÍNH SÁCH GIÁ & TỶ LỆ LỢI NHUẬN')
md.append('')
md.append('| Nhóm chính sách | Tỷ lệ CK đại lý (% Lợi nhuận trên giá NY) | Tỷ lệ sinh lời trên vốn (Markup on Cost) | Các dòng xe áp dụng | Ghi chú nghiệp vụ |')
md.append('| :--- | :---: | :---: | :--- | :--- |')
md.append('| **Nhóm Chiết khấu 7%** | **7.00%** | **7.53%** | Feliz 2025, Evo Premia, Evo Premia LTD, Evo Grand, Evo Grand II, Evo Grand +1, Evo Grand Lite, Evo Grand Lite +1, ZGO, ZGO HT, FLASH, FLASH HT, Amio, Amio HT, Amio S mới, Amio S2, Amio S2 HT | Nhóm dòng xe phổ thông, truyền thống và các phiên bản tiêu chuẩn. |')
md.append('| **Nhóm Chiết khấu 9%** | **9.00%** | **9.89%** | FLASH MAX mới, EVO LITE (MAX), EVO (MAX), Feliz II, Feliz II HT, KYO, KINET, VIPER, VIPER HT | Nhóm dòng xe phân khúc MAX, thế hệ mới và phân khúc cao cấp (KYO, KINET, VIPER). |')
md.append('| **Nhóm Dòng xe Mới** | *Chưa niêm yết* | *Chưa xác định* | FELIZ 2027 (Feliz động cơ OS), Rasad, Sadie, Evo Premia HT | Feliz 2027 có đơn giá nhập thực tế 23.180.000 đ/xe; các dòng Rasad, Sadie chưa có giá nhập chính thức. |')
md.append('')
md.append('> [!NOTE]')
md.append('> **Phát hiện đối soát thực địa quan trọng:**')
md.append('> 1. **FELIZ 2025:** Giá niêm yết 26.000.000 đ, tỷ lệ CK ghi 0.07 (7%), nhưng Giá CK Đại lý thực tế ghi nhận là **23.180.000 đ** (thay vì 24.180.000 đ nếu tính 7% thuần túy). Biên chênh lệch thực tế là 2.820.000 đ (tương đương 10.85% trên giá niêm yết).')
md.append('> 2. **FELIZ 2027:** Giá niêm yết và chiết khấu để trống, nhưng thành tiền phân bổ Xanh 365 là 69.540.000 đ cho 3 xe $\\rightarrow$ Đơn giá nhập thực tế là **23.180.000 đ/xe**.')
md.append('> 3. **Tổng đơn đặt hàng Xanh 365:** Tổng dòng trên bảng ghi 90 xe với 1.949.131.000 đ (trạng thái: KHÔNG ĐẠT TỈ LỆ). Khi tính thêm 12 xe FELIZ 2027 (278.160.000 đ) ở đầu bảng thì tổng cộng là **102 xe / 2.227.291.000 đ**.')
md.append('')
md.append('---')
md.append('')
md.append('## II. BẢNG TRA CỨU CHI TIẾT THEO DÒNG XE & ĐƠN GIÁ NHẬP VÀO')
md.append('')
md.append('| STT | Dòng xe | Giá niêm yết (VNĐ) | Tỷ lệ CK | Đơn giá nhập / CK Đại lý (VNĐ) | Lợi nhuận gộp danh định / xe (VNĐ) | Tỷ lệ Markup vốn (%) | Số lượng màu | Trạng thái sản xuất chính |')
md.append('| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |')

stt = 1
for m in models:
    lp_str = f"{m['listed_price_vnd']:,} đ" if m['listed_price_vnd'] else 'Chưa niêm yết'
    disc_str = m['discount_percent'] if m['discount_percent'] else 'Chưa công bố'
    dp_str = f"{m['dealer_import_price_vnd']:,} đ" if m['dealer_import_price_vnd'] else 'Chưa có giá'
    gp_str = f"{m['nominal_gross_profit_per_unit_vnd']:,} đ" if m['nominal_gross_profit_per_unit_vnd'] else '-'
    markup_str = f"{m['markup_on_cost_percent']}%" if m['markup_on_cost_percent'] else '-'
    
    statuses = set(c['classification'] for c in m['colors'])
    status_summary = ', '.join(statuses)
    
    md.append(f"| {stt} | **{m['model_name']}** | {lp_str} | {disc_str} | **{dp_str}** | {gp_str} | {markup_str} | {len(m['colors'])} | {status_summary} |")
    stt += 1

md.append('')
md.append('---')
md.append('')
md.append('## III. DANH MỤC CHI TIẾT TỪNG MÀU SẮC, MÃ SẢN PHẨM (SKU) & TỒN THỰC ĐỊA')
md.append('')

for m in models:
    lp_str = f"{m['listed_price_vnd']:,} đ" if m['listed_price_vnd'] else 'Chưa công bố'
    dp_str = f"{m['dealer_import_price_vnd']:,} đ" if m['dealer_import_price_vnd'] else 'Chưa có giá'
    disc_str = m['discount_percent'] if m['discount_percent'] else 'Chưa có'
    
    md.append(f"### {m['model_name']}")
    md.append(f"- **Giá niêm yết:** {lp_str} | **Tỷ lệ chiết khấu:** {disc_str} | **Đơn giá nhập (Giá CK đại lý):** {dp_str}")
    if m['pricing_notes']:
        md.append(f"> [!WARNING] {m['pricing_notes']}")
    md.append('')
    md.append('| STT | Màu xe | Mã sản phẩm (SKU) | Phân loại trạng thái | Tồn Trương Lâm Đồng | Đặt hàng Xanh 365 | Thành tiền (VNĐ) |')
    md.append('| :---: | :--- | :--- | :--- | :---: | :---: | :---: |')
    
    c_idx = 1
    for c in m['colors']:
        inv_str = c['inventory_truong_lam_dong'] if c['inventory_truong_lam_dong'] and c['inventory_truong_lam_dong'] != '-' else '-'
        alloc_str = f"{c['allocated_qty']}" if c['allocated_qty'] > 0 else '-'
        amt_str = f"{c['allocated_amount_vnd']:,} đ" if c['allocated_amount_vnd'] > 0 else '-'
        sku_val = c['sku'] if c['sku'] else 'Chưa cấp mã'
        md.append(f"| {c_idx} | {c['color_name']} | `{sku_val}` | {c['classification']} | {inv_str} | {alloc_str} | {amt_str} |")
        c_idx += 1
    md.append('')

md_text = '\n'.join(md)
with open('data/VINFAST_CATALOG_PRICING_POLICY.md', 'w', encoding='utf-8') as f:
    f.write(md_text)
print('Generated data/VINFAST_CATALOG_PRICING_POLICY.md successfully.')
