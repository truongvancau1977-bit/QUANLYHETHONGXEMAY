#!/usr/bin/env python3
"""
Build `chatbot_kb.json` for the GitHub Pages chatbot using STRICTLY the two company folders:
  1. `QUẢN LÝ CTY TMDV HOÀNG CẦU/assistant_kb.json`
  2. `QUẢN LÝ CONG TY OTO HOÀNG CẦU/assistant_kb.json`

All legacy datasets outside these two folders are excluded.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_module_by_keyword(keyword: str) -> dict:
    for d in ROOT.iterdir():
        if d.is_dir() and keyword in d.name:
            kb_path = d / "assistant_kb.json"
            if kb_path.exists():
                return json.loads(kb_path.read_text(encoding="utf-8"))
    raise FileNotFoundError(f"Không tìm thấy assistant_kb.json trong thư mục chứa '{keyword}'")


def main() -> None:
    tmdv = load_module_by_keyword("TMDV")
    oto = load_module_by_keyword("OTO")

    bundle = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "organization": "Hệ thống Quản lý Công ty Hoàng Cầu (TMDV & Ô Tô)",
        "zero_assumption_rule": (
            "TUYỆT ĐỐI KHÔNG SUY DIỄN SỐ LIỆU: Chỉ trả lời dựa trên dữ liệu thực tế trong "
            "2 thư mục `QUẢN LÝ CTY TMDV HOÀNG CẦU` và `QUẢN LÝ CONG TY OTO HOÀNG CẦU`. "
            "Nếu không có dữ liệu, ghi rõ 'Không công bố / Chưa có số liệu thực tế'."
        ),
        "tmdv_agents": tmdv.get("agents", []),
        "tmdv_data": tmdv.get("data", {}),
        "tmdv_meta": {
            "company": tmdv.get("company", ""),
            "msdn": tmdv.get("msdn", ""),
            "address": tmdv.get("address", ""),
            "source_file": tmdv.get("source_file", ""),
        },
        "oto_agents": oto.get("agents", []),
        "oto_data": oto.get("data", {}),
        "oto_meta": {
            "company": oto.get("company", ""),
            "address": oto.get("address", ""),
            "branches": oto.get("branches", []),
            "source_files": oto.get("source_files", []),
        },
    }

    out_path = ROOT / "chatbot_kb.json"
    out_path.write_text(json.dumps(bundle, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    size_kb = out_path.stat().st_size / 1024
    print(
        f"Built {out_path} ({size_kb:.1f} KB) — STRICTLY 2 folders: "
        f"{len(bundle['tmdv_agents'])} TMDV agents + {len(bundle['oto_agents'])} OTO agents."
    )


if __name__ == "__main__":
    main()
