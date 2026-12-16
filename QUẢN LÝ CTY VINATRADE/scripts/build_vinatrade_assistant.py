#!/usr/bin/env python3
"""
Build `assistant_kb.json` for Trợ lý Công ty TNHH Xuất Nhập Khẩu Vinatrade
from `DATA/vinatrade_master_data.json`.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "DATA" / "vinatrade_master_data.json"
OUT_PATH = ROOT_DIR / "assistant_kb.json"

AGENTS = [
    {
        "agent_id": "giam-doc-dieu-hanh",
        "role_title": "Trợ lý Tổng chỉ huy / Giám đốc Điều hành Vinatrade",
        "short_name": "Tổng chỉ huy (CCO)",
        "icon": "🧭",
        "description": "Tổng hợp hồ sơ pháp nhân Vinatrade (MST 3703318842), Quyết định hoàn thuế GTGT 15,485 tỷ đồng và kiểm kê dữ liệu DATA/.",
        "quick_prompts": [
            "Tổng quan dữ liệu hiện có của Công ty TNHH Xuất Nhập Khẩu Vinatrade",
            "Tóm tắt Quyết định hoàn thuế GTGT số 10827/QĐ-TCS26-KDT",
            "Những dữ liệu nào của Vinatrade hiện chưa có trong DATA/?",
        ],
    },
    {
        "agent_id": "hoan-thue-gtgt",
        "role_title": "Trợ lý Thuế & Hoàn thuế Xuất khẩu",
        "short_name": "Hoàn thuế GTGT",
        "icon": "🧾",
        "description": "Tra cứu chi tiết Quyết định 10827/QĐ-TCS26-KDT, mã hồ sơ 10820260041636823, kỳ hoàn Q2/2025-Q3/2026, tiểu mục 7551 và căn cứ pháp lý.",
        "quick_prompts": [
            "Chi tiết số tiền hoàn thuế, kỳ hoàn và tiểu mục của Vinatrade",
            "Các căn cứ pháp lý và mã hồ sơ của Quyết định hoàn thuế 10827",
            "Cơ quan ban hành, người ký và đơn vị thi hành Quyết định hoàn thuế",
        ],
    },
    {
        "agent_id": "tai-chinh-ngan-hang",
        "role_title": "Trợ lý Tài chính & Ngân hàng",
        "short_name": "Tài chính & Ngân hàng",
        "icon": "🏦",
        "description": "Tra cứu tài khoản nhận tiền hoàn thuế Techcombank (37386666), hình thức chuyển khoản và trạng thái dữ liệu KQKD/công nợ.",
        "quick_prompts": [
            "Thông tin tài khoản ngân hàng nhận tiền hoàn thuế của Vinatrade",
            "Báo cáo KQKD, doanh thu và công nợ của Vinatrade hiện có gì?",
        ],
    },
    {
        "agent_id": "phap-ly-xnk",
        "role_title": "Trợ lý Pháp lý & Hồ sơ Xuất nhập khẩu",
        "short_name": "Pháp lý & XNK",
        "icon": "⚖️",
        "description": "Thông tin pháp nhân, mã số thuế, địa chỉ trụ sở, cơ quan thuế quản lý và hiệu lực văn bản.",
        "quick_prompts": [
            "Thông tin pháp nhân và mã số thuế của Vinatrade",
            "Điều 2 hiệu lực và trách nhiệm thi hành Quyết định 10827",
        ],
    },
    {
        "agent_id": "quan-tri-du-lieu",
        "role_title": "Trợ lý Quản trị Dữ liệu DATA/",
        "short_name": "Quản trị DATA/",
        "icon": "🗂️",
        "description": "Kiểm kê tệp nguồn trong thư mục DATA/, kiểm tra nguồn gốc trích xuất và cảnh báo thiếu dữ liệu theo nguyên tắc Zero-Assumption.",
        "quick_prompts": [
            "Danh mục các tệp nguồn hiện có trong thư mục DATA/",
            "Những dữ liệu nào của Vinatrade hiện chưa có trong DATA/?",
        ],
    },
]


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Missing {DATA_PATH}. Run extract_vinatrade_data.py first.")
    master = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    bundle = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "company": master["metadata"]["company"],
        "short_name": master["metadata"]["short_name"],
        "tax_id": master["metadata"]["tax_id"],
        "address": master["metadata"]["address"],
        "source_files": master["metadata"]["source_files"],
        "zero_assumption_rule": master["metadata"]["zero_assumption_rule"],
        "agents": AGENTS,
        "data": master,
    }

    OUT_PATH.write_text(json.dumps(bundle, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Built {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KB) with {len(AGENTS)} agents.")


if __name__ == "__main__":
    main()
