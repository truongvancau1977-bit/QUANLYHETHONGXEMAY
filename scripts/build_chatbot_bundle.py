#!/usr/bin/env python3
"""Build a unified, static JSON knowledge base (`chatbot_kb.json`) for the GitHub Pages chatbot."""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CANONICAL_AGENT_DIRS = [
    "00_giam_doc_kinh_doanh",
    "01_phong_kinh_doanh_ban_le",
    "02_phong_kho_chuoi_cung_ung",
    "03_phong_dich_vu_ky_thuat_bao_hanh",
    "04_phong_marketing_cskh",
    "05_phong_du_lieu_website_san_pham",
    "06_phong_nghien_cuu_thi_truong_chien_luoc",
]

DATA_FILES = [
    "showrooms.json",
    "sales_records.json",
    "inventory_records.json",
    "service_maintenance.json",
    "marketing_crm.json",
    "website_products.json",
    "market_intelligence_survey.json",
    "market_research_southern_intelligence.json",
    "vinfast_pricing_master.json",
    "vinfast_inventory_20261109.json",
]


def load_agents() -> list[dict]:
    agents = []
    for folder in CANONICAL_AGENT_DIRS:
        agent_dir = ROOT / "agents" / folder
        spec_path = agent_dir / "role_specification.json"
        prompt_path = agent_dir / "system_prompt.md"
        if not spec_path.exists():
            continue
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        system_prompt = prompt_path.read_text(encoding="utf-8") if prompt_path.exists() else ""
        agents.append({
            "folder": folder,
            "agent_id": spec.get("agent_id", folder),
            "role_title": spec.get("role_title", folder),
            "system": spec.get("system", "Hoàng Cầu & Xe Điện Xanh 365"),
            "responsibilities": spec.get("responsibilities", []),
            "sla_hours": spec.get("sla_hours", {}),
            "system_prompt": system_prompt,
        })
    return agents


def load_datasets() -> dict:
    datasets = {}
    for filename in DATA_FILES:
        path = ROOT / "data" / filename
        if path.exists():
            key = filename.replace(".json", "")
            datasets[key] = json.loads(path.read_text(encoding="utf-8"))
    return datasets


def main() -> None:
    bundle = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "organization": "Hoàng Cầu & Xe Điện Xanh 365",
        "zero_assumption_rule": (
            "TUYỆT ĐỐI KHÔNG SUY DIỄN SỐ LIỆU: Chỉ trả lời dựa trên dữ liệu thực tế có trong hệ thống, "
            "ghi rõ tên tệp nguồn và thời điểm cập nhật. Nếu không có dữ liệu, ghi rõ 'Không công bố / Chưa có số liệu thực tế'."
        ),
        "agents": load_agents(),
        "data": load_datasets(),
    }
    out_path = ROOT / "chatbot_kb.json"
    out_path.write_text(json.dumps(bundle, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    size_kb = out_path.stat().st_size / 1024
    print(f"Built {out_path} ({size_kb:.1f} KB) with {len(bundle['agents'])} agents and {len(bundle['data'])} datasets.")


if __name__ == "__main__":
    main()
