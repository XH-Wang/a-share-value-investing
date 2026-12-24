#!/usr/bin/env python3
"""把巴芒每日扫描核心数据归档到 GitHub 仓库 daily-monitor/YYYY-MM-DD/。

用法：
    python3 scripts/sync_github_daily.py
    python3 scripts/sync_github_daily.py --date 2026-12-24
    python3 scripts/sync_github_daily.py --date 2026-12-24 --no-push

默认日期取 research_db.json 最新一条 daily_log 的 date；默认仓库为
/home/user/Doubao/chats/38413988677305858/a-share-value-investing
（可用 --repo 或环境变量 BAMANG_GITHUB_REPO 覆盖）。
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = SKILL_DIR / "data"
DEFAULT_REPO = Path("/home/user/Doubao/chats/38413988677305858/a-share-value-investing")
DEFAULT_PROJECT = Path("/home/user/Doubao/chats/38413988677305858/bamang")
CST = timezone(timedelta(hours=8))


def run(cmd, cwd=None, check=True, timeout=180):
    p = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, timeout=timeout)
    if check and p.returncode != 0:
        raise RuntimeError(f"命令失败：{' '.join(cmd)}\n{p.stdout}\n{p.stderr}")
    return p


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def latest_log_date(db):
    logs = db.get("daily_log") or []
    if not logs:
        return datetime.now(CST).strftime("%Y-%m-%d")
    return max(str(x.get("date", "")) for x in logs if x.get("date"))


def pick_holdings_file(data_dir):
    files = sorted((data_dir / "national_team").glob("holdings_agg_*.csv"))
    return files[-1] if files else None


def copy_file(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default="", help="归档日期 YYYY-MM-DD；默认取最新 daily_log 的日期")
    ap.add_argument("--repo", default=os.environ.get("BAMANG_GITHUB_REPO", str(DEFAULT_REPO)))
    ap.add_argument("--project", default=os.environ.get("BAMANG_PROJECT_DIR", str(DEFAULT_PROJECT)))
    ap.add_argument("--data", default=str(DATA_DIR))
    ap.add_argument("--no-push", action="store_true", help="仅落盘和提交，不推送远端")
    args = ap.parse_args()

    data_dir = Path(args.data)
    repo = Path(args.repo)
    project = Path(args.project)
    if not (data_dir / "research_db.json").exists():
        raise SystemExit(f"找不到数据库：{data_dir / 'research_db.json'}")
    if not (repo / ".git").exists():
        raise SystemExit(f"不是 Git 仓库：{repo}")

    db = load_json(data_dir / "research_db.json")
    date = args.date or latest_log_date(db)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise SystemExit(f"日期格式错误：{date}")
    log_entries = [x for x in db.get("daily_log", []) if str(x.get("date")) == date]
    if not log_entries:
        raise SystemExit(f"research_db.json 中没有 {date} 的 daily_log，拒绝归档错误日期")
    daily_log = log_entries[-1]
    quotes_meta = load_json(data_dir / "raw" / "quotes_meta.json")
    publish = load_json(data_dir / "publish.json")
    report = project / "reports" / f"{date}-每日巴芒观察.md"
    if not report.exists():
        raise SystemExit(f"缺少当日报告：{report}")

    # 同步远端；空仓库首次提交时跳过 rebase。
    run(["git", "fetch", "origin"], cwd=repo)
    has_remote_main = run(["git", "rev-parse", "--verify", "--quiet", "origin/main"], cwd=repo, check=False).returncode == 0
    if has_remote_main:
        run(["git", "pull", "--rebase", "origin", "main"], cwd=repo)

    target = repo / "daily-monitor" / date
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True, exist_ok=True)

    copied = []

    def add(src, rel):
        src = Path(src)
        if not src.exists():
            raise SystemExit(f"缺少归档文件：{src}")
        copy_file(src, target / rel)
        copied.append({"path": rel, "bytes": src.stat().st_size, "sha256": file_sha256(src)})

    add(report, "report.md")
    core = [
        "research_db.json",
        "records.json",
        "screen_result.csv",
        "dcf_result.csv",
        "operating_health.json",
        "research_queue.json",
        "funnel.json",
        "publish.json",
        "not_scanned.json",
        "rating_policy.json",
        "announcements.json",
        "gate1_evidence.json",
        "concessions.json",
        "raw/quotes.csv",
        "raw/quotes_meta.json",
        "national_team/report_data.json",
        "national_team/priority_codes.json",
    ]
    for rel in core:
        add(data_dir / rel, f"data/{rel}")
    holdings = pick_holdings_file(data_dir)
    if holdings:
        add(holdings, f"data/national_team/{holdings.name}")

    manifest = {
        "scan_date": date,
        "market_as_of": quotes_meta.get("as_of"),
        "quotes_fetched_at": quotes_meta.get("fetched_at"),
        "rule_version": daily_log.get("rule_version"),
        "new_deep": daily_log.get("new_deep"),
        "screened": daily_log.get("screened"),
        "deep_researched": (db.get("progress") or {}).get("deep_researched"),
        "online_url": publish.get("online_url"),
        "release_id": (publish.get("last_publish") or {}).get("release_id"),
        "generated_at": datetime.now(CST).isoformat(timespec="seconds"),
        "files": copied,
    }
    (target / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 更新日期索引
    idx_path = repo / "daily-monitor" / "index.json"
    entries = []
    if idx_path.exists():
        try:
            entries = load_json(idx_path).get("days", [])
        except Exception:
            entries = []
    entries = [e for e in entries if e.get("scan_date") != date]
    entries.append({
        "scan_date": date,
        "market_as_of": manifest["market_as_of"],
        "new_deep": manifest["new_deep"],
        "deep_researched": manifest["deep_researched"],
        "rule_version": manifest["rule_version"],
        "path": f"daily-monitor/{date}/",
    })
    entries.sort(key=lambda e: e.get("scan_date", ""), reverse=True)
    idx_path.write_text(json.dumps({"updated_at": datetime.now(CST).isoformat(timespec="seconds"), "days": entries}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 只提交归档目录和索引，不碰仓库内其他文件
    run(["git", "add", f"daily-monitor/{date}", "daily-monitor/index.json"], cwd=repo)
    staged = run(["git", "diff", "--cached", "--quiet"], cwd=repo, check=False)
    if staged.returncode == 0:
        print(f"无变化：daily-monitor/{date} 已是最新")
        return
    run(["git", "commit", "-m", f"daily-monitor: {date}"], cwd=repo)
    commit = run(["git", "rev-parse", "--short", "HEAD"], cwd=repo).stdout.strip()
    if args.no_push:
        print(f"已提交 {commit}（未推送，--no-push）")
    else:
        run(["git", "push", "-u", "origin", "main"], cwd=repo, timeout=300)
        print(f"已提交并推送 {commit}: daily-monitor/{date}（{len(copied)} 个文件）")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"GitHub 每日监控归档失败：{e}", file=sys.stderr)
        sys.exit(1)