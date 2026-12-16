#!/usr/bin/env python3
"""
Build `assistant_kb.json` for Trợ lý Công ty TNHH Ô Tô Xe Máy Hoàng Cầu
from `DATA/oto_hoang_cau_master_data.json`.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "DATA" / "oto_hoang_cau_master_data.json"
OUT_PATH = ROOT_DIR / "assistant_kb.json"

AGENTS = [
    {
        "agent_id": "giam-doc-dieu-hanh",
        "role_title": "Trợ lý Tổng chỉ huy / Giám đốc Điều hành",
        "short_name": "Tổng chỉ huy (CCO)",
        "icon": "🧭",
        "description": "Tổng hợp KQKD 9 tháng 2026 (T01–T09), cảnh báo chi nhánh lỗ (HC11, HC4, T09), đối soát công nợ nội bộ TMHC.",
        "quick_prompts": [
            "Tóm tắt KQKD 9 tháng đầu năm 2026 của Ô Tô Hoàng Cầu",
            "Chi nhánh nào đang có lãi và chi nhánh nào đang lỗ lũy kế 9T/2026?",
            "Tại sao Tháng 09/2026 toàn công ty bị lỗ -251 triệu đồng?",
        ],
    },
    {
        "agent_id": "kqkd-chi-nhanh",
        "role_title": "Trợ lý KQKD & Chi nhánh (HC8, HC9, HC11, HC4)",
        "short_name": "KQKD & Chi nhánh",
        "icon": "📊",
        "description": "Tra cứu doanh thu xe máy, phụ tùng, dịch vụ, sản lượng bán lẻ/bán sỉ và lợi nhuận từng tháng theo chi nhánh.",
        "quick_prompts": [
            "Chi tiết KQKD từng tháng từ T01 đến T09/2026",
            "So sánh hiệu quả 4 chi nhánh HC8, HC9, HC11, HC4 trong 9 tháng 2026",
            "Cơ cấu doanh thu xe máy, phụ tùng và dịch vụ 9T/2026",
        ],
    },
    {
        "agent_id": "chi-phi-lai-vay",
        "role_title": "Trợ lý Chi phí & Phân bổ Lãi vay / Tồn kho",
        "short_name": "Chi phí & Lãi vay",
        "icon": "💸",
        "description": "Phân tích 25 khoản mục chi phí hoạt động (lương, mặt bằng, khuyến mãi, quảng cáo) và bảng phân bổ lãi vay theo tồn kho T1–T9/2026.",
        "quick_prompts": [
            "Top các khoản chi phí hoạt động lớn nhất 9 tháng 2026",
            "Bảng phân bổ lãi vay theo tồn kho các chi nhánh T1–T9/2026",
            "Chi tiết tồn kho và lãi vay Tháng 09/2026 của HC8, HC9, HC11, HC4",
        ],
    },
    {
        "agent_id": "hoa-hong-ctkm",
        "role_title": "Trợ lý Hoa hồng Trả góp & Khuyến mãi",
        "short_name": "Hoa hồng & CTKM",
        "icon": "🏦",
        "description": "Thống kê thu nhập hoa hồng ngân hàng trả góp (HD Saison, FE, Jaccs, Home, MC, Payoo), thưởng hãng và CTKM Bản lĩnh Exciter.",
        "quick_prompts": [
            "Chi tiết thu nhập khác và hoa hồng trả góp 9T/2026",
            "Thống kê 9 phiếu chi CTKM Bản lĩnh Exciter",
            "Thu nhập từ chương trình Yamaha, Honda, Vin 9T/2026",
        ],
    },
    {
        "agent_id": "cong-no-noi-bo",
        "role_title": "Trợ lý Công nợ Nội bộ TMHC & Thuế Mặt bằng",
        "short_name": "Công nợ & Mặt bằng",
        "icon": "🏢",
        "description": "Đối chiếu công nợ nội bộ với Công ty TM DV Hoàng Cầu (T01–T10/2026) và lịch thuê mặt bằng + thuế 5% GTGT/TNCN đến 2030.",
        "quick_prompts": [
            "Đối chiếu công nợ nội bộ giữa Ô Tô Hoàng Cầu và TMHC tháng 10/2026",
            "Lịch giá thuê mặt bằng và thuế phải đóng giai đoạn 2026–2030",
            "Diễn biến công nợ xe máy & phụ tùng TMHC qua 10 tháng 2026",
        ],
    },
]


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Missing {DATA_PATH}. Run extract_oto_data.py first.")
    master = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    bundle = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "company": master["metadata"]["company"],
        "address": master["metadata"]["address"],
        "branches": master["metadata"]["branches"],
        "source_files": master["metadata"]["source_files"],
        "zero_assumption_rule": master["metadata"]["zero_assumption_rule"],
        "agents": AGENTS,
        "data": master,
    }

    OUT_PATH.write_text(json.dumps(bundle, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Built {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KB) with {len(AGENTS)} agents.")


if __name__ == "__main__":
    main()
