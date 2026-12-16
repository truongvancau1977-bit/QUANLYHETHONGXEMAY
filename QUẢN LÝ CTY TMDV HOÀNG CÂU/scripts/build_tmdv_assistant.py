#!/usr/bin/env python3
"""
Build `assistant_kb.json` for Trợ lý Công ty TNHH MTV TM DV Hoàng Cầu
from `DATA/tmdv_hoang_cau_master_data.json`.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "DATA" / "tmdv_hoang_cau_master_data.json"
OUT_PATH = ROOT_DIR / "assistant_kb.json"

AGENTS = [
    {
        "agent_id": "giam-doc-dieu-hanh",
        "role_title": "Trợ lý Tổng chỉ huy / Giám đốc Điều hành",
        "short_name": "Tổng chỉ huy (CCO)",
        "icon": "🧭",
        "description": "Tổng hợp KQKD T9 vs T10/2026, cảnh báo chi nhánh lỗ (HC2, HC6), đối soát tài sản, công nợ & bù tồn VinFast.",
        "quick_prompts": [
            "Tóm tắt KQKD Tháng 10/2026 so với Tháng 9/2026",
            "Chi nhánh nào đang có lãi và chi nhánh nào đang lỗ trong T10/2026?",
            "Tổng quan tài sản, hàng tồn kho và công nợ tháng 10/2026",
        ],
    },
    {
        "agent_id": "ke-toan-kqkd",
        "role_title": "Trợ lý KQKD & Lợi nhuận Chi nhánh",
        "short_name": "KQKD & Chi nhánh",
        "icon": "📊",
        "description": "Tra cứu chi tiết doanh thu xe, phụ tùng, dịch vụ, giá vốn, lãi vay, thu nhập khác & LNST từng chi nhánh.",
        "quick_prompts": [
            "Chi tiết KQKD của Xanh 365 Linh Xuân, Dĩ An, Bình Chiểu T10/2026",
            "Tại sao HC2 và HC6 bị lỗ trong Tháng 10/2026?",
            "Chi tiết các khoản Thu nhập khác (O2O, PT51, Thưởng chỉ tiêu) T10/2026",
        ],
    },
    {
        "agent_id": "chi-phi-quy",
        "role_title": "Trợ lý Chi phí (TK641/642) & Quỹ Tiền mặt",
        "short_name": "Chi phí & Quỹ 111",
        "icon": "💸",
        "description": "Phân tích chi phí bán hàng TK 641 theo 5 showroom, chi phí quản lý văn phòng TK 642 và nhật ký thu chi tiền mặt.",
        "quick_prompts": [
            "Chi tiết chi phí bán hàng TK 641 Tháng 10/2026 theo chi nhánh",
            "Chi phí quản lý doanh nghiệp TK 642 Văn phòng gồm những khoản nào?",
            "Tình hình thu chi tiền mặt gần nhất (Tháng 09/2026)",
        ],
    },
    {
        "agent_id": "cong-no-ton-kho",
        "role_title": "Trợ lý Công nợ, Tồn kho & Bù tồn VinFast",
        "short_name": "Công nợ & Bù tồn VF",
        "icon": "🏦",
        "description": "Theo dõi tồn kho xe & phụ tùng 10 tháng 2026, công nợ phải thu Claim VinFast, bù tồn 845 VIN và phải trả NCC TK 331.",
        "quick_prompts": [
            "Tình hình công nợ phải thu VinFast (Claim Xanh 365) còn lại bao nhiêu?",
            "Thống kê Bù tồn VinFast 2026 theo dòng xe và Site",
            "Giá trị hàng tồn kho xe máy & phụ tùng các chi nhánh qua 10 tháng 2026",
        ],
    },
    {
        "agent_id": "ban-hang-511",
        "role_title": "Trợ lý Bán hàng & Trả góp (TK 511)",
        "short_name": "Bán hàng & Trả góp",
        "icon": "🏍️",
        "description": "Thống kê 384 giao dịch bán hàng T10/2026 theo chi nhánh, nhân viên bán hàng, ngân hàng trả góp và phụ kiện.",
        "quick_prompts": [
            "Thống kê doanh số chi tiết TK 511 Tháng 10/2026 theo chi nhánh",
            "Tỷ trọng trả góp qua các ngân hàng (HDSaison, HomeCredit, Jaccs...)",
            "Top nhân viên bán hàng xuất sắc Tháng 10/2026",
        ],
    },
]


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Missing {DATA_PATH}. Run extract_tmdv_data.py first.")
    master = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    bundle = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "company": master["metadata"]["company"],
        "msdn": master["metadata"]["msdn"],
        "address": master["metadata"]["address"],
        "source_file": master["metadata"]["source_file"],
        "zero_assumption_rule": (
            "TUYỆT ĐỐI KHÔNG SUY DIỄN SỐ LIỆU: Chỉ trả lời dựa trên dữ liệu thực tế trích xuất từ "
            "KQKD THÁNG 10.2026 điều chỉnh ok 1.xlsx. Nếu không có dữ liệu, ghi rõ 'Không công bố / Chưa có số liệu thực tế'."
        ),
        "agents": AGENTS,
        "data": master,
    }

    OUT_PATH.write_text(json.dumps(bundle, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Built {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KB) with {len(AGENTS)} agents.")


if __name__ == "__main__":
    main()
