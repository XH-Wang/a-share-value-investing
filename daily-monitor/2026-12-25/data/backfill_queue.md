# 补采与核验队列（2026-12-25）

- 生成时间：2026-12-25 01:21:18；行情截止：2026-12-24
- 总事项 99：待处理 99；高优 95 / 中优 3 / 低优 1
- 原则：仅登记待补采/待核验事项与后续动作；缺失值保持 null，不使用 0、模拟或未核实推断填补；核实后须回写数据源并保留修订记录与证据链接。

| 类别 | 数量 | 说明 |
|---|---:|---|
| abnormal_financial_value | 53 | 数据质量检查命中的 53 条异常数值（逐条队列） |
| bank_history_metrics | 42 | 银行 2016–2022 历史专用指标（42 家，逐家队列） |
| buyback_cancellation | 1 | 回购注销完成状态与股本变化公告核验 |
| equity_incentive_terms | 1 | 股权激励授予数量/行权条件公告解析 |
| announcement_original_links | 1 | 定期报告/重大公告原始 PDF 链接补采 |
| equity_changes_and_incentives_2016_2019 | 1 | 2016–2019 股权变动与激励历史分片补采 |

完整逐条清单见 `backfill_queue.json` / `backfill_queue.csv`；其中银行 42 家、异常 53 条为逐条事项，其余为批次事项。
