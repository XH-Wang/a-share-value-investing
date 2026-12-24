# 每日监控归档

每日一个日期目录 `YYYY-MM-DD/`，日期为扫描运行日期（与 `daily_log.date`、日报文件名一致）；行情实际截止日以 `manifest.json.market_as_of` 和 `data/raw/quotes_meta.json` 为准。休市日会如实标注最近交易日，不把上一交易日说成当日收盘。

每个日期目录包含：

| 文件 | 内容 |
|---|---|
| `report.md` | 当日五段式日报 |
| `manifest.json` | 日期、行情截止日、规则版本、核心计数、文件 SHA256 |
| `data/research_db.json` | 研究主库（stocks/pools/progress/coverage/freshness/daily_log/national_team） |
| `data/records.json` | 深度研究档案 |
| `data/screen_result.csv` | 全市场初筛结果 |
| `data/dcf_result.csv` | 三情景 FCFE 估值结果 |
| `data/operating_health.json` | 经营健康度与 V3.4 否决结果 |
| `data/research_queue.json` | 研究队列 |
| `data/funnel.json` | 初筛漏斗 |
| `data/publish.json` | 固定工作台发布记录 |
| `data/not_scanned.json` / `data/rating_policy.json` | 不看级别与行业封顶口径 |
| `data/announcements.json` / `data/gate1_evidence.json` | 公告与门1 证据 |
| `data/concessions.json` | 有限经营期登记 |
| `data/raw/quotes.csv` / `data/raw/quotes_meta.json` | 收盘行情快照与元信息 |
| `data/national_team/` | 国家队分析、优先队列、持仓聚合 |

索引文件 `index.json` 按日期倒序列出每日核心计数与目录。