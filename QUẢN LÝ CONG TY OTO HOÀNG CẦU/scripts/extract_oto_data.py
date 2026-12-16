#!/usr/bin/env python3
"""
Extract verified operational & financial data for Công ty TNHH Ô Tô Xe Máy Hoàng Cầu
from DATA/KQKD QT HC8, HC9, HC11 NĂM 2026.xlsx and DATA/KQKD THÁNG 10.2026 điều chỉnh ok 1.xlsx.

Outputs:
  - DATA/oto_hoang_cau_master_data.json
  - DATA/BAO_CAO_DU_LIEU_OTO_HOANG_CAU.md
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import openpyxl

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "DATA"
OUT_JSON = DATA_DIR / "oto_hoang_cau_master_data.json"
OUT_MD = DATA_DIR / "BAO_CAO_DU_LIEU_OTO_HOANG_CAU.md"

EXCEL_ERRORS = {"#REF!", "#VALUE!", "#DIV/0!", "#N/A", "#NAME?", "#NUM!"}


def find_excel_files() -> tuple[Path, Path | None]:
    qt_file = None
    tmdv_file = None
    for p in sorted(DATA_DIR.iterdir()):
        if p.suffix.lower() == ".xlsx" and not p.name.startswith("~$"):
            if "HC8" in p.name or "QT" in p.name:
                qt_file = p
            elif "THÁNG 10" in p.name or "THANG 10" in p.name:
                tmdv_file = p
    if qt_file is None:
        raise FileNotFoundError("Không tìm thấy file KQKD QT HC8, HC9, HC11 trong DATA/")
    return qt_file, tmdv_file


def clean_num(val: Any) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    if not s or s in EXCEL_ERRORS:
        return None
    try:
        return float(s.replace(",", ""))
    except ValueError:
        return None


def norm_branch(b: Any) -> str:
    if b is None:
        return ""
    s = str(b).strip().upper().replace("  ", " ")
    if s in ("HC 11", "HC11"):
        return "HC11"
    if s in ("HC 8", "HC8"):
        return "HC8"
    if s in ("HC 9", "HC9"):
        return "HC9"
    if s in ("HC 4", "HC4"):
        return "HC4"
    if s in ("HC 10", "HC10"):
        return "HC10"
    return s


def fmt_vnd(v: float | None) -> str:
    if v is None:
        return "Chưa có số liệu"
    return f"{v:,.0f} đ"


def fmt_int(v: float | None) -> str:
    if v is None:
        return "—"
    return f"{v:,.0f}"


def extract_bcqt_2026(wb: openpyxl.Workbook) -> dict[str, Any]:
    ws = wb["BCQT 2026"]

    # Map columns to (month_key, branch)
    # Row 6 has month headers, Row 7 has branch headers
    col_map: list[tuple[int, str, str]] = []
    current_month = ""
    for c in range(3, 52):
        r6 = ws.cell(6, c).value
        r7 = ws.cell(7, c).value
        if r6 is not None:
            s6 = str(r6).strip()
            m_match = re.search(r"(\d{1,2})", s6)
            if m_match:
                m_num = int(m_match.group(1))
                if 1 <= m_num <= 12:
                    current_month = f"{m_num:02d}"
        branch = norm_branch(r7)
        if current_month and branch:
            col_map.append((c, current_month, branch))

    # Sheet totals cols 54..57: HC8, HC9, HC11, HC4; col 58: Cộng công ty
    total_cols = [(54, "HC8"), (55, "HC9"), (56, "HC11"), (57, "HC4")]

    active_months = [f"{m:02d}" for m in range(1, 10)]
    pending_months = ["10", "11", "12"]

    rows: list[dict[str, Any]] = []
    current_section = ""
    for r in range(8, 134):
        stt = ws.cell(r, 1).value
        chi_tieu = ws.cell(r, 2).value
        if stt is None and chi_tieu is None:
            continue
        stt_str = str(stt).strip() if stt is not None else ""
        ct_str = str(chi_tieu).strip() if chi_tieu is not None else ""
        if stt_str.endswith("/") or (stt_str and not ct_str):
            current_section = ct_str or stt_str

        by_month: dict[str, dict[str, float | None]] = {}
        for m in active_months:
            by_month[m] = {}

        for c, m, b in col_map:
            if m not in active_months:
                continue
            val = clean_num(ws.cell(r, c).value)
            by_month[m][b] = val

        # Compute monthly totals (excluding unit-average rows 14, 15)
        is_avg_row = r in (14, 15)
        for m in active_months:
            vals = [v for v in by_month[m].values() if v is not None]
            if is_avg_row:
                by_month[m]["total"] = None
            else:
                by_month[m]["total"] = sum(vals) if vals else None

        sheet_branch_totals = {}
        for c, b in total_cols:
            sheet_branch_totals[b] = clean_num(ws.cell(r, c).value)

        raw_c58 = ws.cell(r, 58).value
        c58_num = clean_num(raw_c58)
        c58_error = str(raw_c58).strip() if (c58_num is None and raw_c58 is not None) else None

        if is_avg_row:
            computed_9m = None
        else:
            m_totals = [by_month[m]["total"] for m in active_months if by_month[m]["total"] is not None]
            computed_9m = sum(m_totals) if m_totals else None

        rows.append({
            "row_num": r,
            "stt": stt_str,
            "chi_tieu": ct_str or stt_str,
            "section": current_section,
            "by_month": by_month,
            "sheet_branch_totals": sheet_branch_totals,
            "sheet_company_total_raw": c58_num if c58_num is not None else c58_error,
            "computed_9m_total": computed_9m,
        })

    row_by_num = {item["row_num"]: item for item in rows}

    def get_month_metric(rnum: int, m: str) -> float | None:
        item = row_by_num.get(rnum)
        if not item:
            return None
        return item["by_month"].get(m, {}).get("total")

    def get_9m_metric(rnum: int) -> float | None:
        item = row_by_num.get(rnum)
        return item["computed_9m_total"] if item else None

    def sum_rows_month(rnums: list[int], m: str) -> float | None:
        vals = [get_month_metric(rn, m) for rn in rnums]
        valid = [v for v in vals if v is not None]
        return sum(valid) if valid else None

    def sum_rows_9m(rnums: list[int]) -> float | None:
        vals = [get_9m_metric(rn) for rn in rnums]
        valid = [v for v in vals if v is not None]
        return sum(valid) if valid else None

    monthly_summary = {}
    for m in active_months:
        # Branch breakdown for key metrics
        branches_m = {}
        for b in ["HC8", "HC9", "HC11", "HC4", "HC10"]:
            sl = row_by_num[8]["by_month"][m].get(b)
            dt = row_by_num[16]["by_month"][m].get(b)
            gv = row_by_num[43]["by_month"][m].get(b)
            lng = row_by_num[67]["by_month"][m].get(b)
            cp = row_by_num[94]["by_month"][m].get(b)
            lv = row_by_num[93]["by_month"][m].get(b)
            tnk = row_by_num[120]["by_month"][m].get(b)
            lnst = row_by_num[133]["by_month"][m].get(b)
            if any(x is not None for x in (sl, dt, lnst)):
                branches_m[b] = {
                    "sl_xe": sl,
                    "doanh_thu": dt,
                    "gia_von": gv,
                    "loi_nhuan_gop": lng,
                    "tong_chi_phi": cp,
                    "lai_vay": lv,
                    "thu_nhap_khac": tnk,
                    "loi_nhuan_sau_thue": lnst,
                }

        monthly_summary[m] = {
            "sl_xe_ban": get_month_metric(8, m),
            "sl_ban_le_yamaha_yadea": get_month_metric(9, m),
            "sl_ban_le_hang_khac": get_month_metric(10, m),
            "sl_ban_le_nhap_khau": get_month_metric(11, m),
            "sl_ban_si_hoang_cau": get_month_metric(12, m),
            "sl_ban_si_dn_khac": get_month_metric(13, m),
            "tong_doanh_thu": get_month_metric(16, m),
            "dt_xe_may": sum_rows_month([18, 19, 20, 21, 22], m),
            "dt_phu_tung": sum_rows_month([24, 25, 26, 27, 28, 29], m),
            "dt_dich_vu": sum_rows_month([31, 32, 33, 34, 35, 36], m),
            "dt_khac": sum_rows_month([38, 39], m),
            "chiet_khau_hang_ban": get_month_metric(40, m),
            "tong_gia_von": get_month_metric(43, m),
            "tong_loi_nhuan_gop": get_month_metric(67, m),
            "doanh_thu_tai_chinh": get_month_metric(91, m),
            "chi_phi_tai_chinh": get_month_metric(92, m),
            "lai_vay": get_month_metric(93, m),
            "tong_chi_phi": get_month_metric(94, m),
            "tong_thu_nhap_khac": get_month_metric(120, m),
            "hoa_hong_tra_gop": get_month_metric(121, m),
            "thu_nhap_ct_hang": get_month_metric(128, m),
            "loi_nhuan_truoc_thue": get_month_metric(131, m),
            "thue_tndn": get_month_metric(132, m),
            "loi_nhuan_sau_thue": get_month_metric(133, m),
            "by_branch": branches_m,
        }

    # Branch 9M summary
    branch_9m_summary = {}
    for b in ["HC8", "HC9", "HC11", "HC4", "HC10"]:
        def b_sum(rnum: int) -> float:
            return sum(
                row_by_num[rnum]["by_month"][m].get(b) or 0.0
                for m in active_months
            )
        branch_9m_summary[b] = {
            "sl_xe_ban": b_sum(8),
            "sl_ban_le": b_sum(9) + b_sum(10) + b_sum(11),
            "sl_ban_si": b_sum(12) + b_sum(13),
            "tong_doanh_thu": b_sum(16),
            "tong_gia_von": b_sum(43),
            "tong_loi_nhuan_gop": b_sum(67),
            "lai_vay": b_sum(93),
            "tong_chi_phi": b_sum(94),
            "tong_thu_nhap_khac": b_sum(120),
            "loi_nhuan_sau_thue": b_sum(133),
        }

    # Expense breakdown 9M (rows 95..119)
    expenses_9m = []
    for r in range(95, 120):
        item = row_by_num.get(r)
        if item:
            expenses_9m.append({
                "row_num": r,
                "chi_tieu": item["chi_tieu"],
                "total_9m": item["computed_9m_total"] or 0.0,
                "by_branch_9m": {
                    b: sum(item["by_month"][m].get(b) or 0.0 for m in active_months)
                    for b in ["HC8", "HC9", "HC11", "HC4"]
                },
            })
    expenses_9m.sort(key=lambda x: x["total_9m"], reverse=True)

    # Other income breakdown 9M (rows 121..130)
    other_income_9m = []
    for r in range(121, 131):
        item = row_by_num.get(r)
        if item:
            other_income_9m.append({
                "row_num": r,
                "chi_tieu": item["chi_tieu"],
                "total_9m": item["computed_9m_total"] or 0.0,
            })

    summary_9m = {
        "sl_xe_ban": get_9m_metric(8),
        "sl_ban_le_yamaha_yadea": get_9m_metric(9),
        "sl_ban_le_hang_khac": get_9m_metric(10),
        "sl_ban_le_nhap_khau": get_9m_metric(11),
        "sl_ban_si_hoang_cau": get_9m_metric(12),
        "sl_ban_si_dn_khac": get_9m_metric(13),
        "tong_doanh_thu": get_9m_metric(16),
        "dt_xe_may": sum_rows_9m([18, 19, 20, 21, 22]),
        "dt_phu_tung": sum_rows_9m([24, 25, 26, 27, 28, 29]),
        "dt_dich_vu": sum_rows_9m([31, 32, 33, 34, 35, 36]),
        "dt_khac": sum_rows_9m([38, 39]),
        "chiet_khau_hang_ban": get_9m_metric(40),
        "tong_gia_von": get_9m_metric(43),
        "tong_loi_nhuan_gop": get_9m_metric(67),
        "doanh_thu_tai_chinh": get_9m_metric(91),
        "chi_phi_tai_chinh": get_9m_metric(92),
        "lai_vay": get_9m_metric(93),
        "tong_chi_phi": get_9m_metric(94),
        "tong_thu_nhap_khac": get_9m_metric(120),
        "hoa_hong_tra_gop": get_9m_metric(121),
        "thu_nhap_ct_hang": get_9m_metric(128),
        "loi_nhuan_truoc_thue": get_9m_metric(131),
        "thue_tndn": get_9m_metric(132),
        "loi_nhuan_sau_thue": get_9m_metric(133),
    }

    return {
        "company": str(ws.cell(1, 1).value or "").strip(),
        "address": str(ws.cell(2, 1).value or "").strip(),
        "report_title": str(ws.cell(3, 1).value or "").strip(),
        "active_months": active_months,
        "pending_months": pending_months,
        "summary_9m": summary_9m,
        "branch_9m_summary": branch_9m_summary,
        "monthly_summary": monthly_summary,
        "expenses_9m": expenses_9m,
        "other_income_9m": other_income_9m,
        "all_rows": rows,
    }


def extract_pb_lai_vay(wb: openpyxl.Workbook) -> list[dict[str, Any]]:
    ws = wb["pb lãi vay"]
    blocks = [
        ("01", 1, 1), ("02", 15, 1), ("03", 27, 1), ("08", 39, 1), ("09", 51, 1),
        ("04", 1, 8), ("05", 15, 8), ("06", 27, 8), ("07", 39, 8),
    ]
    results = []
    for m, start_r, start_c in blocks:
        # Allocation rows are at start_r + 6 (Tong ton) and start_r + 7..10 (HC8, HC9, HC11, HC4)
        total_stock = clean_num(ws.cell(start_r + 6, start_c + 1).value)
        total_interest = clean_num(ws.cell(start_r + 6, start_c + 2).value)
        branches = {}
        for offset in range(7, 11):
            b_name = norm_branch(ws.cell(start_r + offset, start_c).value)
            stock = clean_num(ws.cell(start_r + offset, start_c + 1).value)
            interest = clean_num(ws.cell(start_r + offset, start_c + 2).value)
            if b_name:
                branches[b_name] = {"ton_kho": stock, "lai_vay": interest}
        results.append({
            "month": m,
            "label": str(ws.cell(start_r, start_c).value or f"Lãi vay T{int(m)}.26").strip(),
            "tong_ton_kho": total_stock,
            "tong_lai_vay": total_interest,
            "branches": branches,
        })
    results.sort(key=lambda x: x["month"])
    return results


def extract_lease_tax(wb: openpyxl.Workbook) -> list[dict[str, Any]]:
    ws = wb["Sheet2"]
    periods = []
    for r in (1, 8, 15):
        period_label = str(ws.cell(r, 1).value or "").strip()
        ky = str(ws.cell(r + 2, 1).value or "").strip()
        gia_thue_thang = clean_num(ws.cell(r + 2, 2).value)
        dt_tinh_thue = clean_num(ws.cell(r + 2, 3).value)
        gia_thue_ky = clean_num(ws.cell(r + 2, 4).value)
        ghi_chu = str(ws.cell(r + 2, 5).value or "").strip()
        gtgt_5 = clean_num(ws.cell(r + 4, 3).value)
        tncn_5 = clean_num(ws.cell(r + 5, 3).value)
        tong_thue = clean_num(ws.cell(r + 6, 3).value)
        periods.append({
            "giai_doan": period_label,
            "ky_thanh_toan": ky,
            "gia_thue_chua_thue_thang": gia_thue_thang,
            "dt_tinh_thue_ky": dt_tinh_thue,
            "gia_thue_chua_thue_ky": gia_thue_ky,
            "ghi_chu": ghi_chu,
            "thue_gtgt_5pct": gtgt_5,
            "thue_tncn_5pct": tncn_5,
            "tong_dong_thue_ky": tong_thue,
        })
    return periods


def extract_ctkm_ban_linh(wb: openpyxl.Workbook) -> dict[str, Any]:
    ws = wb["bản lĩnh"]
    vouchers = []
    total = 0.0
    for r in range(2, ws.max_row + 1):
        ngay_ct = ws.cell(r, 1).value
        so_ct = ws.cell(r, 3).value
        if so_ct is None:
            continue
        amt = clean_num(ws.cell(r, 8).value) or 0.0
        total += amt
        vouchers.append({
            "ngay_chung_tu": ngay_ct.strftime("%Y-%m-%d") if hasattr(ngay_ct, "strftime") else str(ngay_ct),
            "so_chung_tu": str(so_ct).strip(),
            "khach_hang": str(ws.cell(r, 4).value or "").strip(),
            "hinh_thuc": str(ws.cell(r, 6).value or "").strip(),
            "so_tien": amt,
            "noi_dung": str(ws.cell(r, 9).value or "").replace("_x000D_\n", " ").strip(),
        })
    return {
        "ten_chuong_trinh": "BẢN LĨNH EXCITER - CHỐT DEAL CỰC CHẤT",
        "so_phieu": len(vouchers),
        "tong_tien_chi": total,
        "vouchers": vouchers,
    }


def extract_intercompany_tmhc(tmdv_file: Path | None) -> dict[str, Any]:
    if tmdv_file is None or not tmdv_file.exists():
        return {"available": False, "items": []}
    wb = openpyxl.load_workbook(tmdv_file, read_only=True, data_only=True)
    ws = wb["TỒN KHO -CN"]
    target_rows = {
        33: ("tmhc_phai_tra_oto", "TMHC phải trả: Công ty Ô tô xe máy trả góp và PT nội bộ"),
        34: ("tmhc_phai_tra_oto", "TMHC phải trả: Công ty Ô tô xe máy TC (xe máy) và PT"),
        41: ("tmhc_phai_tra_oto", "TMHC phải trả: Công Ty TNHH Ô Tô Xe Máy Hoàng Cầu"),
        52: ("tmhc_phai_thu_oto", "TMHC phải thu: Công ty Ô tô xe máy nội bộ"),
        56: ("tmhc_phai_thu_oto", "TMHC phải thu: Phải thu biển số Yamaha (HC8+HC9+HC11+HC4)"),
        61: ("tmhc_phai_thu_oto", "TMHC phải thu: Tiền đặt cọc HC4 (TM đặt cọc cho bên Ô Tô)"),
    }
    months = [f"{m:02d}" for m in range(1, 11)]
    items = []
    for r_idx, row in enumerate(ws.iter_rows(max_row=65, max_col=14, values_only=True), 1):
        if r_idx in target_rows:
            loai, desc = target_rows[r_idx]
            by_month = {}
            for i, m in enumerate(months):
                by_month[m] = clean_num(row[2 + i]) if len(row) > 2 + i else None
            items.append({
                "row_num": r_idx,
                "loai": loai,
                "khoan_muc_goc": str(row[0] or "").strip(),
                "mo_ta": desc,
                "by_month": by_month,
                "thang_10_2026": by_month.get("10"),
            })
    wb.close()

    # Compute T10 net position from OTO perspective
    oto_phai_thu_t10 = sum(
        (it["thang_10_2026"] or 0.0) for it in items if it["loai"] == "tmhc_phai_tra_oto"
    )
    oto_phai_tra_t10 = sum(
        (it["thang_10_2026"] or 0.0) for it in items if it["loai"] == "tmhc_phai_thu_oto"
    )
    return {
        "available": True,
        "source_sheet": "TỒN KHO -CN (file KQKD THÁNG 10.2026 điều chỉnh ok 1.xlsx)",
        "months": months,
        "oto_phai_thu_tu_tmhc_t10": oto_phai_thu_t10,
        "oto_phai_tra_cho_tmhc_t10": oto_phai_tra_t10,
        "oto_rong_phai_thu_t10": oto_phai_thu_t10 - oto_phai_tra_t10,
        "items": items,
    }


def write_markdown_report(master: dict[str, Any]) -> None:
    bcqt = master["bcqt_2026"]
    s9 = bcqt["summary_9m"]
    lines = [
        "# BÁO CÁO TỔNG HỢP DỮ LIỆU THỰC TẾ — CÔNG TY TNHH Ô TÔ XE MÁY HOÀNG CẦU",
        "",
        f"- **Địa chỉ:** {master['metadata']['address']}",
        f"- **Tệp nguồn chính:** `{master['metadata']['source_files'][0]}`",
        f"- **Tệp đối chiếu nội bộ:** `{master['metadata']['source_files'][1]}`" if len(master["metadata"]["source_files"]) > 1 else "",
        f"- **Thời điểm trích xuất:** `{master['metadata']['extracted_at']}`",
        "- **Nguyên tắc:** Zero-Assumption (100% số liệu trích xuất trực tiếp từ workbook gốc; Tháng 10–12/2026 chưa có số liệu trong file QT được ghi nhận là `Chưa có số liệu`).",
        "",
        "## 1. Tổng hợp KQKD Quản trị 9 Tháng đầu năm 2026 (T01 – T09/2026)",
        "",
        "| Chỉ tiêu | Lũy kế 9 Tháng (T01–T09/2026) |",
        "| :--- | ---: |",
        f"| Tổng số lượng xe bán (chiếc) | {fmt_int(s9['sl_xe_ban'])} |",
        f"| — Bán lẻ Yamaha, Xe điện (HC4) | {fmt_int(s9['sl_ban_le_yamaha_yadea'])} |",
        f"| — Bán lẻ hãng khác & xe NK | {fmt_int((s9['sl_ban_le_hang_khac'] or 0) + (s9['sl_ban_le_nhap_khau'] or 0))} |",
        f"| — Bán sỉ (Hoàng Cầu & DN khác) | {fmt_int((s9['sl_ban_si_hoang_cau'] or 0) + (s9['sl_ban_si_dn_khac'] or 0))} |",
        f"| Tổng Doanh thu | {fmt_vnd(s9['tong_doanh_thu'])} |",
        f"| Tổng Giá vốn | {fmt_vnd(s9['tong_gia_von'])} |",
        f"| Tổng Lợi nhuận gộp | {fmt_vnd(s9['tong_loi_nhuan_gop'])} |",
        f"| Chi phí tài chính (Lãi vay) | {fmt_vnd(s9['lai_vay'])} |",
        f"| Tổng Chi phí hoạt động | {fmt_vnd(s9['tong_chi_phi'])} |",
        f"| Tổng Thu nhập khác | {fmt_vnd(s9['tong_thu_nhap_khac'])} |",
        f"| Lợi nhuận trước thuế | {fmt_vnd(s9['loi_nhuan_truoc_thue'])} |",
        f"| Lợi nhuận sau thuế | {fmt_vnd(s9['loi_nhuan_sau_thue'])} |",
        "",
        "### Kết quả 9 Tháng theo Chi nhánh",
        "",
        "| Chi nhánh | SL Xe bán | Tổng Doanh thu | Tổng Chi phí | Lãi vay | Thu nhập khác | LN Sau thuế |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for b, info in bcqt["branch_9m_summary"].items():
        if info["sl_xe_ban"] == 0 and info["tong_doanh_thu"] == 0 and info["loi_nhuan_sau_thue"] == 0:
            continue
        lines.append(
            f"| **{b}** | {fmt_int(info['sl_xe_ban'])} | {fmt_vnd(info['tong_doanh_thu'])} | "
            f"{fmt_vnd(info['tong_chi_phi'])} | {fmt_vnd(info['lai_vay'])} | "
            f"{fmt_vnd(info['tong_thu_nhap_khac'])} | {fmt_vnd(info['loi_nhuan_sau_thue'])} |"
        )

    lines += [
        "",
        "### Diễn biến theo từng Tháng (T01 – T09/2026)",
        "",
        "| Tháng | SL Xe bán | Tổng Doanh thu | Lợi nhuận gộp | Tổng Chi phí | Thu nhập khác | LN Sau thuế |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for m in bcqt["active_months"]:
        ms = bcqt["monthly_summary"][m]
        lines.append(
            f"| **Tháng {m}** | {fmt_int(ms['sl_xe_ban'])} | {fmt_vnd(ms['tong_doanh_thu'])} | "
            f"{fmt_vnd(ms['tong_loi_nhuan_gop'])} | {fmt_vnd(ms['tong_chi_phi'])} | "
            f"{fmt_vnd(ms['tong_thu_nhap_khac'])} | {fmt_vnd(ms['loi_nhuan_sau_thue'])} |"
        )

    ic = master["cong_no_noi_bo_tmhc"]
    if ic.get("available"):
        lines += [
            "",
            "## 2. Đối chiếu Công nợ Nội bộ với TM DV Hoàng Cầu (Tháng 10/2026)",
            f"- **Ô Tô phải thu từ TMHC (tổng các khoản TMHC ghi nhận phải trả Ô Tô):** {fmt_vnd(ic['oto_phai_thu_tu_tmhc_t10'])}",
            f"- **Ô Tô phải trả cho TMHC (tổng các khoản TMHC ghi nhận phải thu Ô Tô):** {fmt_vnd(ic['oto_phai_tra_cho_tmhc_t10'])}",
            f"- **Chênh lệch ròng Ô Tô còn phải thu TMHC (T10/2026):** {fmt_vnd(ic['oto_rong_phai_thu_t10'])}",
        ]

    OUT_MD.write_text("\n".join([l for l in lines if l is not None]), encoding="utf-8")


def main() -> None:
    qt_file, tmdv_file = find_excel_files()
    wb = openpyxl.load_workbook(qt_file, data_only=True)
    bcqt = extract_bcqt_2026(wb)
    pb_lai_vay = extract_pb_lai_vay(wb)
    lease_tax = extract_lease_tax(wb)
    ctkm_ban_linh = extract_ctkm_ban_linh(wb)
    wb.close()

    intercompany = extract_intercompany_tmhc(tmdv_file)

    source_files = [f"DATA/{qt_file.name}"]
    if tmdv_file is not None:
        source_files.append(f"DATA/{tmdv_file.name}")

    master = {
        "metadata": {
            "company": bcqt["company"] or "CÔNG TY TNHH Ô TÔ XE MÁY HOÀNG CẦU",
            "address": bcqt["address"].replace("Đ/C:", "").strip() or "196 Nguyễn Trãi - P. Dĩ An - Tp. HCM",
            "branches": ["HC8", "HC9", "HC11", "HC4", "HC10 (T09)"],
            "source_files": source_files,
            "extracted_at": datetime.now(timezone.utc).isoformat(),
            "zero_assumption_rule": (
                "TUYỆT ĐỐI KHÔNG SUY DIỄN SỐ LIỆU: 100% số liệu trích xuất từ workbook gốc. "
                "Tháng 10–12/2026 trong file QT chưa có số liệu thực tế; cột Cộng công ty có #REF! được tính lại từ tổng các chi nhánh hợp lệ."
            ),
        },
        "bcqt_2026": bcqt,
        "phan_bo_lai_vay_2026": pb_lai_vay,
        "thue_mat_bang": lease_tax,
        "ctkm_ban_linh_exciter": ctkm_ban_linh,
        "cong_no_noi_bo_tmhc": intercompany,
    }

    OUT_JSON.write_text(json.dumps(master, ensure_ascii=False, indent=2), encoding="utf-8")
    write_markdown_report(master)
    print(f"Extracted -> {OUT_JSON} ({OUT_JSON.stat().st_size / 1024:.1f} KB)")
    print(f"Report    -> {OUT_MD} ({OUT_MD.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
