# A 股价值投资 · 每日监控与原始财务数据平台

本仓库由「巴芒价值投资」每日收盘扫描自动归档，包含每日研究结果和独立的原始财务数据层，供不同的投资研究系统（包括 ChatGPT）各自独立计算和复算，不要求两个系统的投资判断一致。

- 每日归档目录：`daily-monitor/YYYY-MM-DD/`（路径与核心文件名向后兼容）
- 日期索引：`daily-monitor/index.json`
- 原始财务数据独立目录：`raw-financial/`
- 固定在线工作台：https://4mmgzqrqvqw9r.doubao.link/app/app_17k1pmcyf4p

## 1. 每日归档（daily-monitor）

每个交易日目录 `daily-monitor/YYYY-MM-DD/` 包含：

- `report.md`：当日研究简报
- `manifest.json`：扫描日期、行情截止日、规则版本、文件清单与 SHA256、原始财务层不可变版本标识
- `data/research_db.json`、`data/records.json`：研究数据库与企业档案
- `data/screen_result.csv`、`data/dcf_result.csv`、`data/operating_health.json`：初筛、估值与经营健康度
- `data/raw/quotes.csv`、`data/raw/quotes_meta.json`：最新有效交易日收盘行情与行情日期
- `data/data_quality.json`、`data/data_quality_report.md`：数据质量与覆盖率报告
- `data/a_share_funnel.json` / `.md`、`data/a_share_roster.csv`、`data/a_share_exclusions.csv`：纯 A 股扫描漏斗、严格沪深北 A 股名册与排除明细
- `data/valuation_audit.json`、`data/model_change_log.jsonl`：估值模型审计、输入快照、专项复核与模型变更日志
- `data/backfill_queue.json` / `.csv` / `.md`：补采与核验队列
- `data/independent_test_result.json`：独立估值测试结果与失败代码（关键测试失败时不得作为通过；失败企业不得晋升“关注”）
- `data/raw_financial/raw_financial_manifest.json`、`data/raw_financial/data_dictionary.md` / `.json`：原始财务源清单与数据字典
- 其他：`data/national_team/`、`data/conclusion_changes_summary.json`、`data/publish.json` 等

`daily-monitor/index.json` 的每个日期条目保留旧字段，并增加：

- `raw_financial_version_id`：原始财务层不可变版本标识
- `raw_financial_git_commit`：该版本对应的 Git Commit SHA
- `raw_financial_status`：`valid` 或 `stale`（同步失败时明确标记数据过期，仍指向上一有效版本）

## 2. 原始财务数据库（raw-financial）

`raw-financial/` 只保存源表原始字段，不保存估值结论或投资判断；原始数据与计算指标分开。

- 年度范围：2016–2025 年年报 + 最新报告期（当前为 2026-09-30）
- 三表分片：`statements/<year>/{income,balance,cashflow}.json.gz`；最新期：`statements/latest/`
- 分红、回购、股本变动、股权激励：`corporate_actions/<type>/<year>.json.gz`
- 银行等金融企业专用指标：`bank_metrics.json.gz`（已有 2023–2026 共 12 期；2016–2022 缺失项在补采队列中登记）
- 修订记录：`revisions.jsonl`（未经说明不覆盖历史数据）
- 数据字典：`data_dictionary.md` / `data_dictionary.json`（字段含义、单位、来源、计算公式与缺失值处理）
- 清单与校验：`manifest.json`（逐文件大小与 SHA256）、`index.json`（仅当全部文件校验通过后更新，`status=valid`）

约定：金额单位为人民币元；比率按源表原始口径；日期为 `YYYY-MM-DD`；缺失值使用 `null`，不拿 0 或模拟值填补。对无法获取的数据，记录缺失原因与后续补采计划（见 `raw_financial_manifest.json` 和 `data/backfill_queue.json`），不编造。

### 不可变版本标识

原始财务层的版本标识为：

```text
version_id = raw-financial-v1:<raw-financial/manifest.json 的 SHA256>
```

每日归档 `daily-monitor/YYYY-MM-DD/manifest.json` 的 `raw_financial` 字段记录：

```json
{
  "version_id": "raw-financial-v1:<sha256>",
  "manifest_sha256": "<sha256>",
  "git_commit": "<40 位 Git Commit SHA>",
  "status": "valid",
  "data_date": "YYYY-MM-DD",
  "as_of_latest_report": "YYYY-MM-DD"
}
```

`raw-financial/` 仅在内容变化时单独提交为不可变快照；未变化时后续每日归档复用同一 `version_id` 与 `git_commit`。

## 3. 数据质量报告

每日归档 `daily-monitor/YYYY-MM-DD/data/` 下的 `data_quality.json` / `data_quality_report.md`、`a_share_funnel.json` / `.md`、`a_share_roster.csv`、`a_share_exclusions.csv`：

- 严格沪深北 A 股名册：从全部代码中剔除非 A 证券（B 股、新三板、老三板/退市），单独列出
- 纯 A 股扫描漏斗：逐阶段列明分子、分母、覆盖率与排除原因（非 A 证券、中药不看级别、行情缺失等）
- 保留原有旧混合口径统计（`data/funnel.json` 与 `data_quality.json.coverage` 旧字段不变），不替换历史可比口径
- 区分正常交易、停牌、新上市/次新股、退市/非 A 证券、数据缺失
- 重复代码、报告期错配、异常数值与修订日志逐项记录

## 4. 估值审计

`data/valuation_audit.json` 记录模型版本（V3.1-FCFE）、公式、参数、每家企业输入快照、异常高安全边际/高价值/情景差距复核清单与市场异常统计；`data/model_change_log.jsonl` 追加模型与口径变更原因及日期。

其中 `reconciliation_601518` 记录吉林高速旧独立手算 2.78 元与引擎 3.0187 元的差异来源：旧测试为 V2.2 FCFF 口径（9% 折现、5 年净利中位作所有者盈余、旧现金/负债近似），现行引擎为 V3.1-FCFE（10%、正常化净利×现金转化率、富余现金折扣、有限期整数折现、有息负债明细）；未修改引擎参数。独立测试结果见 `data/independent_test_result.json`。

## 5. 补采与核验队列

`data/backfill_queue.json` / `.csv` / `.md` 登记尚未解决的缺失或待核验事项：银行 2016–2022 历史指标（42 家）、异常数值（53 条）、回购注销、股权激励条款、公告原始 PDF 链接、2016–2019 股权变动/激励分片。每条包含缺失原因、当前状态、后续动作与证据来源；核实后回写源数据并保留修订记录，不以 0、模拟值或未核实推断填补。

## 6. 历史版本读取方法

1. **按日读取研究结果**：直接读取 `daily-monitor/YYYY-MM-DD/`；日期不存在时回退到 `daily-monitor/index.json` 中最近日期。旧有 ChatGPT 读取路径（`daily-monitor/YYYY-MM-DD/data/*.csv|json`）保持兼容。
2. **确认当日对应的原始财务版本**：读取当日 `manifest.json` 中的 `raw_financial.version_id`、`manifest_sha256`、`git_commit` 与 `status`。若 `status=stale`，表示当日原始层同步失败、仍沿用上一有效版本，不应把该日期当作原始层最新快照。
3. **按不可变版本读取原始财务数据（推荐）**：
   - 先读取 `raw-financial/index.json`（`status=valid` 时可用），取 `version_id` / `manifest_sha256`；
   - 再读取 `raw-financial/manifest.json`，用 `files[].path`、`bytes`、`sha256` 逐文件校验；
   - 历史日期按当日 manifest 记录的 `git_commit` 读取：
     `https://raw.githubusercontent.com/XH-Wang/a-share-value-investing/<git_commit>/raw-financial/...`
     或本地/克隆仓库 `git show <git_commit>:raw-financial/...`。
4. **程序化校验**：用 `sha256(manifest.json)` 与 `version_id` 后 64 位比对；若校验不一致，不要使用该快照，回退到最近 `status=valid` 的版本。

## 7. 更新方式

每日 17:00 扫描完成并发布工作台后，执行：

```bash
python3 scripts/sync_daily.py --date YYYY-MM-DD
```

同步流程：先在临时目录完整复制并校验 `raw-financial`（gzip 可读、文件大小、SHA256），全部通过后才原子替换并单独提交原始层快照；再写带 `version_id`/`git_commit` 的每日 manifest，逐文件校验后更新 `daily-monitor/index.json`，最后提交并推送 `main`。任何一步失败都不会更新 `index.json` 指向不完整数据，并保留上一有效版本。不指定 `--date` 时默认取最新 `daily_log` 日期。

只推送公开市场数据、原始财务数据与研究结果，不存放账号、密钥、Token、个人持仓或本机绝对路径。两个投资研究系统共享本仓库作为基础数据平台，可独立形成投资判断。