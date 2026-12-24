#!/usr/bin/env python3
"""把巴芒每日扫描核心数据归档到 GitHub 仓库 daily-monitor/YYYY-MM-DD/，
并把独立原始财务数据层同步到 raw-financial/（V3.5，2026-12-25 扩展）。

向后兼容：
  - main 分支、daily-monitor/index.json、daily-monitor/YYYY-MM-DD/ 路径和核心文件名不变；
  - 新增 raw-financial/ 目录，不影响 ChatGPT 既有读取路径。

用法：
    python3 scripts/sync_github_daily.py
    python3 scripts/sync_github_daily.py --date 2026-12-24
    python3 scripts/sync_github_daily.py --date 2026-12-24 --no-push
    python3 scripts/sync_github_daily.py --skip-raw   # 仅同步每日归档

默认日期取 research_db.json 最新一条 daily_log 的 date；默认仓库为
/home/user/Doubao/chats/38413988677305858/a-share-value-investing
（可用 --repo 或环境变量 BAMANG_GITHUB_REPO 覆盖）。
"""
import argparse
import gzip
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


def run(cmd, cwd=None, check=True, timeout=300):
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


def validate_manifest_files(target, manifest):
    """逐文件校验大小与 SHA256；全部通过才视为可发布。"""
    for f in manifest.get("files", []):
        p = target / f["path"]
        if not p.exists():
            raise RuntimeError(f"校验失败：缺少 {f['path']}")
        if p.stat().st_size != f["bytes"]:
            raise RuntimeError(f"校验失败：{f['path']} 大小不一致")
        if file_sha256(p) != f["sha256"]:
            raise RuntimeError(f"校验失败：{f['path']} SHA256 不一致")
    return True


def validate_gz_tree(root):
    for p in root.rglob("*.json.gz"):
        try:
            with gzip.open(p, "rt", encoding="utf-8") as f:
                json.load(f)
        except Exception as e:
            raise RuntimeError(f"原始财务 gzip 校验失败：{p}：{e}")


def sync_raw_financial(raw_src, repo, data_date):
    """同步独立原始财务层到 repo/raw-financial/，全部校验通过后才写 index.json。"""
    if not raw_src.exists() or not (raw_src / "raw_financial_manifest.json").exists():
        print("未发现 data/raw_financial，跳过原始财务层同步")
        return None
    dst = repo / "raw-financial"
    dst.mkdir(parents=True, exist_ok=True)
    # 复制所有原始层文件（不含旧的 manifest/index/README，稍后重写）
    for src in raw_src.rglob("*"):
        if not src.is_file():
            continue
        rel = src.relative_to(raw_src)
        if rel.name in ("index.json", "manifest.json", "README.md") and len(rel.parts) == 1:
            continue
        copy_file(src, dst / rel)

    src_manifest = load_json(raw_src / "raw_financial_manifest.json")
    readme = """# 原始财务数据层（raw-financial）

本目录由 `bamang-value-research` 技能自动同步，供不同投资研究系统独立读取和复算。

- **原始数据与计算指标分离**：本目录只保存源表原始字段，不保存估值结论。
- **单位**：金额为人民币元；比率按源表原始口径；日期为 YYYY-MM-DD。
- **缺失值**：统一为 `null`，不以 0 或模拟值填补。
- **分片**：按报告期年份和报表分片（`statements/<year>/<table>.json.gz`），公司行动按年份分片。
- **最新索引**：只有全部文件通过大小、SHA256 与 gzip 可读性校验后才更新 `index.json`；同步失败时保留上一有效版本。
- **字段说明**：见 `data_dictionary.md` 与 `data_dictionary.json`。
- **修订记录**：`revisions.jsonl`。

注意：本目录不包含账号、密钥、Token 或个人持仓等敏感信息；两个投资研究系统可独立计算，不要求判断一致。
"""
    (dst / "README.md").write_text(readme, encoding="utf-8")

    validate_gz_tree(dst)

    files = []
    for p in sorted(dst.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(dst).as_posix()
        if rel in ("manifest.json", "index.json"):
            continue
        files.append({"path": rel, "bytes": p.stat().st_size, "sha256": file_sha256(p)})
    manifest = {
        "schema_version": "raw-financial-v1",
        "generated_at": datetime.now(CST).strftime("%Y-%m-%d %H:%M:%S"),
        "data_date": data_date,
        "as_of_latest_report": src_manifest.get("as_of_latest_report"),
        "annual_years": src_manifest.get("annual_years"),
        "a_share_roster": src_manifest.get("a_share_roster"),
        "unit": src_manifest.get("unit"),
        "coverage_codes": src_manifest.get("coverage_codes"),
        "known_gaps": src_manifest.get("known_gaps"),
        "missing_policy": src_manifest.get("missing_policy"),
        "source_manifest": "raw-financial/raw_financial_manifest.json",
        "data_dictionary": "raw-financial/data_dictionary.md",
        "data_dictionary_json": "raw-financial/data_dictionary.json",
        "files": files,
        "file_count": len(files),
        "total_bytes": sum(x["bytes"] for x in files),
        "sha256_policy": "files[].sha256 为各自文件内容 SHA256；index.json 记录本 manifest 的 SHA256。",
        "sensitive_policy": "仅同步公开市场与原始财务数据，不包含账号、密钥、Token 或个人持仓。",
    }
    (dst / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    validate_manifest_files(dst, manifest)
    # 所有文件校验通过后才更新最新索引
    index = {
        "schema_version": "raw-financial-v1",
        "status": "valid",
        "data_date": data_date,
        "as_of_latest_report": src_manifest.get("as_of_latest_report"),
        "annual_years": src_manifest.get("annual_years"),
        "manifest_path": "raw-financial/manifest.json",
        "manifest_sha256": file_sha256(dst / "manifest.json"),
        "dictionary_path": "raw-financial/data_dictionary.md",
        "dictionary_sha256": file_sha256(dst / "data_dictionary.md") if (dst / "data_dictionary.md").exists() else None,
        "file_count": len(files),
        "total_bytes": manifest["total_bytes"],
        "updated_at": manifest["generated_at"],
    }
    (dst / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"原始财务层已校验并写索引：{len(files)} 个文件，{manifest['total_bytes']/1024/1024:.1f} MB，data_date={data_date}")
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default="", help="归档日期 YYYY-MM-DD；默认取最新 daily_log 的日期")
    ap.add_argument("--repo", default=os.environ.get("BAMANG_GITHUB_REPO", str(DEFAULT_REPO)))
    ap.add_argument("--project", default=os.environ.get("BAMANG_PROJECT_DIR", str(DEFAULT_PROJECT)))
    ap.add_argument("--data", default=str(DATA_DIR))
    ap.add_argument("--raw-dir", default=str(DATA_DIR / "raw_financial"))
    ap.add_argument("--skip-raw", action="store_true", help="仅同步每日归档，不同步 raw-financial/")
    ap.add_argument("--no-push", action="store_true", help="仅落盘和提交，不推送远端")
    args = ap.parse_args()

    data_dir = Path(args.data)
    repo = Path(args.repo)
    project = Path(args.project)
    raw_dir = Path(args.raw_dir)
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
    # V3.5 新增：数据质量、估值审计、结论变更与数据字典（存在则归档，保持旧归档兼容）
    extras = [
        "data_quality.json", "data_quality_report.md",
        "securities_master.csv",
        "valuation_audit.json",
        "conclusion_changes_summary.json",
        "model_change_log.jsonl",
        "raw_financial/raw_financial_manifest.json",
        "raw_financial/data_dictionary.md",
        "raw_financial/data_dictionary.json",
    ]
    for rel in extras:
        if (data_dir / rel).exists():
            add(data_dir / rel, f"data/{rel}")

    dq = load_json(data_dir / "data_quality.json") if (data_dir / "data_quality.json").exists() else {}
    rfm = load_json(raw_dir / "raw_financial_manifest.json") if (raw_dir / "raw_financial_manifest.json").exists() else {}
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
        "data_quality": {
            "coverage": dq.get("coverage"),
            "roster": dq.get("roster"),
        },
        "raw_financial": {
            "path": "raw-financial/",
            "index": "raw-financial/index.json",
            "data_date": rfm.get("generated_at"),
            "as_of_latest_report": rfm.get("as_of_latest_report"),
            "version": rfm.get("version"),
        },
        "files": copied,
        "archive_compat": "保留原 daily-monitor/YYYY-MM-DD/ 路径与核心文件名；新增文件为向后兼容扩展。",
    }
    (target / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    validate_manifest_files(target, manifest)

    # 原始财务层（独立目录，校验后才写 index.json）
    raw_manifest = None
    if not args.skip_raw:
        raw_manifest = sync_raw_financial(raw_dir, repo, date)

    # 更新日期索引（在所有必要归档文件与 raw-financial 校验通过之后）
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
        "raw_financial_path": ("raw-financial/" if raw_manifest else None),
        "raw_financial_data_date": (raw_manifest.get("data_date") if raw_manifest else None),
    })
    entries.sort(key=lambda e: e.get("scan_date", ""), reverse=True)
    idx_path.write_text(json.dumps({"days": entries}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 只提交归档目录、索引和 raw-financial，不碰仓库内其他文件
    add_paths = [f"daily-monitor/{date}", "daily-monitor/index.json"]
    if raw_manifest:
        add_paths.append("raw-financial")
    run(["git", "add"] + add_paths, cwd=repo)
    staged = run(["git", "diff", "--cached", "--quiet"], cwd=repo, check=False)
    if staged.returncode == 0:
        print(f"无变化：daily-monitor/{date} 与 raw-financial 已是最新")
        return
    run(["git", "commit", "-m", f"daily-monitor: {date}" + (" + raw-financial v1" if raw_manifest else "")], cwd=repo)
    commit = run(["git", "rev-parse", "--short", "HEAD"], cwd=repo).stdout.strip()
    if args.no_push:
        print(f"已提交 {commit}（未推送，--no-push）")
    else:
        run(["git", "push", "-u", "origin", "main"], cwd=repo, timeout=300)
        print(f"已提交并推送 {commit}: daily-monitor/{date}（{len(copied)} 个文件）"
              + (f" + raw-financial（{raw_manifest['file_count']} 个文件）" if raw_manifest else ""))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"GitHub 每日监控归档失败：{e}", file=sys.stderr)
        sys.exit(1)