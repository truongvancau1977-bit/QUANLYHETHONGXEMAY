import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE


def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Color Palette
    DARK_NAVY = RGBColor(16, 37, 66)       # #102542 Primary Executive Dark
    DEEP_BLUE = RGBColor(27, 73, 101)      # #1B4965 Header Blue
    ACCENT_BLUE = RGBColor(44, 122, 123)   # Teal Accent
    CARD_BG = RGBColor(245, 247, 250)      # Light Gray Card
    ALERT_RED = RGBColor(197, 48, 48)      # Warning Red
    ALERT_RED_BG = RGBColor(254, 235, 235) # Light Red Card
    PROFIT_GREEN = RGBColor(40, 116, 73)   # Emerald Profit
    PROFIT_GREEN_BG = RGBColor(235, 247, 238)
    TEXT_DARK = RGBColor(33, 37, 41)
    TEXT_MUTED = RGBColor(108, 117, 125)
    WHITE = RGBColor(255, 255, 255)
    GOLD_ACCENT = RGBColor(214, 158, 46)

    blank_slide_layout = prs.slide_layouts[6]

    def add_header(slide, title_text, category_text="HỆ THỐNG XE MÁY HOÀNG CẦU - BÁO CÁO KIỂM SOÁT TÀI CHÍNH QUẢN TRỊ 2026"):
        header_shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.1))
        header_shape.fill.solid()
        header_shape.fill.fore_color.rgb = DARK_NAVY
        header_shape.line.fill.background()

        cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.12), Inches(11.7), Inches(0.3))
        cat_tf = cat_box.text_frame
        cat_tf.word_wrap = True
        cat_p = cat_tf.paragraphs[0]
        cat_p.text = category_text.upper()
        cat_p.font.size = Pt(10)
        cat_p.font.bold = True
        cat_p.font.color.rgb = GOLD_ACCENT

        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.38), Inches(11.7), Inches(0.6))
        title_tf = title_box.text_frame
        title_tf.word_wrap = True
        title_p = title_tf.paragraphs[0]
        title_p.text = title_text
        title_p.font.size = Pt(20)
        title_p.font.bold = True
        title_p.font.color.rgb = WHITE

        footer_box = slide.shapes.add_textbox(Inches(0.8), Inches(7.1), Inches(11.7), Inches(0.3))
        ft_tf = footer_box.text_frame
        ft_p = ft_tf.paragraphs[0]
        ft_p.text = "Ban Kiểm Soát & CCO Điều Hành | Tuyệt đối không suy diễn số liệu | Báo cáo trình Chủ tịch HĐQT"
        ft_p.font.size = Pt(9)
        ft_p.font.color.rgb = TEXT_MUTED

    def add_card(slide, left, top, width, height, bg_color=CARD_BG, border_color=None):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        if border_color:
            card.line.color.rgb = border_color
            card.line.width = Pt(1.5)
        else:
            card.line.fill.background()
        return card

    # ==========================================
    # SLIDE 1: TITLE SLIDE
    # ==========================================
    s1 = prs.slides.add_slide(blank_slide_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = DARK_NAVY
    bg1.line.fill.background()

    add_card(s1, Inches(1.2), Inches(1.2), Inches(10.933), Inches(5.1), bg_color=RGBColor(24, 49, 83))

    t_box = s1.shapes.add_textbox(Inches(1.6), Inches(1.6), Inches(10.1), Inches(2.2))
    tf = t_box.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = "HỆ THỐNG PHÂN PHỐI XE MÁY & XE ĐIỆN HOÀNG CẦU"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = GOLD_ACCENT

    p1 = tf.add_paragraph()
    p1.text = "BÁO CÁO THẨM ĐỊNH KẾT QUẢ KINH DOANH QUẢN TRỊ NĂM 2026"
    p1.font.size = Pt(26)
    p1.font.bold = True
    p1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = "Bóc tách Bức tranh Lợi nhuận Thực tế - Nhận diện Lỗ hổng Thất thoát & Sai sót Kỹ thuật Kế toán"
    p2.font.size = Pt(14)
    p2.font.color.rgb = RGBColor(200, 220, 240)

    info_box = s1.shapes.add_textbox(Inches(1.6), Inches(4.2), Inches(10.1), Inches(1.6))
    itf = info_box.text_frame
    itf.word_wrap = True

    ip1 = itf.paragraphs[0]
    ip1.text = "• Cấp đệ trình: Kính trình Chủ tịch Hội đồng Quản trị / Ban Tổng Giám đốc"
    ip1.font.size = Pt(12)
    ip1.font.color.rgb = WHITE

    ip2 = itf.add_paragraph()
    ip2.text = "• Đơn vị bị soát xét: Công ty TNHH Ô Tô Xe Máy Hoàng Cầu (Đ/c: 196 Nguyễn Trãi, Dĩ An, Bình Dương / TP.HCM)"
    ip2.font.size = Pt(12)
    ip2.font.color.rgb = WHITE

    ip3 = itf.add_paragraph()
    ip3.text = "• Người lập báo cáo gốc: Kế toán Lê Thị Huệ | Người thẩm tra: CCO & Ban Kiểm Soát Điều Hành"
    ip3.font.size = Pt(12)
    ip3.font.color.rgb = WHITE

    ip4 = itf.add_paragraph()
    ip4.text = "• Nguyên tắc thẩm tra: 100% Số liệu thực tế - Đối soát chéo 4 chiều - Không suy diễn cảm tính"
    ip4.font.size = Pt(12)
    ip4.font.color.rgb = GOLD_ACCENT

    # ==========================================
    # SLIDE 2: EXECUTIVE SUMMARY - TỔNG QUAN HIỆU QUẢ
    # ==========================================
    s2 = prs.slides.add_slide(blank_slide_layout)
    add_header(s2, "TỔNG QUAN KẾT QUẢ KINH DOANH: 'MỘT CÂY GÁNH BA CÂY CỎ'")

    metrics = [
        ("TỔNG DOANH THU", "197.7 TỶ", "Xe máy: 176.5 tỷ | Phụ tùng: 15.77 tỷ", ACCENT_BLUE, CARD_BG),
        ("SẢN LƯỢNG XE BÁN", "5.633 XE", "Bán sỉ: 3.782 xe (67%) | Bán lẻ: 1.851 xe", DEEP_BLUE, CARD_BG),
        ("LỢI NHUẬN SAU THUẾ", "13.53 TỶ", "Đã trừ 184,8tr thuế TNDN (HC8: 13.90 tỷ)", PROFIT_GREEN, PROFIT_GREEN_BG),
        ("TỒN KHO & LÃI VAY", "31.4 TỶ TỒN", "Lãi vay ngốn 2.44 tỷ VNĐ sau 9 tháng", ALERT_RED, ALERT_RED_BG),
    ]

    for i, (m_title, m_val, m_sub, col, bg_col) in enumerate(metrics):
        left = Inches(0.8 + i * 2.98)
        add_card(s2, left, Inches(1.3), Inches(2.8), Inches(1.6), bg_color=bg_col, border_color=col)
        tb = s2.shapes.add_textbox(left + Inches(0.15), Inches(1.35), Inches(2.5), Inches(1.5))
        tf = tb.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = m_title
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = col

        p = tf.add_paragraph()
        p.text = m_val
        p.font.size = Pt(22)
        p.font.bold = True
        p.font.color.rgb = col

        p = tf.add_paragraph()
        p.text = m_sub
        p.font.size = Pt(9)
        p.font.color.rgb = TEXT_DARK

    add_card(s2, Inches(0.8), Inches(3.1), Inches(5.7), Inches(3.8))
    tb_l = s2.shapes.add_textbox(Inches(1.0), Inches(3.2), Inches(5.3), Inches(3.6))
    tfl = tb_l.text_frame
    tfl.word_wrap = True

    p = tfl.paragraphs[0]
    p.text = "SỰ LỆCH PHA CỰC ĐOAN GIỮA CÁC ĐIỂM BÁN"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = DEEP_BLUE

    points_l = [
        ("• Showroom HC8 (Trụ cột độc nhất):", " Mang lại 13,90 tỷ LNST (14,08 tỷ LNTT), gánh toàn bộ lợi nhuận công ty nhờ đầu mối bán sỉ."),
        ("• Cửa hàng HC9 (Mấp mé hòa vốn):", " Cả 9 tháng chỉ lãi vỏn vẹn 165,8 triệu VNĐ. 6/9 tháng bị lỗ ròng, sống nhờ hoa hồng trả góp."),
        ("• Cửa hàng HC11 (Báo động đỏ):", " Lỗ lũy kế -325,8 triệu VNĐ. Bị lỗ liên tiếp suốt từ Tháng 4 đến Tháng 9."),
        ("• Cửa hàng HC4 (Báo động đỏ):", " Lỗ lũy kế -205,6 triệu VNĐ. Lỗ liên tục trong 6 tháng đầu năm do doanh số quá thấp."),
        ("► KẾT LUẬN KIỂM SOÁT:", " 3/4 cửa hàng đang lỗ hoặc không có lãi; toàn bộ hệ thống sống dựa vào mảng bán sỉ tại HC8!")
    ]
    for bold_txt, norm_txt in points_l:
        p = tfl.add_paragraph()
        run1 = p.add_run()
        run1.text = bold_txt
        run1.font.bold = True
        run1.font.size = Pt(10.5)
        run1.font.color.rgb = ALERT_RED if "Lỗ" in bold_txt or "Báo động" in bold_txt else DARK_NAVY
        run2 = p.add_run()
        run2.text = norm_txt
        run2.font.size = Pt(10)
        run2.font.color.rgb = TEXT_DARK

    add_card(s2, Inches(6.8), Inches(3.1), Inches(5.7), Inches(3.8), bg_color=ALERT_RED_BG, border_color=ALERT_RED)
    tb_r = s2.shapes.add_textbox(Inches(7.0), Inches(3.2), Inches(5.3), Inches(3.6))
    tfr = tb_r.text_frame
    tfr.word_wrap = True

    p = tfr.paragraphs[0]
    p.text = "4 LỖ HỔNG TÀI CHÍNH CỐT TỬ CẦN XỬ LÝ GẤP"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = ALERT_RED

    points_r = [
        ("1. Chi phí tiếp khách bất thường:", " Gần 3 tỷ VNĐ (2.911.024.921 đ) tại HC8. Tháng nào cũng chi 300 - 760 triệu. Nguy cơ bị cơ quan Thuế xuất toán 100%."),
        ("2. Bẫy tồn kho & Lãi vay:", " Tồn kho xe tăng vọt từ 22,6 tỷ lên 32,9 tỷ VNĐ. Tiền lãi ngân hàng ngốn 332 triệu/tháng (lũy kế 2,44 tỷ)."),
        ("3. Mặt bằng tăng giá 42.8%:", " Tiền thuê showroom tăng vọt từ tháng 4 (từ 247tr lên 353tr/tháng) bóp nghẹt các cửa hàng con."),
        ("4. Bán sỉ nội bộ bị âm vốn:", " Tháng 8 bán sỉ cho TMHC âm -107,9 triệu VNĐ; bán sỉ phụ tùng âm 4 tháng liên tiếp.")
    ]
    for bold_txt, norm_txt in points_r:
        p = tfr.add_paragraph()
        run1 = p.add_run()
        run1.text = bold_txt
        run1.font.bold = True
        run1.font.size = Pt(10.5)
        run1.font.color.rgb = ALERT_RED
        run2 = p.add_run()
        run2.text = norm_txt
        run2.font.size = Pt(10)
        run2.font.color.rgb = TEXT_DARK

    # ==========================================
    # SLIDE 3: BÓC TÁCH CƠ CẤU DOANH THU & SẢN LƯỢNG
    # ==========================================
    s3 = prs.slides.add_slide(blank_slide_layout)
    add_header(s3, "BÓC TÁCH SẢN LƯỢNG XE BÁN (5.633 XE) & CƠ CẤU DOANH THU")

    add_card(s3, Inches(0.8), Inches(1.3), Inches(7.5), Inches(5.6))
    tb3 = s3.shapes.add_textbox(Inches(1.0), Inches(1.4), Inches(7.1), Inches(5.3))
    tf3 = tb3.text_frame
    tf3.word_wrap = True

    p = tf3.paragraphs[0]
    p.text = "CƠ CẤU SẢN LƯỢNG TIÊU THỤ THEO TỪNG CỬA HÀNG"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = DEEP_BLUE

    rows, cols = 8, 6
    table_shape = s3.shapes.add_table(rows, cols, Inches(1.0), Inches(1.9), Inches(7.1), Inches(4.7))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(2.7)
    tbl.columns[1].width = Inches(0.85)
    tbl.columns[2].width = Inches(0.85)
    tbl.columns[3].width = Inches(0.85)
    tbl.columns[4].width = Inches(0.85)
    tbl.columns[5].width = Inches(1.0)

    data_units = [
        ["Phân khúc Sản phẩm", "HC8", "HC9", "HC11", "HC4", "Cộng"],
        ["1. Bán lẻ Yamaha, Xe điện", "312", "179", "315", "349", "1.155"],
        ["2. Bán lẻ xe hãng khác", "385", "189", "44", "0", "618"],
        ["3. Bán lẻ xe nhập khẩu", "40", "35", "3", "0", "78"],
        ["► TỔNG BÁN LẺ", "737", "403", "362", "349", "1.851"],
        ["4. Bán sỉ cho TMHC", "535", "0", "0", "25", "560"],
        ["5. Bán sỉ Doanh nghiệp khác", "3.173", "9", "5", "35", "3.222"],
        ["► TỔNG SẢN LƯỢNG XE BÁN", "4.445", "412", "367", "409", "5.633"]
    ]

    for r_idx, row in enumerate(data_units):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.text = val
            cp = cell.text_frame.paragraphs[0]
            cp.font.size = Pt(9.5)
            if r_idx == 0:
                cp.font.bold = True
                cp.font.color.rgb = WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = DARK_NAVY
            elif r_idx in [4, 7]:
                cp.font.bold = True
                cp.font.color.rgb = DARK_NAVY
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(230, 240, 250)
            else:
                cp.font.color.rgb = TEXT_DARK

    add_card(s3, Inches(8.6), Inches(1.3), Inches(3.9), Inches(5.6))
    tb3_r = s3.shapes.add_textbox(Inches(8.8), Inches(1.4), Inches(3.5), Inches(5.3))
    tf3_r = tb3_r.text_frame
    tf3_r.word_wrap = True

    p = tf3_r.paragraphs[0]
    p.text = "BẢN CHẤT DÒNG TIỀN DOANH THU"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = DEEP_BLUE

    points_rev = [
        ("• Bán sỉ áp đảo doanh thu:", " Mảng bán sỉ xe cho khách ngoài mang lại 90,1 tỷ VNĐ và bán sỉ cho TMHC mang lại 27,9 tỷ VNĐ. Tổng bán sỉ đạt 118 tỷ (chiếm 66.8% doanh thu xe)."),
        ("• Bán lẻ xe đóng góp 58,4 tỷ:", " Xe Yamaha/Xe điện đạt 38,9 tỷ, xe hãng khác 16,4 tỷ, xe nhập khẩu 3,1 tỷ."),
        ("• Biên lãi gộp bán lẻ vs Bán sỉ:", "\n  - Lãi gộp xe bán lẻ: 1,5 - 4,8 triệu/xe tùy tháng.\n  - Lãi gộp bán sỉ: 2,5 - 8,9 triệu/xe tại HC8 (do ăn chênh lệch giá lô lớn)."),
        ("• Năng lực bán lẻ HC11 & HC4:", " Bán bình quân chỉ hơn 1 xe/ngày/cửa hàng. Doanh số quá mỏng không đủ trang trải chi phí vận hành cố định.")
    ]
    for bold_txt, norm_txt in points_rev:
        p = tf3_r.add_paragraph()
        run1 = p.add_run()
        run1.text = bold_txt
        run1.font.bold = True
        run1.font.size = Pt(10)
        run1.font.color.rgb = DARK_NAVY
        run2 = p.add_run()
        run2.text = norm_txt
        run2.font.size = Pt(9.5)
        run2.font.color.rgb = TEXT_DARK

    # ==========================================
    # SLIDE 4: PHÂN TÍCH LÃI LỖ THEO TỪNG CỬA HÀNG
    # ==========================================
    s4 = prs.slides.add_slide(blank_slide_layout)
    add_header(s4, "SO SÁNH HIỆU QUẢ KINH DOANH GIỮA 4 CỬA HÀNG (P&L PER STORE)")

    stores_data = [
        {
            "name": "SHOWROOM HC8",
            "tag": "TRỤ CỘT TOÀN CHUỖI",
            "tag_col": PROFIT_GREEN,
            "bg": PROFIT_GREEN_BG,
            "units": "4.445 xe (79%)",
            "rev": "154,08 tỷ VNĐ",
            "gross_profit": "22,60 tỷ VNĐ",
            "opex": "11,16 tỷ VNĐ",
            "interest": "1,26 tỷ VNĐ",
            "ebt": "14,08 tỷ (LNST: 13,90 tỷ)",
            "status": "Lãi ròng vững chắc nhờ bán sỉ quy mô lớn (lưu ý: kế toán quên trừ 184,8tr thuế TNDN ở cột tổng)"
        },
        {
            "name": "CỬA HÀNG HC9",
            "tag": "MẤP MÉ HÒA VỐN",
            "tag_col": GOLD_ACCENT,
            "bg": CARD_BG,
            "units": "412 xe (7.3%)",
            "rev": "18,58 tỷ VNĐ",
            "gross_profit": "2,82 tỷ VNĐ",
            "opex": "2,46 tỷ VNĐ",
            "interest": "656,8 triệu VNĐ",
            "ebt": "+165,8 triệu VNĐ",
            "status": "6/9 tháng bị lỗ ròng, sống sót hoàn toàn nhờ 449 triệu hoa hồng trả góp"
        },
        {
            "name": "CỬA HÀNG HC11",
            "tag": "LỖ RÒNG BÁO ĐỘNG",
            "tag_col": ALERT_RED,
            "bg": ALERT_RED_BG,
            "units": "367 xe (6.5%)",
            "rev": "17,95 tỷ VNĐ",
            "gross_profit": "2,28 tỷ VNĐ",
            "opex": "2,32 tỷ VNĐ",
            "interest": "383,9 triệu VNĐ",
            "ebt": "-325,8 triệu VNĐ",
            "status": "Lỗ triền miên từ T4 đến T9 (trung bình lỗ 80-140 tr/tháng) do tiền thuê tăng"
        },
        {
            "name": "CỬA HÀNG HC4",
            "tag": "LỖ RÒNG BÁO ĐỘNG",
            "tag_col": ALERT_RED,
            "bg": ALERT_RED_BG,
            "units": "409 xe (7.2%)",
            "rev": "7,07 tỷ VNĐ",
            "gross_profit": "797,7 triệu VNĐ",
            "opex": "913,0 triệu VNĐ",
            "interest": "140,2 triệu VNĐ",
            "ebt": "-205,6 triệu VNĐ",
            "status": "Lỗ nặng 6 tháng đầu năm, lợi nhuận gộp không đủ bù chi phí mặt bằng và lương"
        }
    ]

    for i, st in enumerate(stores_data):
        left = Inches(0.8 + i * 2.98)
        add_card(s4, left, Inches(1.3), Inches(2.8), Inches(5.6), bg_color=st["bg"], border_color=st["tag_col"])
        tb = s4.shapes.add_textbox(left + Inches(0.12), Inches(1.4), Inches(2.56), Inches(5.4))
        tf = tb.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = st["name"]
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = DARK_NAVY

        p = tf.add_paragraph()
        p.text = st["tag"]
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = st["tag_col"]

        rows_info = [
            ("Sản lượng:", st["units"]),
            ("Doanh thu:", st["rev"]),
            ("Lợi nhuận gộp:", st["gross_profit"]),
            ("Chi phí OPEX:", st["opex"]),
            ("Chi phí Lãi vay:", st["interest"]),
            ("LỢI NHUẬN TRƯỚC THUẾ:", st["ebt"]),
        ]
        for lbl, v in rows_info:
            p = tf.add_paragraph()
            run1 = p.add_run()
            run1.text = lbl + " "
            run1.font.size = Pt(9.5)
            run1.font.bold = True if "LỢI NHUẬN" in lbl else False
            run2 = p.add_run()
            run2.text = v
            run2.font.size = Pt(10 if "LỢI NHUẬN" in lbl else 9.5)
            run2.font.bold = True
            run2.font.color.rgb = st["tag_col"] if "LỢI NHUẬN" in lbl else DARK_NAVY

        p = tf.add_paragraph()
        p.text = "Nhận định nghiệp vụ:"
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = DARK_NAVY

        p = tf.add_paragraph()
        p.text = st["status"]
        p.font.size = Pt(9)
        p.font.color.rgb = TEXT_DARK

    # ==========================================
    # SLIDE 5: ĐIỂM SÁNG: MỎ VÀNG DỊCH VỤ, PHỤ TÙNG & TRẢ GÓP
    # ==========================================
    s5 = prs.slides.add_slide(blank_slide_layout)
    add_header(s5, "ĐIỂM SÁNG LỢI NHUẬN: DỊCH VỤ XƯỞNG, PHỤ TÙNG & HOA HỒNG TRẢ GÓP")

    sections = [
        {
            "title": "1. MỎ VÀNG TRẢ GÓP: 1.042 TỶ ĐỒNG",
            "subtitle": "Kênh mang lại dòng tiền tươi cực lớn",
            "stats": [
                ("Tổng hoa hồng thu về:", "1.042.911.422 VNĐ"),
                ("HD Saison đóng góp:", "441,8 triệu VNĐ (42.4%)"),
                ("Home Credit đóng góp:", "421,6 triệu VNĐ (40.4%)"),
                ("Jaccs đóng góp:", "174,1 triệu VNĐ (16.7%)"),
            ],
            "insight": "Đặc biệt tại HC9: Bán chỉ 412 xe nhưng thu về 449,8 triệu hoa hồng trả góp (bằng 93% HC8). Khách hàng khu vực này có nhu cầu trả góp cực lớn, là phao cứu sinh giúp HC9 không bị lỗ nặng."
        },
        {
            "title": "2. LỢI NHUẬN PHỤ TÙNG: 3.132 TỶ ĐỒNG",
            "subtitle": "Biên lợi nhuận gộp cao và ổn định (19.9%)",
            "stats": [
                ("Tổng doanh thu phụ tùng:", "15,77 tỷ VNĐ"),
                ("Lợi nhuận gộp mang về:", "3,132 tỷ VNĐ"),
                ("Bán lẻ phụ tùng Yamaha/Yadea:", "1,637 tỷ VNĐ"),
                ("Phụ kiện (Nón, Định vị, TT):", "923,8 triệu VNĐ"),
            ],
            "insight": "Mảng bán lẻ phụ tùng và phụ kiện có biên lợi nhuận rất tốt (20 - 45%). Cần nhân rộng mô hình bán combo định vị + nón bảo hiểm + phụ kiện sang tất cả các showroom để gia tăng lợi nhuận trên mỗi đầu xe."
        },
        {
            "title": "3. DỊCH VỤ KỸ THUẬT: 1.621 TỶ ĐỒNG",
            "subtitle": "Chi phí vốn thấp, tỷ suất lợi nhuận cao",
            "stats": [
                ("Tổng doanh thu dịch vụ:", "1,82 tỷ VNĐ"),
                ("Lợi nhuận thuần mang về:", "1,621 tỷ VNĐ (89%)"),
                ("Doanh thu công thợ sửa chữa:", "826,8 triệu VNĐ"),
                ("Vệ sinh kim phun, buồng đốt:", "568,5 triệu VNĐ"),
            ],
            "insight": "Dịch vụ xưởng hầu như không tốn giá vốn hàng bán (chỉ tốn dung dịch vệ sinh và công thợ). Dịch vụ vệ sinh buồng đốt mang lại tới 568 triệu đồng lãi gộp, là dịch vụ gia tăng giá trị xuất sắc."
        }
    ]

    for i, sec in enumerate(sections):
        left = Inches(0.8 + i * 3.98)
        add_card(s5, left, Inches(1.3), Inches(3.8), Inches(5.6), bg_color=CARD_BG, border_color=ACCENT_BLUE)
        tb = s5.shapes.add_textbox(left + Inches(0.15), Inches(1.4), Inches(3.5), Inches(5.4))
        tf = tb.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = sec["title"]
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = DEEP_BLUE

        p = tf.add_paragraph()
        p.text = sec["subtitle"]
        p.font.size = Pt(9.5)
        p.font.color.rgb = TEXT_MUTED

        for lbl, v in sec["stats"]:
            p = tf.add_paragraph()
            run1 = p.add_run()
            run1.text = lbl + " "
            run1.font.size = Pt(9.5)
            run2 = p.add_run()
            run2.text = v
            run2.font.size = Pt(10)
            run2.font.bold = True
            run2.font.color.rgb = PROFIT_GREEN if "Tổng" in lbl or "Lợi nhuận" in lbl else DARK_NAVY

        p = tf.add_paragraph()
        p.text = "Ý nghĩa quản trị:"
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = DARK_NAVY

        p = tf.add_paragraph()
        p.text = sec["insight"]
        p.font.size = Pt(9)
        p.font.color.rgb = TEXT_DARK

    # ==========================================
    # SLIDE 6: BÁO ĐỘNG ĐỎ 1: CHI PHÍ TIẾP KHÁCH GẦN 3 TỶ VNĐ
    # ==========================================
    s6 = prs.slides.add_slide(blank_slide_layout)
    add_header(s6, "BÁO ĐỘNG ĐỎ 1: 'CHI PHÍ TIẾP KHÁCH' GẦN 3 TỶ VNĐ TẠI SHOWROOM HC8")

    add_card(s6, Inches(0.8), Inches(1.3), Inches(5.7), Inches(5.6), bg_color=ALERT_RED_BG, border_color=ALERT_RED)
    tb6_l = s6.shapes.add_textbox(Inches(1.0), Inches(1.4), Inches(5.3), Inches(5.4))
    tf6_l = tb6_l.text_frame
    tf6_l.word_wrap = True

    p = tf6_l.paragraphs[0]
    p.text = "DIỄN BIẾN CHI PHÍ TIẾP KHÁCH TẠI HC8 QUA CÁC THÁNG"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = ALERT_RED

    months_guest = [
        ("Tháng 01/2026:", "500.000.000 VNĐ"),
        ("Tháng 02/2026:", "761.059.259 VNĐ (Kỷ lục)"),
        ("Tháng 03/2026:", "300.000.000 VNĐ"),
        ("Tháng 04/2026:", "312.157.280 VNĐ"),
        ("Tháng 05/2026:", "36.819.043 VNĐ"),
        ("Tháng 06/2026:", "300.000.000 VNĐ"),
        ("Tháng 07/2026:", "311.278.191 VNĐ"),
        ("Tháng 08/2026:", "389.711.148 VNĐ"),
        ("► TỔNG CỘNG 9 THÁNG:", "2.911.024.921 VNĐ (99.8% toàn cty)")
    ]
    for m, val in months_guest:
        p = tf6_l.add_paragraph()
        run1 = p.add_run()
        run1.text = m + " "
        run1.font.size = Pt(10)
        run1.font.bold = True if "TỔNG" in m else False
        run2 = p.add_run()
        run2.text = val
        run2.font.size = Pt(10.5 if "TỔNG" in m else 10)
        run2.font.bold = True
        run2.font.color.rgb = ALERT_RED if "TỔNG" in m or "Kỷ lục" in val else DARK_NAVY

    add_card(s6, Inches(6.8), Inches(1.3), Inches(5.7), Inches(5.6))
    tb6_r = s6.shapes.add_textbox(Inches(7.0), Inches(1.4), Inches(5.3), Inches(5.4))
    tf6_r = tb6_r.text_frame
    tf6_r.word_wrap = True

    p = tf6_r.paragraphs[0]
    p.text = "BẢN CHẤT THỰC TẾ & RỦI RO PHÁP LÝ - THUẾ TNDN"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = DEEP_BLUE

    points_guest_risk = [
        ("1. Bản chất dòng tiền:", " Một showroom bán xe máy không thể có chi phí ăn uống, tiếp khách thực tế lên tới 300 - 760 triệu đồng mỗi tháng. Đây chắc chắn là khoản HOA HỒNG / CHIẾT KHẤU CẮT LẠI cho các đầu mối lái buôn mua sỉ xe máy."),
        ("2. Sai phạm trong công tác kế toán:", " Kế toán không lập Hợp đồng chiết khấu thương mại, không có quy chế thưởng bán hàng bằng văn bản mà hạch toán khống vào tài khoản Chi phí tiếp khách."),
        ("3. Nguy cơ bị Cơ quan Thuế xuất toán 100%:", "\n  - Chi phí tiếp khách không có hóa đơn chứng từ hợp lệ sẽ bị gạt bỏ hoàn toàn khi thanh kiểm tra thuế TNDN.\n  - Nguy cơ bị truy thu 20% thuế TNDN = 582 TRIỆU VNĐ.\n  - Phạt vi phạm hành chính về hóa đơn và phạt chậm nộp 0.03%/ngày."),
        ("► LỆNH CAN THIỆP GẤP:", " Ngừng ngay việc hạch toán vào 'Tiếp khách'. Yêu cầu Kế toán trưởng chuyển toàn bộ sang Hợp đồng chiết khấu thương mại hợp pháp!")
    ]
    for bold_t, norm_t in points_guest_risk:
        p = tf6_r.add_paragraph()
        run1 = p.add_run()
        run1.text = bold_t
        run1.font.bold = True
        run1.font.size = Pt(10.5)
        run1.font.color.rgb = ALERT_RED if "Nguy cơ" in bold_t or "LỆNH" in bold_t else DARK_NAVY
        run2 = p.add_run()
        run2.text = norm_t
        run2.font.size = Pt(10)
        run2.font.color.rgb = TEXT_DARK

    # ==========================================
    # SLIDE 7: BÁO ĐỘNG ĐỎ 2: BẪY TỒN KHO 33 TỶ & LÃI VAY
    # ==========================================
    s7 = prs.slides.add_slide(blank_slide_layout)
    add_header(s7, "BÁO ĐỘNG ĐỎ 2: BẪY TỒN KHO GẦN 33 TỶ & CHI PHÍ LÃI VAY NGÂN HÀNG")

    add_card(s7, Inches(0.8), Inches(1.3), Inches(6.5), Inches(5.6))
    tb7 = s7.shapes.add_textbox(Inches(1.0), Inches(1.4), Inches(6.1), Inches(5.3))
    tf7 = tb7.text_frame
    tf7.word_wrap = True

    p = tf7.paragraphs[0]
    p.text = "DIỄN BIẾN GIÁ TRỊ TỒN KHO & TIỀN LÃI VAY HÀNG THÁNG"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = DEEP_BLUE

    r_inv, c_inv = 8, 5
    tbl_shape7 = s7.shapes.add_table(r_inv, c_inv, Inches(1.0), Inches(1.9), Inches(6.1), Inches(4.7))
    tbl7 = tbl_shape7.table
    tbl7.columns[0].width = Inches(1.3)
    tbl7.columns[1].width = Inches(1.3)
    tbl7.columns[2].width = Inches(1.2)
    tbl7.columns[3].width = Inches(1.1)
    tbl7.columns[4].width = Inches(1.2)

    data_inv = [
        ["Thời điểm", "HC8 Tồn", "HC9 Tồn", "HC11 Tồn", "Tổng Tồn Kho"],
        ["Tháng 01", "12,59 tỷ", "7,33 tỷ", "3,92 tỷ", "25,34 tỷ"],
        ["Tháng 02", "10,37 tỷ", "7,31 tỷ", "3,35 tỷ", "22,67 tỷ"],
        ["Tháng 04", "14,55 tỷ", "6,72 tỷ", "4,21 tỷ", "27,21 tỷ"],
        ["Tháng 06", "14,58 tỷ", "7,82 tỷ", "4,73 tỷ", "28,60 tỷ"],
        ["Tháng 07", "15,76 tỷ", "7,25 tỷ", "5,39 tỷ", "29,81 tỷ"],
        ["Tháng 08", "18,09 tỷ", "8,19 tỷ", "4,91 tỷ", "32,90 TỶ (ĐỈNH)"],
        ["Tháng 09", "16,56 tỷ", "8,30 tỷ", "4,65 tỷ", "31,37 TỶ"]
    ]
    for r_idx, row in enumerate(data_inv):
        for c_idx, val in enumerate(row):
            cell = tbl7.cell(r_idx, c_idx)
            cell.text = val
            cp = cell.text_frame.paragraphs[0]
            cp.font.size = Pt(9.5)
            if r_idx == 0:
                cp.font.bold = True
                cp.font.color.rgb = WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = DARK_NAVY
            elif r_idx in [6, 7]:
                cp.font.bold = True
                cp.font.color.rgb = ALERT_RED
                cell.fill.solid()
                cell.fill.fore_color.rgb = ALERT_RED_BG
            else:
                cp.font.color.rgb = TEXT_DARK

    add_card(s7, Inches(7.6), Inches(1.3), Inches(4.9), Inches(5.6), bg_color=ALERT_RED_BG, border_color=ALERT_RED)
    tb7_r = s7.shapes.add_textbox(Inches(7.8), Inches(1.4), Inches(4.5), Inches(5.3))
    tf7_r = tb7_r.text_frame
    tf7_r.word_wrap = True

    p = tf7_r.paragraphs[0]
    p.text = "VÒNG XOÁY BÀO MÒN LỢI NHUẬN"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = ALERT_RED

    points_vicious = [
        ("• Vốn đông lạnh tăng thêm 10 tỷ:", " Từ 22,6 tỷ (T2) lên 32,9 tỷ (T8). Xe nhập về nhiều nhưng không giải phóng kịp."),
        ("• Tiền lãi vay vọt lên 332 triệu/tháng:", " Lãi suất ngân hàng tính trên hạn mức bảo lãnh xe tồn kho đang hút cạn tiền mặt."),
        ("• Đã trả 2,442 TỶ VNĐ tiền lãi:", " Sau 9 tháng, toàn bộ lợi nhuận của HC9, HC11, HC4 gộp lại không đủ bù số tiền lãi vay này!"),
        ("• Nguy cơ suy hao xe điện & xe xăng cũ:", " Xe để lưu kho quá 45 ngày bị chai pin, trầy xước, lỗi mốt phải bán cắt lỗ."),
        ("► MỤC TIÊU 30 NGÀY:", " Buộc Trưởng phòng Kinh doanh & Kho vận xả kho 10 TỶ VNĐ, hạ tồn kho về dưới 22 tỷ, tiết kiệm ngay 100 triệu tiền lãi mỗi tháng!")
    ]
    for bold_t, norm_t in points_vicious:
        p = tf7_r.add_paragraph()
        run1 = p.add_run()
        run1.text = bold_t
        run1.font.bold = True
        run1.font.size = Pt(10)
        run1.font.color.rgb = ALERT_RED
        run2 = p.add_run()
        run2.text = norm_t
        run2.font.size = Pt(9.5)
        run2.font.color.rgb = TEXT_DARK

    # ==========================================
    # SLIDE 8: BÁO ĐỘNG ĐỎ 3: MẶT BẰNG TĂNG SỐC & BÁN SỈ ÂM VỐN
    # ==========================================
    s8 = prs.slides.add_slide(blank_slide_layout)
    add_header(s8, "BÁO ĐỘNG ĐỎ 3: CHI PHÍ MẶT BẰNG TĂNG SỐC 42.8% & BÁN SỈ ÂM VỐN")

    add_card(s8, Inches(0.8), Inches(1.3), Inches(5.7), Inches(5.6))
    tb8_l = s8.shapes.add_textbox(Inches(1.0), Inches(1.4), Inches(5.3), Inches(5.4))
    tf8_l = tb8_l.text_frame
    tf8_l.word_wrap = True

    p = tf8_l.paragraphs[0]
    p.text = "ÁP LỰC CHI PHÍ MẶT BẰNG TĂNG GIÁ TỪ THÁNG 4"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = DEEP_BLUE

    points_rent = [
        ("• Chi phí thuê tăng vọt từ Tháng 4:", "\n  - HC8: Tăng từ 96,8 triệu lên 135,0 triệu/tháng (+39.5%).\n  - HC9: Tăng từ 60,5 triệu lên 90,0 triệu/tháng (+48.7%).\n  - HC11: Tăng từ 60,0 triệu lên 90,0 triệu/tháng (+50.0%).\n  - HC4: Tăng từ 30,25 triệu lên 38,5 triệu/tháng (+27.3%)."),
        ("• Tổng gánh nặng tiền thuê toàn chuỗi:", " Tăng từ 247,5 triệu lên 353,5 triệu/tháng (Thêm 106 triệu/tháng, tức tăng 42.8%!)."),
        ("• Lộ trình tăng giá hợp đồng tương lai:", " Hợp đồng ghi rõ tăng 20% vào tháng 6/2026 và tăng 30% vào năm 2028."),
        ("► HỆ LỤY TRỰC TIẾP:", " HC11 và HC4 vốn có doanh số bán lẻ chỉ 40 xe/tháng, việc tiền nhà tăng vọt lên 90tr đã đẩy 2 cửa hàng này rơi thẳng vào tình trạng LỖ LIÊN TỤC.")
    ]
    for bold_t, norm_t in points_rent:
        p = tf8_l.add_paragraph()
        run1 = p.add_run()
        run1.text = bold_t
        run1.font.bold = True
        run1.font.size = Pt(10)
        run1.font.color.rgb = DARK_NAVY
        run2 = p.add_run()
        run2.text = norm_t
        run2.font.size = Pt(9.5)
        run2.font.color.rgb = TEXT_DARK

    add_card(s8, Inches(6.8), Inches(1.3), Inches(5.7), Inches(5.6), bg_color=ALERT_RED_BG, border_color=ALERT_RED)
    tb8_r = s8.shapes.add_textbox(Inches(7.0), Inches(1.4), Inches(5.3), Inches(5.4))
    tf8_r = tb8_r.text_frame
    tf8_r.word_wrap = True

    p = tf8_r.paragraphs[0]
    p.text = "BẤT THƯỜNG: BÁN SỈ NỘI BỘ BỊ LỖ VỐN KỲ LẠ"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = ALERT_RED

    points_ws_loss = [
        ("• Bán sỉ xe cho TMHC bị âm lợi nhuận:", "\n  - Tháng 01: Âm -1.432.490 đ\n  - Tháng 02: Âm -788.216 đ\n  - Tháng 08: ÂM TỚI -107.995.042 VNĐ !"),
        ("• Bán sỉ phụ tùng cho TMHC âm liên tục:", "\n  - Tháng 06: Âm -5.680.728 đ\n  - Tháng 07: Âm -3.401.275 đ\n  - Tháng 08: Âm -3.729.826 đ\n  - Tháng 09: Âm -8.556.692 đ"),
        ("• CÂU HỎI KIỂM SOÁT BẮT BUỘC:", "\n  1. Tại sao bán sỉ nội bộ cho TMHC lại có giá bán thấp hơn giá vốn nhập vào?\n  2. Có hiện tượng chuyển giá né thuế, sai lệch giá vốn hay thất thoát linh kiện tại đây không?"),
        ("► YÊU CẦU:", " Kế toán Lê Thị Huệ phải giải trình bằng văn bản công thức tính giá vốn lô xe sỉ Tháng 8 trước 17h00 ngày mai!")
    ]
    for bold_t, norm_t in points_ws_loss:
        p = tf8_r.add_paragraph()
        run1 = p.add_run()
        run1.text = bold_t
        run1.font.bold = True
        run1.font.size = Pt(10)
        run1.font.color.rgb = ALERT_RED
        run2 = p.add_run()
        run2.text = norm_t
        run2.font.size = Pt(9.5)
        run2.font.color.rgb = TEXT_DARK

    # ==========================================
    # SLIDE 9: KIỂM TRA CHỨNG TỪ CHI TIỀN MẶT EXCITER
    # ==========================================
    s9 = prs.slides.add_slide(blank_slide_layout)
    add_header(s9, "THẨM ĐỊNH CHỨNG TỪ: 9 PHIẾU CHI TIỀN MẶT KHUYẾN MÃI EXCITER (26 TRIỆU)")

    add_card(s9, Inches(0.8), Inches(1.3), Inches(11.7), Inches(5.6))
    tb9 = s9.shapes.add_textbox(Inches(1.0), Inches(1.4), Inches(11.3), Inches(5.3))
    tf9 = tb9.text_frame
    tf9.word_wrap = True

    p = tf9.paragraphs[0]
    p.text = "BẢNG KÊ TRÍCH XUẤT 9 PHIẾU CHI TIỀN MẶT CHƯƠNG TRÌNH 'BẢN LĨNH EXCITER'"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = DEEP_BLUE

    r_v, c_v = 11, 6
    tbl_shape9 = s9.shapes.add_table(r_v, c_v, Inches(1.0), Inches(1.85), Inches(11.3), Inches(3.6))
    tbl9 = tbl_shape9.table
    tbl9.columns[0].width = Inches(1.3)
    tbl9.columns[1].width = Inches(1.8)
    tbl9.columns[2].width = Inches(1.8)
    tbl9.columns[3].width = Inches(1.2)
    tbl9.columns[4].width = Inches(4.0)
    tbl9.columns[5].width = Inches(1.2)

    vouchers_data = [
        ["Ngày chứng từ", "Số chứng từ", "Tên đối tượng", "Hình thức", "Nội dung & Số khung / Số máy", "Số tiền (VNĐ)"],
        ["2025-09-14", "HC9-PCTM25091401", "Sùng Mí Nô", "Tiền mặt", "Hỗ trợ PĐK xe Exciter 155 (SK: 004875, SM: 325293)", "2.000.000"],
        ["2025-09-14", "HC8-PCTM25091402", "Chau Đa Lin", "Tiền mặt", "Chi tiền CTKM Bản lĩnh Exciter Chốt deal cực chất", "3.000.000"],
        ["2025-09-15", "HC9-PCTM25091501", "Cao Thế Bảo", "Tiền mặt", "Hỗ trợ PĐK xe Exciter 155 (SK: 029028, SM: 428400)", "3.000.000"],
        ["2025-09-25", "HC11-PCTM25092503", "Nguyễn Hoàng Phục", "Tiền mặt", "Giảm theo CTKM Bản lĩnh Exciter (SK: 030918)", "3.000.000"],
        ["2025-09-14", "HC8-PCTM25091406", "Trần Văn Cường", "Tiền mặt", "Chi tiền CTKM Bản lĩnh Exciter Chốt deal cực chất", "3.000.000"],
        ["2025-09-30", "HC11-PCTM25093002", "Huỳnh Văn Hiệu", "Tiền mặt", "Giảm CTKM Bản lĩnh Exciter (SK: 026094)", "3.000.000"],
        ["2025-09-30", "HC8-PCTM25093002", "Nguyễn Lê Minh Hiếu", "Tiền mặt", "Hỗ trợ phí đăng ký xe Exciter", "3.000.000"],
        ["2025-09-23", "HC11-PCTM25092302", "Nguyễn Thế Hận", "Tiền mặt", "Giảm CTKM Exciter (SK: 030259, SM: 435680)", "3.000.000"],
        ["2025-09-20", "HC9-PCTM25092001", "Dương Hồng Thịnh", "Tiền mặt", "Hỗ trợ PĐK xe Exciter 155 (SK: 027548, SM: 416768)", "3.000.000"],
        ["TỔNG CỘNG", "", "9 Khách hàng", "", "Hỗ trợ trực tiếp tiền mặt", "26.000.000"]
    ]

    for r_idx, row in enumerate(vouchers_data):
        for c_idx, val in enumerate(row):
            cell = tbl9.cell(r_idx, c_idx)
            cell.text = val
            cp = cell.text_frame.paragraphs[0]
            cp.font.size = Pt(8.5)
            if r_idx == 0:
                cp.font.bold = True
                cp.font.color.rgb = WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = DARK_NAVY
            elif r_idx == 10:
                cp.font.bold = True
                cp.font.color.rgb = ALERT_RED
                cell.fill.solid()
                cell.fill.fore_color.rgb = ALERT_RED_BG
            else:
                cp.font.color.rgb = TEXT_DARK

    alert_box = s9.shapes.add_textbox(Inches(1.0), Inches(5.6), Inches(11.3), Inches(1.1))
    atf = alert_box.text_frame
    atf.word_wrap = True
    ap1 = atf.paragraphs[0]
    ap1.text = "CẢNH BÁO NGHIỆP VỤ TỪ BAN KIỂM SOÁT:"
    ap1.font.size = Pt(11)
    ap1.font.bold = True
    ap1.font.color.rgb = ALERT_RED

    ap2 = atf.add_paragraph()
    ap2.text = "1. Sai lệch năm chứng từ: Báo cáo năm 2026 nhưng toàn bộ ngày chứng từ ghi là tháng 09/2025. Cần kiểm tra xem có dùng chứng từ năm ngoái bù vào năm nay không.\n2. Rủi ro chi tiền mặt: Chi tiền mặt trực tiếp không qua chuyển khoản ngân hàng rất dễ bị nhân viên lập khống. Bắt buộc kiểm tra chữ ký nhận tiền thật, CCCD photo và Cà vẹt xe tương ứng."
    ap2.font.size = Pt(9.5)
    ap2.font.color.rgb = TEXT_DARK

    # ==========================================
    # SLIDE 10: KIỂM TRA KỸ THUẬT & SAI LỆCH SỐ LIỆU GỐC
    # ==========================================
    s10 = prs.slides.add_slide(blank_slide_layout)
    add_header(s10, "KIỂM TRA KỸ THUẬT & SAI LỆCH SỐ LIỆU TRONG BÁO CÁO GỐC")

    tech_errors = [
        ("1. QUÊN TRỪ 184,84 TRIỆU THUẾ TNDN Ở CỘT TỔNG (HC8)",
         "Tháng 3 ghi nhận thuế TNDN hiện hành 184.839.757 đ, nhưng cột Tổng cộng HC8 để LNST = LNTT (14,083 tỷ). LNST thực tế toàn công ty là 13,53 tỷ, không phải 13,71 tỷ.",
         ALERT_RED, ALERT_RED_BG),
        ("2. LỖI CÔNG THỨC #NaN, LỆCH CỘT HC10 & CHƯA CHỐT T10",
         "Cột Cộng công ty ở Doanh thu, Giá vốn, Chi phí, LNTT, LNST đều lỗi #NaN. Tháng 9–10 phát sinh cột lạ HC10 (giá trị 0) gây lệch cột; Tháng 10 mới nhập 1 xe tại HC8.",
         ALERT_RED, ALERT_RED_BG),
        ("3. MÂU THUẪN SẢN LƯỢNG VS DOANH THU BÁN SỈ TẠI HC4",
         "Tháng 1–3 tại HC4 ghi nhận số lượng bán sỉ xe Hoàng Cầu = 0 xe, nhưng dòng Doanh thu bán sỉ cho TMHC vẫn ghi 274,58 triệu đ (T1: 121,58tr; T2: 34,56tr; T3: 118,42tr) và giá vốn.",
         DEEP_BLUE, CARD_BG),
        ("4. CHÊNH LỆCH 198,5 TRIỆU GIỮA (DT - GIÁ VỐN) VÀ LÃI GỘP",
         "Tổng DT 4 cửa hàng (197,70 tỷ) trừ Tổng Giá vốn (169,00 tỷ) = 28,70 tỷ, nhưng Tổng Lãi gộp báo cáo là 28,50 tỷ (lệch 198,5 triệu đ, trong khi chiết khấu chỉ 100,3 triệu).",
         DEEP_BLUE, CARD_BG),
        ("5. PHỤ LỤC THUẾ THUÊ MẶT BẰNG & ĐÁNH SỐ MỤC SAI",
         "Phụ lục thuê nhà ghi sai nhãn 'Giá thuê chưa gồm thuế' cho số tiền đã quy đổi gồm thuế (333,3tr; 400tr; 500tr). Mục X/ bị đánh trùng 2 lần liên tiếp trong bảng chính.",
         DEEP_BLUE, CARD_BG)
    ]

    for i, (e_title, e_desc, b_col, bg_c) in enumerate(tech_errors):
        top_pos = Inches(1.3 + i * 1.12)
        add_card(s10, Inches(0.8), top_pos, Inches(11.7), Inches(1.02), bg_color=bg_c, border_color=b_col)
        tb = s10.shapes.add_textbox(Inches(1.0), top_pos + Inches(0.08), Inches(11.3), Inches(0.9))
        tf = tb.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = e_title
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = b_col

        p = tf.add_paragraph()
        p.text = e_desc
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_DARK

    # ==========================================
    # SLIDE 11: 5 CÂU HỎI CHẤT VẤN NGHIỆP VỤ BẮT BUỘC
    # ==========================================
    s11 = prs.slides.add_slide(blank_slide_layout)
    add_header(s11, "BỘ 5 CÂU HỎI CHẤT VẤN NGHIỆP VỤ YÊU CẦU GIẢI TRÌNH BẰNG VĂN BẢN")

    questions = [
        ("CÂU HỎI 1 (GỬI KẾ TOÁN LÊ THỊ HUỆ - VỀ CHI TIẾP KHÁCH)",
         "Trích xuất ngay sổ phụ chi tiết khoản 2,911 tỷ VNĐ 'Chi phí tiếp khách' tại HC8. Ai là người ký duyệt? Khoản tiền này chi cho ai, có hóa đơn GTGT hợp lệ không hay là tiền hoa hồng cắt lại ngoài luồng?"),
        ("CÂU HỎI 2 (GỬI KẾ TOÁN LÊ THỊ HUỆ - VỀ BÁN SỈ ÂM VỐN & LỖI SỐ LIỆU)",
         "Giải trình lý do bán sỉ cho TMHC Tháng 8 âm -107,9 triệu VNĐ; lý do quên trừ 184,84 triệu thuế TNDN ở cột tổng HC8; và mâu thuẫn HC4 bán 0 xe sỉ nhưng vẫn ghi doanh thu 274,5 triệu."),
        ("CÂU HỎI 3 (GỬI CỬA HÀNG TRƯỞNG HC11 & HC4 - VỀ TÌNH TRẠNG LỖ KÉO DÀI)",
         "Showroom HC11 lỗ lũy kế -325 triệu VNĐ, HC4 lỗ -205 triệu VNĐ. Cửa hàng trưởng có phương án nào để nâng sản lượng bán lẻ vượt điểm hòa vốn (tối thiểu 65 xe/tháng) hay không?"),
        ("CÂU HỎI 4 (GỬI TRƯỞNG PHÒNG KHO & KINH DOANH SỈ - VỀ TỒN KHO 33 TỶ)",
         "Tại sao tồn kho tăng vọt từ 22,6 tỷ lên 32,9 tỷ VNĐ khiến chi phí lãi vay đội lên 332 triệu/tháng? Bao nhiêu xe đang tồn trên 45 ngày và phương án xả hàng trong 30 ngày tới là gì?"),
        ("CÂU HỎI 5 (GỬI BỘ PHẬN THU NGÂN & THỦ QUỸ - VỀ CHỨNG TỪ TIỀN MẶT EXCITER)",
         "Cung cấp bản gốc 9 phiếu chi tiền mặt khuyến mãi Exciter 26 triệu đồng kèm biên nhận có chữ ký tươi của khách hàng, bản photo CCCD và giấy tờ đăng ký xe.")
    ]

    for i, (q_title, q_desc) in enumerate(questions):
        top_pos = Inches(1.3 + i * 1.12)
        add_card(s11, Inches(0.8), top_pos, Inches(11.7), Inches(1.02), bg_color=CARD_BG, border_color=ALERT_RED if i < 2 else DEEP_BLUE)
        tb = s11.shapes.add_textbox(Inches(1.0), top_pos + Inches(0.08), Inches(11.3), Inches(0.9))
        tf = tb.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = q_title
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = ALERT_RED if i < 2 else DEEP_BLUE

        p = tf.add_paragraph()
        p.text = q_desc
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_DARK

    # ==========================================
    # SLIDE 12: KẾ HOẠCH HÀNH ĐỘNG CHIẾN LƯỢC 30 NGÀY
    # ==========================================
    s12 = prs.slides.add_slide(blank_slide_layout)
    add_header(s12, "KẾ HOẠCH HÀNH ĐỘNG KHẨN CẤP 30 NGÀY TRÌNH CHỦ TỊCH HĐQT PHÊ DUYỆT")

    actions = [
        ("1. CHUẨN HÓA CHI PHÍ HOA HỒNG BÁN SỈ",
         "Hành động ngay trong 7 ngày:",
         "Dừng ngay việc hạch toán tiền hoa hồng bán sỉ vào 'Chi phí tiếp khách'. Ban hành Quy chế Chiết khấu Thương mại bằng văn bản và ký Hợp đồng đại lý chính thức để được khấu trừ 100% thuế TNDN hợp pháp."),
        ("2. CHIẾN DỊCH GIẢI PHÓNG 10 TỶ TỒN KHO",
         "Hành động trong 15 - 30 ngày:",
         "Ép tồn kho toàn chuỗi từ 31,4 tỷ xuống dưới 22 tỷ VNĐ. Áp dụng gói kích cầu xả hàng xe tồn >45 ngày, thu hồi vốn lưu động và cắt giảm ngay 100 triệu tiền lãi vay ngân hàng mỗi tháng."),
        ("3. TÁI CẤU TRÚC 2 ĐIỂM BÁN LỖ HC11 & HC4",
         "Thời hạn 60 ngày:",
         "Đàm phán lại tiền thuê mặt bằng. Đẩy mạnh khai thác Dịch vụ sửa chữa và Bán trả góp. Nếu sau 60 ngày không đạt điểm hòa vốn, kiên quyết chuyển đổi mô hình sang Trạm Dịch vụ & Showroom Xe Điện chuyên biệt."),
        ("4. NHÂN RỘNG MÔ HÌNH TRẢ GÓP & PHỤ TÙNG",
         "Khai thác mỏ vàng lợi nhuận:",
         "Áp dụng quy trình tư vấn bán xe trả góp thành công của HC9 cho toàn chuỗi. Đưa chỉ tiêu bán phụ kiện (định vị, nón, bảo hiểm) vào KPI bắt buộc của từng nhân viên tư vấn.")
    ]

    for i, (act_title, act_sub, act_desc) in enumerate(actions):
        left = Inches(0.8 + (i % 2) * 5.95)
        top = Inches(1.3 + (i // 2) * 2.8)
        add_card(s12, left, top, Inches(5.75), Inches(2.6), bg_color=CARD_BG, border_color=PROFIT_GREEN if i in [1, 3] else DEEP_BLUE)
        tb = s12.shapes.add_textbox(left + Inches(0.15), top + Inches(0.12), Inches(5.45), Inches(2.35))
        tf = tb.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = act_title
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = DARK_NAVY

        p = tf.add_paragraph()
        p.text = act_sub
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = GOLD_ACCENT

        p = tf.add_paragraph()
        p.text = act_desc
        p.font.size = Pt(9.5)
        p.font.color.rgb = TEXT_DARK

    # ==========================================
    # SLIDE 13: SLIDE KẾT LUẬN & CAM KẾT
    # ==========================================
    s13 = prs.slides.add_slide(blank_slide_layout)
    bg13 = s13.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg13.fill.solid()
    bg13.fill.fore_color.rgb = DARK_NAVY
    bg13.line.fill.background()

    add_card(s13, Inches(1.5), Inches(1.5), Inches(10.333), Inches(4.5), bg_color=RGBColor(24, 49, 83))
    t13_box = s13.shapes.add_textbox(Inches(1.8), Inches(1.8), Inches(9.7), Inches(3.9))
    tf13 = t13_box.text_frame
    tf13.word_wrap = True

    p = tf13.paragraphs[0]
    p.text = "CAM KẾT CỦA CCO & BAN KIỂM SOÁT ĐIỀU HÀNH"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = GOLD_ACCENT

    commitments = [
        "1. Bảo vệ an toàn tuyệt đối cho dòng tiền và pháp lý thuế của Công ty Hoàng Cầu.",
        "2. Không chấp nhận bất kỳ số liệu ảo, báo cáo thành tích hay hạch toán che đậy nào.",
        "3. Trực tiếp đôn đốc, giám sát việc giải trình của Kế toán Lê Thị Huệ và các Cửa hàng trưởng.",
        "4. Báo cáo tiến độ thu hồi vốn tồn kho và tiến độ tái cấu trúc chi nhánh lên Chủ tịch hàng tuần."
    ]
    for c in commitments:
        p = tf13.add_paragraph()
        p.text = c
        p.font.size = Pt(13)
        p.font.color.rgb = WHITE

    p_sign = tf13.add_paragraph()
    p_sign.text = "\nKÍNH TRÌNH CHỦ TỊCH HỘI ĐỒNG QUẢN TRỊ XEM XÉT VÀ PHÊ DUYỆT!"
    p_sign.font.size = Pt(14)
    p_sign.font.bold = True
    p_sign.font.color.rgb = GOLD_ACCENT

    output_dir = "/Users/hoangcau/Documents/QUAN LY HE THONG XE MAY/reports/2026_Q4"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "BAO_CAO_THAM_DINH_KDKD_HOANG_CAU_2026.pptx")
    prs.save(output_path)
    print(f"Presentation saved successfully at: {output_path}")


if __name__ == "__main__":
    create_presentation()
