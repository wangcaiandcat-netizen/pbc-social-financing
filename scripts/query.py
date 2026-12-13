"""DeepFin PBC queries. Import catalog, table and history to reuse one Python process."""
import argparse
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def _read(path, payload=None):
    base = os.getenv("DEEPFIN_BASE_URL", "https://deepfin.vip").rstrip("/")
    url = urlsplit(base)
    if (not url.hostname or url.username is not None or url.query or url.fragment
            or not (url.scheme == "https" or (url.scheme == "http" and url.hostname in {"localhost", "127.0.0.1", "::1"}))):
        raise ValueError("仅支持 HTTPS 或本机环回 HTTP 地址")
    headers = {"Content-Type": "application/json"}
    if key := os.getenv("DEEPFIN_MARKET_API_KEY"):
        headers["X-API-Key"] = key
    data = json.dumps(payload).encode() if payload is not None else None
    request = Request(base + "/api/v1/external/market/" + path, data=data, headers=headers)
    with build_opener(NoRedirect).open(request, timeout=30) as response:
        return json.load(response)


def catalog(year_from=None, year_to=None, keyword=None, *, titles_only=False):
    filters = {"year_from": year_from, "year_to": year_to, "keyword": keyword}
    if keyword and not titles_only:
        filters["include_cells"] = "true"
    return _read("pbc-statistics?" + urlencode({k: v for k, v in filters.items() if v is not None}))


def table(table_id):
    return _read(f"pbc-statistics/{int(table_id)}")


def unit_for(sheet, row, column):
    """Return the unit of a data cell using zero-based coordinates, or None if unclear."""
    rows = sheet["rows"]
    if not 0 <= row < len(rows) or not 0 <= column < len(rows[row]) or rows[row][column] is None:
        return None
    marks = [m for m in sheet.get("row_units", []) if m["row"] == row]
    if marks:
        return marks[0]["unit"] if len({m["unit"] for m in marks}) == 1 else None
    section = max((m for m in sheet.get("unit_declarations", []) if m["row"] <= row),
                  key=lambda m: m["row"], default=None)
    start = section["row"] if section else 0
    labels = [m for m in sheet.get("column_units", [])
              if m["column"] == column and start <= m["row"] <= row]
    if labels:
        return max(labels, key=lambda m: m["row"])["unit"]
    return section["unit"] if section else sheet.get("unit")


def history(date_from=None, date_to=None, region="全国", *, supplements=False):
    return _read("social-financing", dict(mode="history", date_from=date_from, date_to=date_to,
                                           region=region, supplements=supplements))


def main():
    parser = argparse.ArgumentParser()
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--mode", choices=["history", "monthly", "weekly"], default="monthly")
    action.add_argument("--catalog", action="store_true")
    action.add_argument("--table-id", type=int)
    parser.add_argument("--year-from", type=int)
    parser.add_argument("--year-to", type=int)
    parser.add_argument("--keyword", help="目录关键词，默认也检索工作表内容")
    parser.add_argument("--titles-only", action="store_true", help="仅检索表名和栏目")
    parser.add_argument("--brief", action="store_true", help="只在终端精简目录字段，保留所有候选")
    parser.add_argument("--output", type=Path, help="完整响应另存为 UTF-8 JSON，不覆盖已有文件")
    parser.add_argument("--from", dest="date_from")
    parser.add_argument("--to", dest="date_to")
    parser.add_argument("--region", default="全国")
    parser.add_argument("--supplements", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = vars(parser.parse_args())
    raw = args.pop("json")
    output = args.pop("output")
    brief = args.pop("brief")
    titles_only = args.pop("titles_only")
    is_catalog = args.pop("catalog")
    table_id = args.pop("table_id")
    filters = {k: args.pop(k) for k in ("year_from", "year_to", "keyword")}
    filters = {k: v for k, v in filters.items() if v is not None}
    if (filters or titles_only or brief) and not is_catalog:
        parser.error("年度和表名筛选请配合 --catalog")
    if is_catalog or table_id is not None:
        if args["date_from"] or args["date_to"] or args["supplements"] or args["region"] != "全国":
            parser.error("原表目录使用 --year-from、--year-to、--keyword 筛选")
        raw = True
    if output and output.exists():
        parser.error("输出文件已存在，请复用已有数据或另选新路径")
    try:
        if is_catalog:
            result = catalog(**filters, titles_only=titles_only)
        elif table_id is not None:
            result = table(table_id)
        else:
            result = _read("social-financing", args)
        if output:
            with output.open("x", encoding="utf-8") as stream:
                json.dump(result, stream, ensure_ascii=False, separators=(",", ":"))
            if not brief:
                print(f"已保存 {output}")
        if brief:
            keys = ("id", "data_year", "category", "title", "issue", "matched_by",
                    "unit_status", "unit", "currency", "units", "unit_raw")
            items = [{k: row[k] for k in keys if k in row} for row in result["items"]]
            print(json.dumps({"count": len(items), "items": items}, ensure_ascii=False, separators=(",", ":")))
        elif not output:
            print(json.dumps(result, ensure_ascii=False) if raw else result["text"])
    except HTTPError as exc:
        if exc.code == 429:
            sys.exit("央行统计接口 HTTP 429，已限流，请暂停批量查询。")
        sys.exit(f"央行统计接口 HTTP {exc.code}，请核对实例地址、市场数据权限和请求参数。")
    except (URLError, TimeoutError, ValueError, KeyError, TypeError):
        sys.exit("无法读取社融数据，请检查 DeepFin 实例连接和响应。")
    except OSError as exc:
        sys.exit(f"无法保存响应或连接服务，请检查路径、文件是否已存在及连接。{exc}")


if __name__ == "__main__":
    main()

