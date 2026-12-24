# A 股价值投资 · 每日监控

本仓库用于归档「巴芒价值投资」每日收盘后的 A 股扫描结果。

- 每日归档目录：`daily-monitor/YYYY-MM-DD/`
- 日期索引：`daily-monitor/index.json`
- 固定在线工作台：https://4mmgzqrqvqw9r.doubao.link/app/app_17k1pmcyf4p

## 每日归档包含

- `report.md`：当日五段式研究简报
- `manifest.json`：扫描日期、行情截止日、规则版本、文件清单与校验值
- `data/research_db.json`：完整研究数据库（池、进度、覆盖、daily_log、国家队摘要）
- `data/records.json`：已深度研究企业档案
- `data/screen_result.csv`、`data/dcf_result.csv`、`data/operating_health.json`：初筛、估值与经营健康度结果
- `data/raw/quotes.csv`、`data/raw/quotes_meta.json`：收盘行情与行情日期
- `data/national_team/`：国家队持仓分析、优先队列与持仓聚合
- `data/publish.json`：在线工作台发布记录

## 更新方式

每日 17:00 扫描完成并发布工作台后，执行：

```bash
python3 scripts/sync_daily.py --date YYYY-MM-DD
```

脚本会复制当日核心数据、生成 manifest 和日期索引，提交并推送到 `main`。不指定 `--date` 时默认取 `research_db.json` 最新一条 `daily_log` 的日期。

只推送公开市场数据与研究结果，不存放账号、密钥、个人持仓或本机绝对路径。