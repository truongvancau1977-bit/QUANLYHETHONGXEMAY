#!/usr/bin/env python3
"""
Trích xuất và chuẩn hóa dữ liệu thực tế từ thư mục QUẢN LÝ CTY VINATRADE/
(gồm DATA/IMG_3479.JPG và 5 tệp Excel BCTC 2025 + Theo dõi Cont 2025 & 2026).

Nguyên tắc Zero-Assumption: Chỉ ghi nhận 100% thông tin có thật từ chứng từ
và tệp Excel; tuyệt đối không suy diễn số liệu chưa có.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
import openpyxl

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "DATA"
MASTER_JSON_PATH = DATA_DIR / "vinatrade_master_data.json"
REPORT_MD_PATH = DATA_DIR / "BAO_CAO_DU_LIEU_VINATRADE.md"

GENERATED_FILES = {
    "vinatrade_master_data.json",
    "BAO_CAO_DU_LIEU_VINATRADE.md",
    ".DS_Store",
}


def num(val, default=0.0) -> float:
    if val is None or isinstance(val, bool):
        return default
    if isinstance(val, (int, float)):
        return float(val)
    try:
        return float(str(val).replace(",", "").strip())
    except ValueError:
        return default


def scan_source_files() -> list[dict]:
    """Quét toàn bộ tệp nguồn trong DATA/ và các tệp Excel tại thư mục gốc Vinatrade."""
    files = []
    for base in (DATA_DIR, ROOT_DIR):
        if not base.exists():
            continue
        iterator = base.rglob("*") if base == DATA_DIR else base.glob("*.xlsx")
        for p in sorted(iterator):
            if not p.is_file() or p.name in GENERATED_FILES or p.name.startswith("~$"):
                continue
            stat = p.stat()
            files.append(
                {
                    "relative_path": str(p.relative_to(ROOT_DIR)),
                    "file_name": p.name,
                    "extension": p.suffix.lower(),
                    "size_bytes": stat.st_size,
                    "modified_at": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
                }
            )
    return files


def parse_bctc_2025(xlsx_path: Path) -> dict:
    """Đọc 3 sheet Bảng CĐKT, Báo cáo KQHDKD, Báo cáo LCTT của một sổ BCTC 2025."""
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)

    def read_sheet_by_code(sheet_name: str) -> dict:
        ws = wb[sheet_name]
        by_code = {}
        rows = []
        for r in range(1, ws.max_row + 1):
            label = ws.cell(r, 1).value
            code = ws.cell(r, 2).value
            val_curr = ws.cell(r, 4).value
            val_prev = ws.cell(r, 5).value
            if label is None and code is None:
                continue
            if str(label).strip() == "Chỉ tiêu":
                continue
            if code is not None and str(code).strip() != "":
                c_str = str(code).strip()
                item = {
                    "chi_tieu": str(label).strip() if label else "",
                    "ma_so": c_str,
                    "nam_nay": num(val_curr) if isinstance(val_curr, (int, float)) else 0.0,
                    "nam_truoc": num(val_prev) if isinstance(val_prev, (int, float)) else 0.0,
                }
                by_code[c_str] = item
                rows.append(item)
        return {"by_code": by_code, "rows": rows}

    cdkt = read_sheet_by_code("Bảng CĐKT")
    kqhdkd = read_sheet_by_code("Báo cáo KQHDKD")
    lctt = read_sheet_by_code("Báo cáo LCTT")

    c = cdkt["by_code"]
    k = kqhdkd["by_code"]
    l = lctt["by_code"]

    return {
        "source_file": xlsx_path.name,
        "summary": {
            "doanh_thu_thuan": k.get("10", {}).get("nam_nay", 0.0),
            "dt_ban_xe": k.get("01.1", {}).get("nam_nay", 0.0),
            "dt_ban_phu_tung": k.get("01.2", {}).get("nam_nay", 0.0),
            "gia_von": k.get("11", {}).get("nam_nay", 0.0),
            "loi_nhuan_gop": k.get("20", {}).get("nam_nay", 0.0),
            "doanh_thu_tai_chinh": k.get("21", {}).get("nam_nay", 0.0),
            "chi_phi_tai_chinh": k.get("22", {}).get("nam_nay", 0.0),
            "chi_phi_ban_hang": k.get("25", {}).get("nam_nay", 0.0),
            "chi_phi_qldn": k.get("26", {}).get("nam_nay", 0.0),
            "ln_thuan_hdkd": k.get("30", {}).get("nam_nay", 0.0),
            "thu_nhap_khac": k.get("31", {}).get("nam_nay", 0.0),
            "loi_nhuan_truoc_thue": k.get("50", {}).get("nam_nay", 0.0),
            "thue_tndn": k.get("51", {}).get("nam_nay", 0.0),
            "loi_nhuan_sau_thue": k.get("60", {}).get("nam_nay", 0.0),
            "tong_tai_san": c.get("270", {}).get("nam_nay", 0.0),
            "tien_cuoi_ky": c.get("110", {}).get("nam_nay", 0.0),
            "phai_thu_ngan_han": c.get("130", {}).get("nam_nay", 0.0),
            "hang_ton_kho": c.get("140", {}).get("nam_nay", 0.0),
            "thue_gtgt_duoc_khau_tru": c.get("152", {}).get("nam_nay", 0.0),
            "tai_san_dai_han": c.get("200", {}).get("nam_nay", 0.0),
            "no_phai_tra": c.get("300", {}).get("nam_nay", 0.0),
            "nguoi_mua_tra_tien_truoc": c.get("312", {}).get("nam_nay", 0.0),
            "phai_tra_nguoi_ban": c.get("311", {}).get("nam_nay", 0.0),
            "von_chu_so_huu": c.get("400", {}).get("nam_nay", 0.0),
            "von_gop": c.get("411", {}).get("nam_nay", 0.0),
            "lnst_chua_phan_phoi": c.get("421", {}).get("nam_nay", 0.0),
            "lctt_hdkd": l.get("20", {}).get("nam_nay", 0.0),
            "lctt_hdtc": l.get("40", {}).get("nam_nay", 0.0),
            "lctt_cuoi_ky": l.get("70", {}).get("nam_nay", 0.0),
        },
        "cdkt_rows": cdkt["rows"],
        "kqhdkd_rows": kqhdkd["rows"],
        "lctt_rows": lctt["rows"],
    }


def parse_cont_sheet(xlsx_path: Path, is_2026: bool) -> dict:
    """Đọc sheet Báo cáo KQHDKD theo từng Cont (2025: Cont 1–17; 2026: Cont 18–34)."""
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws = wb["Báo cáo KQHDKD"]

    label_col = 3 if is_2026 else 1
    total_col = 4 if is_2026 else 2
    common_col = 5 if is_2026 else None
    start_cont_col = 6 if is_2026 else 3

    cont_headers = []
    for c in range(start_cont_col, ws.max_column + 1):
        h = ws.cell(4, c).value
        if h is None:
            continue
        h_str = " ".join(str(h).split())
        if "Thuyết Minh" in h_str:
            break
        cont_headers.append((c, h_str.replace("Số Liệu ", "")))

    row_map = {}
    for r in range(5, ws.max_row + 1):
        lbl = ws.cell(r, label_col).value
        if lbl is None:
            continue
        lbl_clean = " ".join(str(lbl).split())
        row_map[lbl_clean] = r

    def get_row_total(prefix: str) -> float:
        for lbl, r in row_map.items():
            if lbl.startswith(prefix):
                return num(ws.cell(r, total_col).value)
        return 0.0

    def get_row_by_cont(prefix: str, col_idx: int) -> float:
        for lbl, r in row_map.items():
            if lbl.startswith(prefix):
                return num(ws.cell(r, col_idx).value)
        return 0.0

    conts = []
    for col_idx, cont_name in cont_headers:
        dt = get_row_by_cont("I. DOANH THU", col_idx)
        gv = get_row_by_cont("II. GIÁ VỐN", col_idx)
        lng = get_row_by_cont("III. LỢI NHU", col_idx)
        cp = get_row_by_cont("VII. TỔNG CHI PHÍ", col_idx)
        ln_tt = get_row_by_cont("VIII. LỢI NHUẬN TẠM TÍNH", col_idx)
        conts.append(
            {
                "cont": cont_name,
                "doanh_thu": dt,
                "dt_xe_may": get_row_by_cont("1. Doanh thu xuất xe máy", col_idx),
                "dt_phu_tung": get_row_by_cont("3. Doanh thu xuất phụ tùng", col_idx),
                "dt_trong_nuoc": get_row_by_cont("4. Doanh thu bán trong nước", col_idx),
                "gia_von": gv,
                "loi_nhuan_gop": lng,
                "chi_phi_cont": cp,
                "loi_nhuan_tam_tinh": ln_tt,
                "da_phat_sinh": dt > 0 or gv > 0 or ln_tt != 0,
            }
        )

    expense_items = []
    start_exp = row_map.get("VII. TỔNG CHI PHÍ" + (" TỪNG CONT" if is_2026 else "(Chưa bao gồm chi phí Quản lý chung)"), 29)
    end_exp = row_map.get("VIII. TỔNG CHI PHÍ CHUNG" if is_2026 else "VIII. LỢI NHUẬN TẠM TÍNH", 54)
    for r in range(start_exp + 1, end_exp):
        lbl = ws.cell(r, label_col).value
        if lbl is None:
            continue
        val = num(ws.cell(r, total_col).value)
        if val != 0:
            expense_items.append({"khoan_muc": " ".join(str(lbl).split()), "so_tien": val})

    common_expenses = []
    if is_2026 and "VIII. TỔNG CHI PHÍ CHUNG" in row_map and "VIII. LỢI NHUẬN TẠM TÍNH" in row_map:
        for r in range(row_map["VIII. TỔNG CHI PHÍ CHUNG"] + 1, row_map["VIII. LỢI NHUẬN TẠM TÍNH"]):
            lbl = ws.cell(r, label_col).value
            if lbl is None:
                continue
            val = num(ws.cell(r, total_col).value)
            if val != 0:
                common_expenses.append({"khoan_muc": " ".join(str(lbl).split()), "so_tien": val})

    sua_kho = None
    if is_2026 and "Tông hợp chi phí sửa kho" in wb.sheetnames:
        ws_sk = wb["Tông hợp chi phí sửa kho"]
        sk_items = []
        for r in range(4, 7):
            sk_items.append(
                {
                    "hang_muc": str(ws_sk.cell(r, 2).value or "").strip(),
                    "co_hoa_don": num(ws_sk.cell(r, 3).value),
                    "khong_hoa_don": num(ws_sk.cell(r, 4).value),
                }
            )
        sua_kho = {
            "tong_co_hoa_don": num(ws_sk.cell(7, 3).value),
            "tong_khong_hoa_don": num(ws_sk.cell(7, 4).value),
            "tong_cong": num(ws_sk.cell(8, 3).value),
            "chi_tiet": sk_items,
        }

    active_conts = [c for c in conts if c["da_phat_sinh"]]
    return {
        "source_file": xlsx_path.name,
        "summary": {
            "so_cont_phat_sinh": len(active_conts),
            "tong_doanh_thu": get_row_total("I. DOANH THU"),
            "dt_xuat_xe_may": get_row_total("1. Doanh thu xuất xe máy"),
            "dt_xuat_phu_tung": get_row_total("3. Doanh thu xuất phụ tùng"),
            "dt_ban_trong_nuoc": get_row_total("4. Doanh thu bán trong nước"),
            "tong_gia_von": get_row_total("II. GIÁ VỐN"),
            "loi_nhuan_gop": get_row_total("III. LỢI NHU"),
            "doanh_thu_tai_chinh": get_row_total("IV. DOANH THU HOẠT ĐỘNG TÀI CHÍNH"),
            "chi_phi_tai_chinh": num(ws.cell(row_map.get("V. CHI PHÍ HOẠT ĐỘNG TÀI CHÍNH", 23), common_col or total_col).value),
            "loi_nhuan_tai_chinh": get_row_total("VI. LỢI NHUẬN HOẠT ĐỘNG TÀI CHÍNH"),
            "tong_chi_phi_cont": get_row_total("VII. TỔNG CHI PHÍ"),
            "tong_chi_phi_chung": get_row_total("VIII. TỔNG CHI PHÍ CHUNG") if is_2026 else 0.0,
            "loi_nhuan_tam_tinh": get_row_total("VIII. LỢI NHUẬN TẠM TÍNH"),
        },
        "chi_phi_cont_items": expense_items,
        "chi_phi_chung_items": common_expenses,
        "chi_phi_sua_kho": sua_kho,
        "conts": conts,
    }


def build_master_data(scanned_files: list[dict]) -> dict:
    now_iso = datetime.now(timezone.utc).isoformat()

    hoan_thue_gtgt = []
    if (DATA_DIR / "IMG_3479.JPG").exists():
        hoan_thue_gtgt.append(
            {
                "source_file": "DATA/IMG_3479.JPG",
                "loai_van_ban": "Quyết định về việc hoàn thuế",
                "so_quyet_dinh": "10827/QĐ-TCS26-KDT",
                "ngay_ban_hanh": "2026-12-11",
                "ngay_ban_hanh_text": "Dĩ An, ngày 11 tháng 12 năm 2026",
                "co_quan_ban_hanh": "Thuế cơ sở 26 Thành phố Hồ Chí Minh (Thuế Thành phố Hồ Chí Minh)",
                "nguoi_ky": "Trần Văn Quí — KT. Trưởng Thuế cơ sở, Phó Trưởng Thuế cơ sở",
                "don_vi_de_nghi": "Tổ trưởng Tổ kiểm tra 1",
                "ho_so_hoan_thue": {
                    "ma_ho_so": "10820260041636823",
                    "so_giay_de_nghi": "012026/GĐN-VNATRADE",
                    "ngay_giay_de_nghi": "2026-10-30",
                    "ngay_giay_de_nghi_text": "ngày 30 tháng 10 năm 2026",
                },
                "can_cu_phap_ly": [
                    "Luật Quản lý thuế và các văn bản hướng dẫn thi hành",
                    "Luật Thuế Giá trị gia tăng và các văn bản hướng dẫn thi hành",
                    "Các Luật thuế, Luật phí và lệ phí và các văn bản hướng dẫn thi hành",
                    "Quyết định số 1377/QĐ-CT ngày 30/06/2025 của Cục trưởng Cục Thuế",
                    "Quyết định số 978/QĐ-TCS26 ngày 18/08/2026 của Thuế cơ sở 26 Thành phố Hồ Chí Minh",
                    "Nghị định 181/NĐ-CP ngày 01/07/2025 (Điều 29 — Hoàn thuế GTGT đối với trường hợp xuất khẩu)",
                ],
                "dieu_1_chi_tiet": {
                    "nguoi_nop_thue": "CÔNG TY TNHH XUẤT NHẬP KHẨU VINATRADE",
                    "ma_so_thue": "3703318842",
                    "dia_chi": "192 Nguyễn Trãi, Phường Dĩ An, TP Hồ Chí Minh",
                    "tong_tien_hoan_vnd": 15485492909,
                    "tong_tien_hoan_bang_chu": "Mười lăm tỷ bốn trăm tám mươi lăm triệu bốn trăm chín mươi hai nghìn chín trăm linh chín đồng",
                    "chi_tiet_bang": [
                        {
                            "stt": 1,
                            "tieu_muc": "7551",
                            "ky_hoan": "Q2/2025-Q3/2026",
                            "so_tien_hoan_vnd": 15485492909,
                            "truong_hop_hoan_thue": "Hoàn thuế GTGT đối với trường hợp XK theo Điều 29 Nghị định 181/NĐ-CP ngày 01/07/2025",
                            "ghi_chu": "",
                        }
                    ],
                },
                "hinh_thuc_hoan_tra": {
                    "phuong_thuc": "Chuyển khoản",
                    "ten_chu_tai_khoan": "CÔNG TY TNHH XUẤT NHẬP KHẨU VINATRADE",
                    "so_tai_khoan": "37386666",
                    "ngan_hang": "Ngân hàng Thương mại Cổ phần Kỹ thương Việt Nam - Chi nhánh Chợ Lớn",
                },
                "hieu_luc_va_thi_hanh": {
                    "hieu_luc": "Có hiệu lực kể từ ngày ký (11/12/2026)",
                    "don_vi_thi_hanh": [
                        "CÔNG TY TNHH XUẤT NHẬP KHẨU VINATRADE",
                        "Tổ Trưởng Tổ Nghiệp Vụ, Dự Toán, Pháp Chế",
                        "Tổ Trưởng Tổ Quản Lý, Hỗ Trợ Doanh Nghiệp",
                    ],
                    "noi_nhan": ["Như điều 3", "Lưu: Tổ Kiểm tra 1"],
                },
            }
        )

    bctc_2025 = {}
    for key, fname in [
        ("QT", "Bao_cao_tai_chinh 2025-QT.xlsx"),
        ("TC", "Bao_cao_tai_chinh 2025-TC.xlsx"),
        ("NB", "Bao_cao_tai_chinh 2025-NB.xlsx"),
    ]:
        p = ROOT_DIR / fname
        if p.exists():
            bctc_2025[key] = parse_bctc_2025(p)

    cont_2025 = None
    if (ROOT_DIR / "TheoDoiCont Hang moi.xlsx").exists():
        cont_2025 = parse_cont_sheet(ROOT_DIR / "TheoDoiCont Hang moi.xlsx", is_2026=False)

    cont_2026 = None
    if (ROOT_DIR / "TheoDoiCont Hang 2026 (updated to Cont 30).xlsx").exists():
        cont_2026 = parse_cont_sheet(ROOT_DIR / "TheoDoiCont Hang 2026 (updated to Cont 30).xlsx", is_2026=True)

    # Tổng hợp lũy kế 2025 + 2026 (theo số liệu quản trị QT & TheoDoiCont)
    dt_2025 = bctc_2025.get("QT", {}).get("summary", {}).get("doanh_thu_thuan", 0.0)
    ln_2025 = bctc_2025.get("QT", {}).get("summary", {}).get("loi_nhuan_sau_thue", 0.0)
    dt_2026 = cont_2026["summary"]["tong_doanh_thu"] if cont_2026 else 0.0
    ln_2026 = cont_2026["summary"]["loi_nhuan_tam_tinh"] if cont_2026 else 0.0
    cont_2025_cnt = cont_2025["summary"]["so_cont_phat_sinh"] if cont_2025 else 0
    cont_2026_cnt = cont_2026["summary"]["so_cont_phat_sinh"] if cont_2026 else 0

    return {
        "metadata": {
            "company": "CÔNG TY TNHH XUẤT NHẬP KHẨU VINATRADE",
            "short_name": "Vinatrade",
            "tax_id": "3703318842",
            "address": "192 Nguyễn Trãi, Phường Dĩ An, TP Hồ Chí Minh",
            "bank_account": {
                "account_holder": "CÔNG TY TNHH XUẤT NHẬP KHẨU VINATRADE",
                "account_number": "37386666",
                "bank_name": "Ngân hàng Thương mại Cổ phần Kỹ thương Việt Nam - Chi nhánh Chợ Lớn",
            },
            "extracted_at": now_iso,
            "source_files": [f["relative_path"] for f in scanned_files],
            "zero_assumption_rule": (
                "Tuyệt đối không suy diễn số liệu. Chỉ sử dụng dữ liệu đã được xác thực "
                "từ các tệp trong QUẢN LÝ CTY VINATRADE/. Các hạng mục chưa có chứng từ "
                "được ghi nhận rõ là 'Chưa có số liệu thực tế'."
            ),
        },
        "data_inventory": {
            "total_source_files": len(scanned_files),
            "files": scanned_files,
        },
        "tong_hop_kqkd": {
            "doanh_thu_2025_qt": dt_2025,
            "loi_nhuan_2025_qt": ln_2025,
            "so_cont_2025": cont_2025_cnt,
            "doanh_thu_2026_den_cont_30": dt_2026,
            "loi_nhuan_tam_tinh_2026": ln_2026,
            "so_cont_2026": cont_2026_cnt,
            "tong_doanh_thu_luy_ke": dt_2025 + dt_2026,
            "tong_loi_nhuan_luy_ke": ln_2025 + ln_2026,
            "tong_so_cont": cont_2025_cnt + cont_2026_cnt,
        },
        "bctc_2025": bctc_2025,
        "theo_doi_cont_2025": cont_2025,
        "theo_doi_cont_2026": cont_2026,
        "hoan_thue_gtgt": hoan_thue_gtgt,
        "tong_hop_hoan_thue": {
            "so_quyet_dinh": len(hoan_thue_gtgt),
            "tong_tien_duoc_hoan_vnd": sum(x["dieu_1_chi_tiet"]["tong_tien_hoan_vnd"] for x in hoan_thue_gtgt),
            "cac_ky_hoan": [
                row["ky_hoan"]
                for x in hoan_thue_gtgt
                for row in x["dieu_1_chi_tiet"]["chi_tiet_bang"]
            ],
        },
        "data_gaps": [
            {
                "hang_muc": "Bảng Cân đối kế toán & Lưu chuyển tiền tệ năm 2026",
                "trang_thai": "Chưa có số liệu thực tế",
                "ghi_chu": "Năm 2026 hiện có Báo cáo KQKD theo từng Cont đến Cont 30 (chưa có Bảng CĐKT 2026)",
            },
            {
                "hang_muc": "Cont 31–34 năm 2026",
                "trang_thai": "Chưa phát sinh / Đang để 0",
                "ghi_chu": "Trong TheoDoiCont Hang 2026 (updated to Cont 30).xlsx, các cột Cont 31–34 đang bằng 0",
            },
        ],
    }


def write_markdown_report(master: dict) -> str:
    meta = master["metadata"]
    inv = master["data_inventory"]
    tk = master["tong_hop_kqkd"]
    qt = master["bctc_2025"].get("QT", {}).get("summary", {})
    tc = master["bctc_2025"].get("TC", {}).get("summary", {})
    nb = master["bctc_2025"].get("NB", {}).get("summary", {})
    c26 = master["theo_doi_cont_2026"]["summary"] if master["theo_doi_cont_2026"] else {}
    tong_ht = master["tong_hop_hoan_thue"]

    lines = [
        f"# BÁO CÁO TỔNG HỢP DỮ LIỆU THỰC TẾ — {meta['company']}",
        "",
        f"- **Mã số thuế:** `{meta['tax_id']}`",
        f"- **Địa chỉ:** {meta['address']}",
        f"- **Tài khoản ngân hàng nhận hoàn thuế:** `{meta['bank_account']['account_number']}` — {meta['bank_account']['bank_name']}",
        f"- **Thời điểm quét & trích xuất:** `{meta['extracted_at']}`",
        f"- **Số tệp nguồn:** `{inv['total_source_files']}` tệp",
        "",
        "## 1. Tổng hợp KQKD Lũy kế 2025 – 2026 (đến Cont 30)",
        "",
        "| Kỳ báo cáo | Số Cont | Doanh thu thuần | Lợi nhuận (QT / Tạm tính) |",
        "| :--- | :---: | ---: | ---: |",
        f"| **Năm 2025 (BCTC QT & Cont 1–17)** | {tk['so_cont_2025']} | {tk['doanh_thu_2025_qt']:,.0f} đ | **{tk['loi_nhuan_2025_qt']:,.0f} đ** |",
        f"| **Năm 2026 (Cont 18–30)** | {tk['so_cont_2026']} | {tk['doanh_thu_2026_den_cont_30']:,.0f} đ | **{tk['loi_nhuan_tam_tinh_2026']:,.0f} đ** |",
        f"| **Tổng lũy kế (2025 + 2026)** | **{tk['tong_so_cont']}** | **{tk['tong_doanh_thu_luy_ke']:,.0f} đ** | **{tk['tong_loi_nhuan_luy_ke']:,.0f} đ** |",
        "",
        "## 2. Đối chiếu 3 Sổ BCTC Năm 2025 (`QT` = `TC` + `NB`)",
        "",
        "| Chỉ tiêu | Sổ Quản trị (`QT`) | Sổ Tài chính (`TC`) | Sổ Nội bộ (`NB`) |",
        "| :--- | ---: | ---: | ---: |",
        f"| Doanh thu thuần | {qt.get('doanh_thu_thuan', 0):,.0f} đ | {tc.get('doanh_thu_thuan', 0):,.0f} đ | {nb.get('doanh_thu_thuan', 0):,.0f} đ |",
        f"| Giá vốn hàng bán | {qt.get('gia_von', 0):,.0f} đ | {tc.get('gia_von', 0):,.0f} đ | {nb.get('gia_von', 0):,.0f} đ |",
        f"| Lợi nhuận gộp | {qt.get('loi_nhuan_gop', 0):,.0f} đ | {tc.get('loi_nhuan_gop', 0):,.0f} đ | {nb.get('loi_nhuan_gop', 0):,.0f} đ |",
        f"| Chi phí bán hàng | {qt.get('chi_phi_ban_hang', 0):,.0f} đ | {tc.get('chi_phi_ban_hang', 0):,.0f} đ | {nb.get('chi_phi_ban_hang', 0):,.0f} đ |",
        f"| Chi phí QLDN | {qt.get('chi_phi_qldn', 0):,.0f} đ | {tc.get('chi_phi_qldn', 0):,.0f} đ | {nb.get('chi_phi_qldn', 0):,.0f} đ |",
        f"| **Lợi nhuận sau thuế** | **{qt.get('loi_nhuan_sau_thue', 0):,.0f} đ** | **{tc.get('loi_nhuan_sau_thue', 0):,.0f} đ** | **{nb.get('loi_nhuan_sau_thue', 0):,.0f} đ** |",
        f"| Tổng Tài sản (31/12/2025) | {qt.get('tong_tai_san', 0):,.0f} đ | {tc.get('tong_tai_san', 0):,.0f} đ | {nb.get('tong_tai_san', 0):,.0f} đ |",
        f"| Vốn chủ sở hữu (31/12/2025) | {qt.get('von_chu_so_huu', 0):,.0f} đ | {tc.get('von_chu_so_huu', 0):,.0f} đ | {nb.get('von_chu_so_huu', 0):,.0f} đ |",
        "",
        "## 3. Kết quả Kinh doanh Năm 2026 (Cont 18 – Cont 30)",
        "",
        f"- **Doanh thu:** {c26.get('tong_doanh_thu', 0):,.0f} đ (Xe máy: {c26.get('dt_xuat_xe_may', 0):,.0f} đ • Phụ tùng: {c26.get('dt_xuat_phu_tung', 0):,.0f} đ • Trong nước: {c26.get('dt_ban_trong_nuoc', 0):,.0f} đ)",
        f"- **Giá vốn:** {c26.get('tong_gia_von', 0):,.0f} đ • **Lợi nhuận gộp:** {c26.get('loi_nhuan_gop', 0):,.0f} đ",
        f"- **Lợi nhuận tài chính:** {c26.get('loi_nhuan_tai_chinh', 0):,.0f} đ",
        f"- **Chi phí trực tiếp Cont:** {c26.get('tong_chi_phi_cont', 0):,.0f} đ • **Chi phí chung:** {c26.get('tong_chi_phi_chung', 0):,.0f} đ",
        f"- **Lợi nhuận tạm tính 2026:** **{c26.get('loi_nhuan_tam_tinh', 0):,.0f} đ**",
        "",
        "## 4. Hồ sơ Hoàn thuế GTGT (`QĐ 10827/QĐ-TCS26-KDT`)",
        "",
        f"- **Tổng số tiền được hoàn:** **{tong_ht['tong_tien_duoc_hoan_vnd']:,} đ** (Kỳ hoàn: `Q2/2025-Q3/2026`, Tiểu mục `7551`).",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    scanned = scan_source_files()
    master = build_master_data(scanned)
    MASTER_JSON_PATH.write_text(json.dumps(master, ensure_ascii=False, indent=2), encoding="utf-8")
    REPORT_MD_PATH.write_text(write_markdown_report(master), encoding="utf-8")
    print(f"Scanned {len(scanned)} source file(s).")
    print(f"2025 QT: DT={master['tong_hop_kqkd']['doanh_thu_2025_qt']:,.0f}, LNST={master['tong_hop_kqkd']['loi_nhuan_2025_qt']:,.0f}")
    print(f"2026 (Cont 18-30): DT={master['tong_hop_kqkd']['doanh_thu_2026_den_cont_30']:,.0f}, LN={master['tong_hop_kqkd']['loi_nhuan_tam_tinh_2026']:,.0f}")


if __name__ == "__main__":
    main()
