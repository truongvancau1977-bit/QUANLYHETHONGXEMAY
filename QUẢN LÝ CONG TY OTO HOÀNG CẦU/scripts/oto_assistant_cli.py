#!/usr/bin/env python3
"""
CLI Assistant for Công ty TNHH Ô Tô Xe Máy Hoàng Cầu.
Usage:
  python3 scripts/oto_assistant_cli.py "KQKD 9 tháng"
  python3 scripts/oto_assistant_cli.py --interactive
"""

import argparse
import json
import re
import unicodedata
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
KB_PATH = ROOT_DIR / "assistant_kb.json"


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("đ", "d")


def fmt_vnd(v) -> str:
    if v is None:
        return "Chưa có số liệu"
    return f"{v:,.0f} đ"


def answer_query(kb: dict, query: str) -> str:
    q = norm(query)
    d = kb["data"]
    bcqt = d["bcqt_2026"]
    s9 = bcqt["summary_9m"]

    # Month-specific query e.g. "thang 9", "t09", "thang 03"
    m_match = re.search(r"(?:thang|t)\s*0?(\d{1,2})\b", q)
    if m_match:
        m_num = int(m_match.group(1))
        if m_num in (10, 11, 12) and "cong no" not in q and "tmhc" not in q:
            return (
                f"[KQKD THÁNG {m_num:02d}/2026 — Ô TÔ HOÀNG CẦU]\n"
                f"  - Chưa có số liệu thực tế trong file KQKD QT HC8, HC9, HC11 NĂM 2026.xlsx (các cột Tháng {m_num:02d} đang để 0 / #VALUE!)."
            )
        if 1 <= m_num <= 9 and "lai vay" not in q and "ton kho" not in q and "cong no" not in q:
            m_key = f"{m_num:02d}"
            ms = bcqt["monthly_summary"][m_key]
            lines = [
                f"[KQKD THÁNG {m_key}/2026 — Ô TÔ HOÀNG CẦU]",
                f"  - SL xe bán: {ms['sl_xe_ban']:,.0f} chiếc",
                f"  - Tổng doanh thu: {fmt_vnd(ms['tong_doanh_thu'])}",
                f"  - Lợi nhuận gộp: {fmt_vnd(ms['tong_loi_nhuan_gop'])}",
                f"  - Tổng chi phí: {fmt_vnd(ms['tong_chi_phi'])} (Lãi vay: {fmt_vnd(ms['lai_vay'])})",
                f"  - Thu nhập khác: {fmt_vnd(ms['tong_thu_nhap_khac'])}",
                f"  - LN sau thuế: {fmt_vnd(ms['loi_nhuan_sau_thue'])}",
                "  Chi tiết theo chi nhánh:",
            ]
            for b, info in ms["by_branch"].items():
                lines.append(
                    f"    * {b}: {info['sl_xe']:,.0f} xe | DT {fmt_vnd(info['doanh_thu'])} | LNST {fmt_vnd(info['loi_nhuan_sau_thue'])}"
                )
            return "\n".join(lines)

    if "lai vay" in q or "pb lai vay" in q or "ton kho" in q:
        lines = ["[PHÂN BỔ LÃI VAY & TỒN KHO 2026 (T1–T9)]"]
        for row in d["phan_bo_lai_vay_2026"]:
            b_str = ", ".join(
                f"{b}: {fmt_vnd(v['lai_vay'])}" for b, v in row["branches"].items()
            )
            lines.append(
                f"  - T{row['month']}: Tổng tồn {fmt_vnd(row['tong_ton_kho'])} | Tổng lãi vay {fmt_vnd(row['tong_lai_vay'])} ({b_str})"
            )
        return "\n".join(lines)

    if "chi phi" in q:
        lines = ["[TOP 12 KHOẢN CHI PHÍ HOẠT ĐỘNG LỚN NHẤT 9T/2026]"]
        for item in bcqt["expenses_9m"][:12]:
            if item["total_9m"] > 0:
                lines.append(f"  - {item['chi_tieu']}: {fmt_vnd(item['total_9m'])}")
        return "\n".join(lines)

    if "hoa hong" in q or "tra gop" in q or "thu nhap khac" in q or "ban linh" in q or "ctkm" in q:
        lines = ["[THU NHẬP KHÁC & HOA HỒNG TRẢ GÓP 9T/2026]"]
        for item in bcqt["other_income_9m"]:
            lines.append(f"  - {item['chi_tieu']}: {fmt_vnd(item['total_9m'])}")
        ctkm = d["ctkm_ban_linh_exciter"]
        lines.append(f"\n[CTKM {ctkm['ten_chuong_trinh']}]")
        lines.append(f"  - Số phiếu chi: {ctkm['so_phieu']} | Tổng tiền: {fmt_vnd(ctkm['tong_tien_chi'])}")
        return "\n".join(lines)

    if "cong no" in q or "tmhc" in q or "noi bo" in q:
        ic = d["cong_no_noi_bo_tmhc"]
        lines = [
            "[CÔNG NỢ NỘI BỘ Ô TÔ HOÀNG CẦU <-> TM DV HOÀNG CẦU (T10/2026)]",
            f"  - Ô Tô phải thu từ TMHC: {fmt_vnd(ic['oto_phai_thu_tu_tmhc_t10'])}",
            f"  - Ô Tô phải trả cho TMHC: {fmt_vnd(ic['oto_phai_tra_cho_tmhc_t10'])}",
            f"  - Chênh lệch ròng Ô Tô phải thu: {fmt_vnd(ic['oto_rong_phai_thu_t10'])}",
        ]
        for it in ic["items"]:
            lines.append(f"  - {it['mo_ta']}: T10 = {fmt_vnd(it['thang_10_2026'])}")
        return "\n".join(lines)

    if "mat bang" in q or "thue nha" in q or "thue" in q:
        lines = ["[LỊCH THUÊ MẶT BẰNG & THUẾ (2026–2030)]"]
        for p in d["thue_mat_bang"]:
            lines.append(
                f"  - {p['giai_doan']} ({p['ghi_chu']}): {fmt_vnd(p['gia_thue_chua_thue_thang'])}/tháng | "
                f"Thuế/kỳ (3 tháng): {fmt_vnd(p['tong_dong_thue_ky'])}"
            )
        return "\n".join(lines)

    # Default: 9M summary
    lines = [
        f"[TỔNG HỢP KQKD 9 THÁNG 2026 — {kb['company']}]",
        f"  - Tổng SL xe bán: {s9['sl_xe_ban']:,.0f} chiếc",
        f"  - Tổng doanh thu: {fmt_vnd(s9['tong_doanh_thu'])}",
        f"  - Tổng lợi nhuận gộp: {fmt_vnd(s9['tong_loi_nhuan_gop'])}",
        f"  - Tổng chi phí: {fmt_vnd(s9['tong_chi_phi'])} (Lãi vay: {fmt_vnd(s9['lai_vay'])})",
        f"  - Tổng thu nhập khác: {fmt_vnd(s9['tong_thu_nhap_khac'])}",
        f"  - Lợi nhuận sau thuế 9T: {fmt_vnd(s9['loi_nhuan_sau_thue'])}",
        "  Theo chi nhánh:",
    ]
    for b, info in bcqt["branch_9m_summary"].items():
        if info["sl_xe_ban"] == 0 and info["tong_doanh_thu"] == 0:
            continue
        lines.append(
            f"    * {b}: {info['sl_xe_ban']:,.0f} xe | DT {fmt_vnd(info['tong_doanh_thu'])} | LNST {fmt_vnd(info['loi_nhuan_sau_thue'])}"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Trợ lý CLI Công ty TNHH Ô Tô Xe Máy Hoàng Cầu")
    parser.add_argument("query", nargs="?", help="Câu hỏi tra cứu")
    parser.add_argument("--interactive", "-i", action="store_true", help="Chế độ hỏi đáp liên tục")
    args = parser.parse_args()

    kb = json.loads(KB_PATH.read_text(encoding="utf-8"))
    if args.interactive:
        print(f"=== {kb['company']} (CLI Offline) — Gõ 'exit' để thoát ===")
        while True:
            try:
                q = input("\nBạn: ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if not q or q.lower() in {"exit", "quit", "q"}:
                break
            print("\nTrợ lý:\n" + answer_query(kb, q))
    elif args.query:
        print(answer_query(kb, args.query))
    else:
        print(answer_query(kb, "tong quan 9 thang"))


if __name__ == "__main__":
    main()
