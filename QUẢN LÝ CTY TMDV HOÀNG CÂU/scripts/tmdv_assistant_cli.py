#!/usr/bin/env python3
"""
CLI Assistant for Công ty TNHH MTV TM DV Hoàng Cầu (MSDN: 3700789258).
Usage:
  python3 scripts/tmdv_assistant_cli.py "KQKD tháng 10"
  python3 scripts/tmdv_assistant_cli.py --interactive
"""

import argparse
import json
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
        return "Không có số liệu"
    return f"{v:,.0f} đ"


def answer_query(kb: dict, query: str) -> str:
    q = norm(query)
    d = kb["data"]
    k9 = d["kqkd_thang_9_2026"]["key_metrics"]
    k10 = d["kqkd_thang_10_2026"]["key_metrics"]

    if "641" in q or "chi phi ban hang" in q:
        rows = d["chi_phi_ban_hang_tk641"]["rows"]
        total_row = next((r for r in rows if "TOTAL" in r["danh_muc"].upper() or "TỔNG" in r["danh_muc"].upper()), None)
        lines = ["[CHI PHÍ BÁN HÀNG TK 641 - THÁNG 10/2026]"]
        if total_row:
            for b, val in total_row["values"].items():
                lines.append(f"  - {b}: {fmt_vnd(val)}")
        return "\n".join(lines)

    if "642" in q or "quan ly" in q:
        lines = ["[CHI PHÍ QUẢN LÝ DOANH NGHIỆP TK 642 - THÁNG 10/2026]"]
        for r in d["chi_phi_quan_ly_tk642"]["rows"][:12]:
            if r["dien_giai"]:
                lines.append(f"  - {r['dien_giai']}: {fmt_vnd(r['so_tien'])}")
        return "\n".join(lines)

    if "bu ton" in q:
        bt = d["bu_ton_vinfast_2026"]
        lines = [
            f"[BÙ TỒN VINFAST 2026]",
            f"  - Tổng số VIN: {bt['total_vins']}",
            f"  - Tổng tiền tính toán: {fmt_vnd(bt['calculated_total_bu_ton'])}",
            f"  - Số ghi nhận dòng tổng: {fmt_vnd(bt['sheet_reported_total'])}",
        ]
        for m, info in list(bt["by_model"].items())[:8]:
            lines.append(f"  - {m}: {info['count']} xe = {fmt_vnd(info['amount'])}")
        return "\n".join(lines)

    if "claim" in q or "phai thu" in q or "vinfast" in q:
        s = d["cong_no_phai_thu_vf"]["summary"]
        return "\n".join([
            "[CÔNG NỢ PHẢI THU VINFAST - CLAIM XANH 365]",
            f"  - Tổng cộng được trừ: {fmt_vnd(s.get('tong_cong_duoc_tru'))}",
            f"  - Đã cấn trừ T10+T1/2026: {fmt_vnd(s.get('da_can_tru_t10_t1_2026'))}",
            f"  - Còn lại phải thu từ VF: {fmt_vnd(s.get('con_lai_phai_thu_tu_vf'))}",
        ])

    if "511" in q or "tra gop" in q or "ban hang" in q:
        s511 = d["doanh_thu_chi_tiet_511"]
        t = s511["totals_vnd"]
        lines = [
            f"[CHI TIẾT BÁN HÀNG TK 511 - THÁNG 10/2026] ({s511['total_transactions']} giao dịch)",
            f"  - Tổng tiền xe: {fmt_vnd(t['so_tien_xe'])}",
            f"  - Tổng tiền đăng ký: {fmt_vnd(t['so_tien_dang_ky'])}",
            f"  - Tổng tiền trả góp: {fmt_vnd(t['tien_tra_gop'])}",
            f"  - Tổng tiền phụ kiện: {fmt_vnd(t['tien_phu_kien'])}",
        ]
        for store, info in s511["by_store"].items():
            lines.append(f"  - {store}: {info['count']} GD | {fmt_vnd(info['tien_xe'])}")
        return "\n".join(lines)

    # Default: KQKD T9 vs T10
    lines = [
        f"[KQKD {kb['company']} - THÁNG 09 vs THÁNG 10/2026]",
        f"  - Tổng xe bán: T9 = {k9['tong_so_luong_xe_ban']['TOTAL']} | T10 = {k10['tong_so_luong_xe_ban']['TOTAL']}",
        f"  - Tổng doanh thu: T9 = {fmt_vnd(k9['tong_doanh_thu']['TOTAL'])} | T10 = {fmt_vnd(k10['tong_doanh_thu']['TOTAL'])}",
        f"  - Tổng chi phí (641+642): T9 = {fmt_vnd(k9['tong_chi_phi']['TOTAL'])} | T10 = {fmt_vnd(k10['tong_chi_phi']['TOTAL'])}",
        f"  - Lợi nhuận sau thuế: T9 = {fmt_vnd(k9['loi_nhuan_sau_thue']['TOTAL'])} | T10 = {fmt_vnd(k10['loi_nhuan_sau_thue']['TOTAL'])}",
        "  - LNST T10 theo chi nhánh:",
    ]
    for b in d["kqkd_thang_10_2026"]["branches"]:
        lines.append(f"      * {b}: {fmt_vnd(k10['loi_nhuan_sau_thue'].get(b))}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Trợ lý CLI - Công ty TNHH MTV TM DV Hoàng Cầu")
    parser.add_argument("query", nargs="*", help="Câu hỏi cần tra cứu")
    parser.add_argument("--interactive", "-i", action="store_true", help="Chế độ hỏi đáp tương tác")
    args = parser.parse_args()

    kb = json.loads(KB_PATH.read_text(encoding="utf-8"))
    if args.interactive or not args.query:
        print(f"=== TRỢ LÝ {kb['company']} (MSDN: {kb['msdn']}) ===")
        print("Nhập câu hỏi (gõ 'exit' để thoát):")
        while True:
            try:
                q = input("\n> ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if not q or q.lower() in ("exit", "quit", "thoat"):
                break
            print(answer_query(kb, q))
    else:
        print(answer_query(kb, " ".join(args.query)))


if __name__ == "__main__":
    main()
