#!/usr/bin/env python3
"""
CLI Assistant for Công ty TNHH Xuất Nhập Khẩu Vinatrade.
Usage:
  python3 scripts/vinatrade_assistant_cli.py "Tổng quan"
  python3 scripts/vinatrade_assistant_cli.py "BCTC 2025"
  python3 scripts/vinatrade_assistant_cli.py "Cont 2026"
  python3 scripts/vinatrade_assistant_cli.py --interactive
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
        return "Chưa có số liệu"
    return f"{v:,.0f} đ"


def answer_query(kb: dict, query: str) -> str:
    q = norm(query)
    d = kb["data"]
    meta = d["metadata"]
    tk = d.get("tong_hop_kqkd", {})
    qds = d.get("hoan_thue_gtgt", [])
    qd = qds[0] if qds else None

    if "cont" in q or "2026" in q:
        c26 = d.get("theo_doi_cont_2026")
        if not c26:
            return "Chưa có dữ liệu TheoDoiCont 2026."
        s = c26["summary"]
        lines = [
            f"[KQKD NĂM 2026 ĐẾN CONT 30 — {meta['company']}]",
            f"  - Số cont phát sinh: {s['so_cont_phat_sinh']} cont (Cont 18–30; Cont 31–34 = 0)",
            f"  - Tổng doanh thu: {fmt_vnd(s['tong_doanh_thu'])} (Xe máy: {fmt_vnd(s['dt_xuat_xe_may'])} | Phụ tùng: {fmt_vnd(s['dt_xuat_phu_tung'])} | Trong nước: {fmt_vnd(s['dt_ban_trong_nuoc'])})",
            f"  - Tổng giá vốn: {fmt_vnd(s['tong_gia_von'])} | Lợi nhuận gộp: {fmt_vnd(s['loi_nhuan_gop'])}",
            f"  - Lợi nhuận tài chính: {fmt_vnd(s['loi_nhuan_tai_chinh'])}",
            f"  - Chi phí trực tiếp từng cont: {fmt_vnd(s['tong_chi_phi_cont'])} | Chi phí chung: {fmt_vnd(s['tong_chi_phi_chung'])}",
            f"  - Lợi nhuận tạm tính 2026: {fmt_vnd(s['loi_nhuan_tam_tinh'])}",
        ]
        for c in c26["conts"]:
            if c["da_phat_sinh"]:
                lines.append(f"    * {c['cont']}: DT {fmt_vnd(c['doanh_thu'])} | LN Gộp {fmt_vnd(c['loi_nhuan_gop'])} | LN Tạm tính {fmt_vnd(c['loi_nhuan_tam_tinh'])}")
        return "\n".join(lines)

    if "2025" in q or "bctc" in q or "3 so" in q:
        qt = d.get("bctc_2025", {}).get("QT", {}).get("summary", {})
        tc = d.get("bctc_2025", {}).get("TC", {}).get("summary", {})
        nb = d.get("bctc_2025", {}).get("NB", {}).get("summary", {})
        return "\n".join(
            [
                f"[ĐỐI CHIẾU BCTC NĂM 2025 (QT = TC + NB) — {meta['company']}]",
                f"  - Doanh thu thuần: QT={fmt_vnd(qt.get('doanh_thu_thuan'))} | TC={fmt_vnd(tc.get('doanh_thu_thuan'))} | NB={fmt_vnd(nb.get('doanh_thu_thuan'))}",
                f"  - Giá vốn hàng bán: QT={fmt_vnd(qt.get('gia_von'))} | TC={fmt_vnd(tc.get('gia_von'))} | NB={fmt_vnd(nb.get('gia_von'))}",
                f"  - Lợi nhuận gộp: QT={fmt_vnd(qt.get('loi_nhuan_gop'))} | TC={fmt_vnd(tc.get('loi_nhuan_gop'))} | NB={fmt_vnd(nb.get('loi_nhuan_gop'))}",
                f"  - Chi phí BH + QLDN: QT={fmt_vnd(qt.get('chi_phi_ban_hang', 0) + qt.get('chi_phi_qldn', 0))} | TC={fmt_vnd(tc.get('chi_phi_ban_hang', 0) + tc.get('chi_phi_qldn', 0))} | NB={fmt_vnd(nb.get('chi_phi_ban_hang', 0) + nb.get('chi_phi_qldn', 0))}",
                f"  - Lợi nhuận sau thuế: QT={fmt_vnd(qt.get('loi_nhuan_sau_thue'))} | TC={fmt_vnd(tc.get('loi_nhuan_sau_thue'))} | NB={fmt_vnd(nb.get('loi_nhuan_sau_thue'))}",
                f"  - Tổng tài sản (31/12/2025): QT={fmt_vnd(qt.get('tong_tai_san'))} | Nợ phải trả={fmt_vnd(qt.get('no_phai_tra'))} | VCSH={fmt_vnd(qt.get('von_chu_so_huu'))}",
            ]
        )

    if "hoan thue" in q or "10827" in q or "gtgt" in q:
        if not qd:
            return "Chưa có dữ liệu Quyết định hoàn thuế."
        d1 = qd["dieu_1_chi_tiet"]
        hs = qd["ho_so_hoan_thue"]
        ht = qd["hinh_thuc_hoan_tra"]
        return "\n".join(
            [
                f"[QUYẾT ĐỊNH HOÀN THUẾ GTGT — {qd['so_quyet_dinh']}]",
                f"  - Ngày ban hành: {qd['ngay_ban_hanh_text']} | Cơ quan: {qd['co_quan_ban_hanh']}",
                f"  - Mã hồ sơ: {hs['ma_ho_so']} | Giấy đề nghị: {hs['so_giay_de_nghi']}",
                f"  - Kỳ hoàn: Q2/2025-Q3/2026 | Tiểu mục: 7551",
                f"  - Số tiền được hoàn: {fmt_vnd(d1['tong_tien_hoan_vnd'])}",
                f"  - STK nhận tiền: {ht['so_tai_khoan']} tại {ht['ngan_hang']}",
            ]
        )

    # Default: Tổng quan KQKD 2025-2026 + Hoàn thuế
    tong_ht = d.get("tong_hop_hoan_thue", {})
    return "\n".join(
        [
            f"[TỔNG HỢP KQKD — {meta['company']} (MST: {meta['tax_id']})]",
            f"  - Năm 2025 (BCTC QT & Cont 1–17): DT {fmt_vnd(tk.get('doanh_thu_2025_qt'))} | LNST {fmt_vnd(tk.get('loi_nhuan_2025_qt'))}",
            f"  - Năm 2026 (Cont 18–30): DT {fmt_vnd(tk.get('doanh_thu_2026_den_cont_30'))} | LN tạm tính {fmt_vnd(tk.get('loi_nhuan_tam_tinh_2026'))}",
            f"  - Lũy kế 2025–2026 ({tk.get('tong_so_cont', 0)} Cont): DT {fmt_vnd(tk.get('tong_doanh_thu_luy_ke'))} | LN {fmt_vnd(tk.get('tong_loi_nhuan_luy_ke'))}",
            f"  - Hoàn thuế GTGT (QĐ 10827/QĐ-TCS26-KDT): {fmt_vnd(tong_ht.get('tong_tien_duoc_hoan_vnd'))}",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Trợ lý CLI Công ty TNHH Xuất Nhập Khẩu Vinatrade")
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
        print(answer_query(kb, "tong quan"))


if __name__ == "__main__":
    main()
