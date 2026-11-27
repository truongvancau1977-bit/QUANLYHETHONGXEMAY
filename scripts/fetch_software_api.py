#!/usr/bin/env python3
"""
Bộ kết nối API Phần mềm -> Hoàng Cầu & Xe Điện Xanh 365.
Dùng thư viện chuẩn Python (không cần cài thêm package).
Đọc cấu hình từ biến môi trường hoặc tệp .env (local).
"""

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


def load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip())


def build_headers() -> dict[str, str]:
    auth_type = os.environ.get("SOFTWARE_AUTH_TYPE", "bearer").lower()
    api_key = os.environ.get("SOFTWARE_API_KEY", "").strip()
    header_name = os.environ.get("SOFTWARE_API_HEADER", "Authorization").strip()
    headers = {"Accept": "application/json", "User-Agent": "HCX365-Bot-Sync/1.0"}

    if not api_key or api_key == "dien_api_key_hoac_token_tai_day":
        return headers

    if auth_type == "bearer":
        headers[header_name] = f"Bearer {api_key}"
    elif auth_type == "basic":
        headers[header_name] = f"Basic {api_key}"
    else:
        headers[header_name] = api_key
    return headers


def fetch_json(url: str, headers: dict[str, str], timeout: int = 20):
    req = urllib.request.Request(url, headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    load_dotenv(ROOT / ".env")
    base_url = os.environ.get("SOFTWARE_API_BASE_URL", "").strip().rstrip("/")
    api_key = os.environ.get("SOFTWARE_API_KEY", "").strip()

    if not base_url or base_url == "https://api.tenphanmem.vn/v1" or not api_key or api_key == "dien_api_key_hoac_token_tai_day":
        print("Chưa cấu hình SOFTWARE_API_BASE_URL hoặc SOFTWARE_API_KEY thực tế. Giữ nguyên dữ liệu hiện có.")
        return 0

    headers = build_headers()
    endpoints = {
        "inventory": os.environ.get("SOFTWARE_ENDPOINT_INVENTORY", "/inventory").strip(),
        "sales": os.environ.get("SOFTWARE_ENDPOINT_SALES", "/sales").strip(),
        "pricing": os.environ.get("SOFTWARE_ENDPOINT_PRICING", "/products").strip(),
    }

    sync_report = {
        "synced_at": datetime.now(timezone.utc).isoformat(),
        "base_url": base_url,
        "results": {},
    }

    for name, ep in endpoints.items():
        if not ep:
            continue
        url = f"{base_url}/{ep.lstrip('/')}"
        try:
            payload = fetch_json(url, headers)
            out_file = DATA_DIR / f"api_raw_{name}.json"
            out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            count = len(payload) if isinstance(payload, list) else len(payload.get("data", [])) if isinstance(payload, dict) and isinstance(payload.get("data"), list) else 1
            sync_report["results"][name] = {"status": "ok", "records": count, "file": f"data/api_raw_{name}.json"}
            print(f"[OK] {name}: đã lưu {count} bản ghi vào {out_file.name}")
        except urllib.error.HTTPError as e:
            sync_report["results"][name] = {"status": "http_error", "code": e.code, "reason": str(e.reason)}
            print(f"[LỖI HTTP] {name} ({url}): {e.code} {e.reason}", file=sys.stderr)
        except Exception as e:
            sync_report["results"][name] = {"status": "error", "message": str(e)}
            print(f"[LỖI] {name} ({url}): {e}", file=sys.stderr)

    (DATA_DIR / "api_sync_status.json").write_text(
        json.dumps(sync_report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
