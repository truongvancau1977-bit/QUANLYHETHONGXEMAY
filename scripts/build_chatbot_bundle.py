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
    "financial_audit_2026_9m.json",
    "vinfast_dealer_contracts_master.json",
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


def load_tmdv_module():
    """Load the Cty TNHH MTV TM DV Hoàng Cầu assistant KB if present."""
    for d in ROOT.iterdir():
        if d.is_dir() and "TMDV" in d.name:
            kb_path = d / "assistant_kb.json"
            if kb_path.exists():
                return json.loads(kb_path.read_text(encoding="utf-8"))
    return None


def load_oto_module():
    """Load the Cty TNHH Ô Tô Xe Máy Hoàng Cầu assistant KB if present."""
    for d in ROOT.iterdir():
        if d.is_dir() and "OTO" in d.name:
            kb_path = d / "assistant_kb.json"
            if kb_path.exists():
                return json.loads(kb_path.read_text(encoding="utf-8"))
    return None


def main() -> None:
    tmdv = load_tmdv_module()
    oto = load_oto_module()
    audit_agents = [
        {
            "agent_id": "tham-dinh-kqkd-9t",
            "role_title": "Trợ lý Thẩm định KQKD 9 Tháng 2026",
            "system": "CÔNG TY TNHH Ô TÔ XE MÁY HOÀNG CẦU",
            "responsibilities": [
                "Đối chiếu doanh thu, giá vốn, lợi nhuận gộp, chi phí lãi vay và LNST 9 tháng 2026 tại HC8, HC9, HC11, HC4.",
                "Phát hiện các điểm bất thường (chi phí tiếp khách HC8, lãi suất vay, hoa hồng trả góp)."
            ],
            "system_prompt": "Bạn là Trợ lý Thẩm định KQKD 9 Tháng 2026 của Công ty TNHH Ô tô Xe máy Hoàng Cầu. Chỉ trả lời theo dữ liệu trong financial_audit_2026_9m.json."
        },
        {
            "agent_id": "doi-chieu-hop-dong-vf",
            "role_title": "Trợ lý Đối chiếu Hợp đồng ĐLPP VinFast 2025 vs 2026",
            "system": "Hoàng Cầu & Xe Điện Xanh 365",
            "responsibilities": [
                "So sánh điều khoản Hợp đồng ĐLPP VinFast 2025 và 2026 (chiết khấu, chỉ tiêu, bảo lãnh, cấn trừ công nợ, phạt vi phạm)."
            ],
            "system_prompt": "Bạn là Trợ lý Đối chiếu Hợp đồng ĐLPP VinFast. Chỉ trả lời theo dữ liệu trong vinfast_dealer_contracts_master.json."
        }
    ]
    bundle = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "organization": "Hoàng Cầu & Xe Điện Xanh 365",
        "zero_assumption_rule": (
            "TUYỆT ĐỐI KHÔNG SUY DIỄN SỐ LIỆU: Chỉ trả lời dựa trên dữ liệu thực tế có trong hệ thống, "
            "ghi rõ tên tệp nguồn và thời điểm cập nhật. Nếu không có dữ liệu, ghi rõ 'Không công bố / Chưa có số liệu thực tế'."
        ),
        "agents": load_agents(),
        "tmdv_agents": tmdv.get("agents", []) if tmdv else [],
        "tmdv_data": tmdv.get("data", {}) if tmdv else {},
        "tmdv_meta": {
            "company": tmdv.get("company", "") if tmdv else "",
            "msdn": tmdv.get("msdn", "") if tmdv else "",
            "source_file": tmdv.get("source_file", "") if tmdv else "",
        },
        "oto_agents": oto.get("agents", []) if oto else [],
        "oto_data": oto.get("data", {}) if oto else {},
        "oto_meta": {
            "company": oto.get("company", "") if oto else "",
            "address": oto.get("address", "") if oto else "",
            "branches": oto.get("branches", []) if oto else [],
            "source_files": oto.get("source_files", []) if oto else [],
        },
        "audit_agents": audit_agents,
        "data": load_datasets(),
    }
    out_path = ROOT / "chatbot_kb.json"
    out_path.write_text(json.dumps(bundle, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    size_kb = out_path.stat().st_size / 1024
    print(
        f"Built {out_path} ({size_kb:.1f} KB) with {len(bundle['agents'])} chain agents, "
        f"{len(bundle['tmdv_agents'])} TMDV agents, {len(bundle['oto_agents'])} OTO agents, "
        f"{len(bundle['audit_agents'])} audit agents, and {len(bundle['data'])} datasets."
    )


if __name__ == "__main__":
    main()
