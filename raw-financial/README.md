# 原始财务数据层（raw-financial）

本目录由 `bamang-value-research` 技能自动同步，供不同投资研究系统独立读取和复算。

- **原始数据与计算指标分离**：本目录只保存源表原始字段，不保存估值结论。
- **单位**：金额为人民币元；比率按源表原始口径；日期为 YYYY-MM-DD。
- **缺失值**：统一为 `null`，不以 0 或模拟值填补。
- **分片**：按报告期年份和报表分片（`statements/<year>/<table>.json.gz`），公司行动按年份分片。
- **最新索引**：只有全部文件通过大小、SHA256 与 gzip 可读性校验后才更新 `index.json`；同步失败时保留上一有效版本。
- **版本标识**：`index.json` 记录 `version_id`（`raw-financial-v1:<manifest_sha256>`）；每日归档 `manifest.json` 同时记录 `raw_financial.version_id`、`manifest_sha256` 与该快照对应的 `git_commit`。
- **字段说明**：见 `data_dictionary.md` 与 `data_dictionary.json`。
- **修订记录**：`revisions.jsonl`。

注意：本目录不包含账号、密钥、Token 或个人持仓等敏感信息；两个投资研究系统可独立计算，不要求判断一致。
