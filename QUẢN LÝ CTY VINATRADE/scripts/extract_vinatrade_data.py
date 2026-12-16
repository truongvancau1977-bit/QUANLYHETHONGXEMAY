#!/usr/bin/env python3
"""
Trích xuất và chuẩn hóa dữ liệu thực tế từ thư mục DATA/
của Công ty TNHH Xuất Nhập Khẩu Vinatrade.

Nguyên tắc Zero-Assumption: Chỉ ghi nhận 100% thông tin có thật từ chứng từ
và tệp tin trong DATA/; tuyệt đối không suy diễn số liệu chưa có.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "DATA"
MASTER_JSON_PATH = DATA_DIR / "vinatrade_master_data.json"
REPORT_MD_PATH = DATA_DIR / "BAO_CAO_DU_LIEU_VINATRADE.md"

GENERATED_FILES = {
    "vinatrade_master_data.json",
    "BAO_CAO_DU_LIEU_VINATRADE.md",
    ".DS_Store",
}


def scan_data_directory() -> list[dict]:
    """Quét toàn bộ tệp nguồn hiện có trong thư mục DATA/."""
    files = []
    if not DATA_DIR.exists():
        return files
    for p in sorted(DATA_DIR.rglob("*")):
        if not p.is_file() or p.name in GENERATED_FILES:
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


def build_master_data(scanned_files: list[dict]) -> dict:
    """Tổng hợp dữ liệu đã kiểm chứng từ chứng từ trong DATA/."""
    now_iso = datetime.now(timezone.utc).isoformat()
    has_img_3479 = any(f["file_name"] == "IMG_3479.JPG" for f in scanned_files)

    hoan_thue_gtgt = []
    if has_img_3479:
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
                "từ các tệp trong QUẢN LÝ CTY VINATRADE/DATA/. Các hạng mục chưa có chứng từ "
                "được ghi nhận rõ là 'Chưa có số liệu thực tế'."
            ),
        },
        "data_inventory": {
            "total_source_files": len(scanned_files),
            "files": scanned_files,
        },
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
                "hang_muc": "Báo cáo KQKD / Doanh thu / Chi phí / Lợi nhuận",
                "trang_thai": "Chưa có số liệu thực tế",
                "ghi_chu": "Chưa có file Excel/BCQT trong DATA/",
            },
            {
                "hang_muc": "Tờ khai xuất khẩu / Hóa đơn / Bảng kê chi tiết hoàn thuế Q2/2025–Q3/2026",
                "trang_thai": "Chưa có số liệu thực tế",
                "ghi_chu": "Hiện chỉ có Quyết định hoàn thuế số 10827/QĐ-TCS26-KDT (IMG_3479.JPG)",
            },
            {
                "hang_muc": "Công nợ nội bộ & Công nợ khách hàng / Nhà cung cấp",
                "trang_thai": "Chưa có số liệu thực tế",
                "ghi_chu": "Chưa có file đối chiếu công nợ trong DATA/",
            },
            {
                "hang_muc": "Tồn kho, Nhập xuất khẩu & Nhân sự / Tiền lương",
                "trang_thai": "Chưa có số liệu thực tế",
                "ghi_chu": "Chưa có dữ liệu kho vận và bảng lương trong DATA/",
            },
        ],
    }


def write_markdown_report(master: dict) -> str:
    meta = master["metadata"]
    inv = master["data_inventory"]
    tong = master["tong_hop_hoan_thue"]

    lines = [
        f"# BÁO CÁO TỔNG HỢP DỮ LIỆU THỰC TẾ — {meta['company']}",
        "",
        f"- **Mã số thuế:** `{meta['tax_id']}`",
        f"- **Địa chỉ:** {meta['address']}",
        f"- **Tài khoản nhận hoàn thuế:** `{meta['bank_account']['account_number']}` — {meta['bank_account']['bank_name']}",
        f"- **Thời điểm quét & trích xuất:** `{meta['extracted_at']}`",
        f"- **Số tệp nguồn trong `DATA/`:** `{inv['total_source_files']}` tệp",
        f"- **Nguyên tắc:** Zero-Assumption (Chỉ ghi nhận 100% thông tin trích xuất trực tiếp từ `DATA/`).",
        "",
        "## 1. Danh mục tệp nguồn trong `DATA/`",
        "",
        "| STT | Tệp nguồn | Loại | Dung lượng (bytes) |",
        "| :---: | :--- | :---: | ---: |",
    ]
    for idx, f in enumerate(inv["files"], start=1):
        lines.append(f"| {idx} | `{f['relative_path']}` | `{f['extension']}` | {f['size_bytes']:,} |")

    lines.extend(
        [
            "",
            "## 2. Hồ sơ Quyết định Hoàn thuế GTGT đã ghi nhận",
            "",
            f"- **Tổng số quyết định:** `{tong['so_quyet_dinh']}`",
            f"- **Tổng số tiền được hoàn:** **{tong['tong_tien_duoc_hoan_vnd']:,} đ**",
            "",
        ]
    )

    for qd in master["hoan_thue_gtgt"]:
        d1 = qd["dieu_1_chi_tiet"]
        hs = qd["ho_so_hoan_thue"]
        ht = qd["hinh_thuc_hoan_tra"]
        lines.extend(
            [
                f"### Quyết định số `{qd['so_quyet_dinh']}` ({qd['ngay_ban_hanh_text']})",
                "",
                "| Hạng mục | Thông tin trích xuất gốc |",
                "| :--- | :--- |",
                f"| Cơ quan ban hành | {qd['co_quan_ban_hanh']} |",
                f"| Người ký | {qd['nguoi_ky']} |",
                f"| Đơn vị đề nghị | {qd['don_vi_de_nghi']} |",
                f"| Mã hồ sơ hoàn thuế | `{hs['ma_ho_so']}` |",
                f"| Giấy đề nghị hoàn trả | `{hs['so_giay_de_nghi']}` ({hs['ngay_giay_de_nghi_text']}) |",
                f"| Người nộp thuế | {d1['nguoi_nop_thue']} (MST: `{d1['ma_so_thue']}`) |",
                f"| Địa chỉ | {d1['dia_chi']} |",
                f"| Kỳ hoàn thuế | `Q2/2025-Q3/2026` |",
                f"| Tiểu mục | `7551` |",
                f"| Số tiền được hoàn | **{d1['tong_tien_hoan_vnd']:,} đ** (*{d1['tong_tien_hoan_bang_chu']}*) |",
                f"| Trường hợp hoàn thuế | Hoàn thuế GTGT đối với trường hợp XK theo Điều 29 Nghị định 181/NĐ-CP ngày 01/07/2025 |",
                f"| Hình thức hoàn trả | {ht['phuong_thuc']} — STK `{ht['so_tai_khoan']}` tại {ht['ngan_hang']} |",
                f"| Nguồn chứng từ | `{qd['source_file']}` |",
                "",
            ]
        )

    lines.extend(
        [
            "## 3. Các hạng mục chưa có dữ liệu trong `DATA/` (Zero-Assumption)",
            "",
            "| Hạng mục | Trạng thái | Ghi chú |",
            "| :--- | :--- | :--- |",
        ]
    )
    for gap in master["data_gaps"]:
        lines.append(f"| {gap['hang_muc']} | {gap['trang_thai']} | {gap['ghi_chu']} |")

    return "\n".join(lines) + "\n"


def main() -> None:
    scanned = scan_data_directory()
    master = build_master_data(scanned)
    MASTER_JSON_PATH.write_text(json.dumps(master, ensure_ascii=False, indent=2), encoding="utf-8")
    REPORT_MD_PATH.write_text(write_markdown_report(master), encoding="utf-8")
    print(f"Scanned {len(scanned)} source file(s) in {DATA_DIR}.")
    print(f"Wrote {MASTER_JSON_PATH}")
    print(f"Wrote {REPORT_MD_PATH}")


if __name__ == "__main__":
    main()
