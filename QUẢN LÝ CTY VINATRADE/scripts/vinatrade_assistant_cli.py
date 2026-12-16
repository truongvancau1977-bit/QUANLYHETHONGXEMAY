#!/usr/bin/env python3
"""
CLI Assistant for Công ty TNHH Xuất Nhập Khẩu Vinatrade.
Usage:
  python3 scripts/vinatrade_assistant_cli.py "Tổng quan"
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
    qds = d.get("hoan_thue_gtgt", [])
    qd = qds[0] if qds else None

    if "chua co" in q or "thieu" in q or "kqkd" in q or "doanh thu" in q or "cong no" in q or "ton kho" in q or "luong" in q:
        lines = [
            f"[TRẠNG THÁI DỮ LIỆU CHƯA CÓ TRONG DATA/ — {meta['short_name'].upper()}]",
        ]
        for gap in d.get("data_gaps", []):
            lines.append(f"  - {gap['hang_muc']}: {gap['trang_thai']} ({gap['ghi_chu']})")
        return "\n".join(lines)

    if "tep" in q or "file" in q or "danh muc" in q or "data/" in q or "nguon" in q:
        inv = d["data_inventory"]
        lines = [f"[DANH MỤC TỆP NGUỒN TRONG DATA/ ({inv['total_source_files']} tệp)]"]
        for f in inv["files"]:
            lines.append(f"  - {f['relative_path']} ({f['size_bytes']:,} bytes)")
        return "\n".join(lines)

    if "ngan hang" in q or "tai khoan" in q or "stk" in q or "chuyen khoan" in q or "techcombank" in q:
        bank = meta["bank_account"]
        return "\n".join(
            [
                f"[TÀI KHOẢN NGÂN HÀNG NHẬN HOÀN THUẾ — {meta['company']}]",
                f"  - Chủ tài khoản: {bank['account_holder']}",
                f"  - Số tài khoản: {bank['account_number']}",
                f"  - Ngân hàng: {bank['bank_name']}",
                "  - Hình thức hoàn trả: Chuyển khoản (Theo QĐ 10827/QĐ-TCS26-KDT)",
            ]
        )

    if "can cu" in q or "phap ly" in q or "nghi dinh" in q or "nguoi ky" in q or "thi hanh" in q or "dieu 2" in q:
        if not qd:
            return "Chưa có dữ liệu Quyết định hoàn thuế trong DATA/."
        lines = [
            f"[CĂN CỨ PHÁP LÝ & HIỆU LỰC — {qd['so_quyet_dinh']}]",
            f"  - Cơ quan ban hành: {qd['co_quan_ban_hanh']}",
            f"  - Người ký: {qd['nguoi_ky']}",
            f"  - Đơn vị đề nghị: {qd['don_vi_de_nghi']}",
            f"  - Hiệu lực: {qd['hieu_luc_va_thi_hanh']['hieu_luc']}",
            "  - Căn cứ pháp lý:",
        ]
        for cc in qd["can_cu_phap_ly"]:
            lines.append(f"    * {cc}")
        return "\n".join(lines)

    if "hoan thue" in q or "10827" in q or "tieu muc" in q or "ky hoan" in q or "gtgt" in q or "ho so" in q:
        if not qd:
            return "Chưa có dữ liệu Quyết định hoàn thuế trong DATA/."
        d1 = qd["dieu_1_chi_tiet"]
        hs = qd["ho_so_hoan_thue"]
        ht = qd["hinh_thuc_hoan_tra"]
        return "\n".join(
            [
                f"[QUYẾT ĐỊNH HOÀN THUẾ GTGT — {qd['so_quyet_dinh']}]",
                f"  - Ngày ban hành: {qd['ngay_ban_hanh_text']}",
                f"  - Cơ quan ban hành: {qd['co_quan_ban_hanh']}",
                f"  - Mã hồ sơ: {hs['ma_ho_so']} | Giấy đề nghị: {hs['so_giay_de_nghi']} ({hs['ngay_giay_de_nghi_text']})",
                f"  - Người nộp thuế: {d1['nguoi_nop_thue']} (MST: {d1['ma_so_thue']})",
                f"  - Địa chỉ: {d1['dia_chi']}",
                f"  - Kỳ hoàn: Q2/2025-Q3/2026 | Tiểu mục: 7551",
                f"  - Số tiền được hoàn: {fmt_vnd(d1['tong_tien_hoan_vnd'])} ({d1['tong_tien_hoan_bang_chu']})",
                f"  - Trường hợp: Hoàn thuế GTGT đối với trường hợp XK theo Điều 29 Nghị định 181/NĐ-CP ngày 01/07/2025",
                f"  - Hình thức: {ht['phuong_thuc']} — STK {ht['so_tai_khoan']} tại {ht['ngan_hang']}",
                f"  - Nguồn chứng từ: {qd['source_file']}",
            ]
        )

    # Default: Tổng quan Vinatrade
    tong = d["tong_hop_hoan_thue"]
    inv = d["data_inventory"]
    bank = meta["bank_account"]
    lines = [
        f"[TỔNG QUAN DỮ LIỆU — {meta['company']}]",
        f"  - Mã số thuế: {meta['tax_id']}",
        f"  - Địa chỉ: {meta['address']}",
        f"  - Ngân hàng nhận hoàn thuế: STK {bank['account_number']} — {bank['bank_name']}",
        f"  - Số tệp nguồn trong DATA/: {inv['total_source_files']} tệp ({', '.join(meta['source_files'])})",
        f"  - Quyết định hoàn thuế đã ghi nhận: {tong['so_quyet_dinh']} QĐ — Tổng tiền hoàn: {fmt_vnd(tong['tong_tien_duoc_hoan_vnd'])}",
        "  - Lưu ý Zero-Assumption: Chưa có dữ liệu KQKD, công nợ, tồn kho hoặc bảng lương trong DATA/.",
    ]
    return "\n".join(lines)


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
