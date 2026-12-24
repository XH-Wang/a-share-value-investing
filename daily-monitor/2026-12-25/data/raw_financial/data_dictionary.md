# 原始财务数据字典（raw-financial-dict-v1）

生成时间：2026-12-25 00:33:45

## 通用约定

- 金额单位：元（CNY）；除非字段说明另有标注
- 比率单位：百分数数值（如 12.5 表示 12.5%）；以源表原始口径为准
- 缺失值：null；不得以 0、空字符串或模拟值填补
- 原始与计算分离：本目录仅保存源表原始字段；FCF、净有息负债、估值等计算指标由下游脚本独立计算并另行保存

## 文件与字段

### statements_income
- 路径：`statements/<year|latest>/income.json.gz`
- 主键：code, report_date
  - `TOTAL_OPERATE_INCOME`：营业总收入（元）
  - `OPERATE_INCOME`：营业收入（元）
  - `OPERATE_COST`：营业成本（元）
  - `TOTAL_OPERATE_COST`：营业总成本（元）
  - `OPERATE_TAX_ADD`：税金及附加（元）
  - `RESEARCH_EXPENSE`：研发费用（元）
  - `SALE_EXPENSE`：销售费用（元）
  - `MANAGE_EXPENSE`：管理费用（元）
  - `FINANCE_EXPENSE`：财务费用（元）
  - `FE_INTEREST_EXPENSE`：财务费用-利息费用（元）
  - `FE_INTEREST_INCOME`：财务费用-利息收入（元）
  - `INVEST_INCOME`：投资收益（元）
  - `FAIRVALUE_CHANGE_INCOME`：公允价值变动收益（元）
  - `ASSET_IMPAIRMENT_LOSS`：资产减值损失（元，损失为正/收益为负，按源表符号）
  - `CREDIT_IMPAIRMENT_LOSS`：信用减值损失（元，按源表符号）
  - `OTHER_INCOME`：其他收益（元）
  - `OPERATE_PROFIT`：营业利润（元）
  - `NONBUSINESS_INCOME`：营业外收入（元）
  - `NONBUSINESS_EXPENSE`：营业外支出（元）
  - `TOTAL_PROFIT`：利润总额（元）
  - `INCOME_TAX`：所得税费用（元）
  - `NETPROFIT`：净利润（元）
  - `PARENT_NETPROFIT`：归属于母公司股东的净利润（元）
  - `MINORITY_INTEREST`：少数股东损益（元）
  - `DEDUCT_PARENT_NETPROFIT`：扣除非经常性损益后的归母净利润（元）
  - `BASIC_EPS`：基本每股收益（元/股）
  - `DILUTED_EPS`：稀释每股收益（元/股）
  - `OPINION_TYPE`：审计意见类型（源表原始值；银行等特殊主体可能为空）

### statements_balance
- 路径：`statements/<year|latest>/balance.json.gz`
- 主键：code, report_date
  - `TOTAL_ASSETS`：资产总计（元）
  - `TOTAL_LIABILITIES`：负债合计（元）
  - `TOTAL_EQUITY`：所有者权益合计（元）
  - `TOTAL_PARENT_EQUITY`：归属于母公司所有者权益（元）
  - `MINORITY_EQUITY`：少数股东权益（元）
  - `SHARE_CAPITAL`：股本（元）
  - `CAPITAL_RESERVE`：资本公积（元）
  - `SURPLUS_RESERVE`：盈余公积（元）
  - `UNASSIGN_RPOFIT`：未分配利润（元，源表字段名 UNASSIGN_RPOFIT）
  - `TREASURY_SHARES`：库存股（元）
  - `MONETARYFUNDS`：货币资金（元）
  - `TRADE_FINASSET`：交易性金融资产（元）
  - `NOTE_RECE`：应收票据（元）
  - `ACCOUNTS_RECE`：应收账款（元）
  - `NOTE_ACCOUNTS_RECE`：应收票据及应收账款（元）
  - `PREPAYMENT`：预付款项（元）
  - `OTHER_RECE`：其他应收款（元）
  - `INVENTORY`：存货（元）
  - `CONTRACT_ASSET`：合同资产（元）
  - `TOTAL_CURRENT_ASSETS`：流动资产合计（元）
  - `LONG_EQUITY_INVEST`：长期股权投资（元）
  - `FIXED_ASSET`：固定资产（元）
  - `CIP`：在建工程（元）
  - `INTANGIBLE_ASSET`：无形资产（元）
  - `GOODWILL`：商誉（元）
  - `USERIGHT_ASSET`：使用权资产（元）
  - `DEFER_TAX_ASSET`：递延所得税资产（元）
  - `TOTAL_NONCURRENT_ASSETS`：非流动资产合计（元）
  - `SHORT_LOAN`：短期借款（元）
  - `NOTE_PAYABLE`：应付票据（元）
  - `ACCOUNTS_PAYABLE`：应付账款（元）
  - `CONTRACT_LIAB`：合同负债（元）
  - `ADVANCE_RECEIVABLES`：预收款项（元）
  - `STAFF_SALARY_PAYABLE`：应付职工薪酬（元）
  - `TAX_PAYABLE`：应交税费（元）
  - `OTHER_PAYABLE`：其他应付款（元）
  - `TOTAL_CURRENT_LIAB`：流动负债合计（元）
  - `LONG_LOAN`：长期借款（元）
  - `BOND_PAYABLE`：应付债券（元）
  - `LEASE_LIAB`：租赁负债（元）
  - `LONG_PAYABLE`：长期应付款（元）
  - `DEFER_INCOME`：递延收益（元）
  - `DEFER_TAX_LIAB`：递延所得税负债（元）
  - `TOTAL_NONCURRENT_LIAB`：非流动负债合计（元）
  - `ACCEPT_DEPOSIT_INTERBANK`：吸收存款及同业存放（元，银行专用）
  - `LOAN_ADVANCE`：发放贷款及垫款（元，银行专用）
  - `BORROW_FUND`：拆入资金（元，银行/券商专用）
  - `LEND_FUND`：拆出资金（元）
  - `LOAN_PBC`：向中央银行借款（元，银行专用）
  - `TRADE_FINASSET_NOTFVTPL`：以摊余成本计量的金融资产（元）
  - `TRADE_FINLIAB_NOTFVTPL`：以摊余成本计量的金融负债（元）
  - `OPINION_TYPE`：审计意见类型（源表原始值）
  - `LISTING_STATE`：上市状态（源表原始值）

### statements_cashflow
- 路径：`statements/<year|latest>/cashflow.json.gz`
- 主键：code, report_date
  - `NETCASH_OPERATE`：经营活动产生的现金流量净额（元）
  - `CONSTRUCT_LONG_ASSET`：购建固定资产、无形资产和其他长期资产支付的现金（元，资本开支口径）
  - `INVEST_PAY_CASH`：投资支付的现金（元）
  - `NETCASH_INVEST`：投资活动产生的现金流量净额（元）
  - `ACCEPT_INVEST_CASH`：吸收投资收到的现金（元）
  - `RECEIVE_LOAN_CASH`：取得借款收到的现金（元）
  - `ISSUE_BOND`：发行债券收到的现金（元）
  - `PAY_DEBT_CASH`：偿还债务支付的现金（元）
  - `ASSIGN_DIVIDEND_PORFIT`：分配股利、利润或偿付利息支付的现金（元，源表字段名 ASSIGN_DIVIDEND_PORFIT）
  - `NETCASH_FINANCE`：筹资活动产生的现金流量净额（元）
  - `END_CASH`：期末现金及现金等价物余额（元）
  - `END_CASH_EQUIVALENTS`：期末现金等价物余额（元，源表口径）
  - `FA_IR_DEPR`：固定资产折旧、油气资产折耗、生产性生物资产折旧（元）
  - `IA_AMORTIZE`：无形资产摊销（元）
  - `LPE_AMORTIZE`：长期待摊费用摊销（元）
  - `USERIGHT_ASSET_AMORTIZE`：使用权资产折旧（元）
  - `NETPROFIT`：净利润（元，间接法起点）
  - `ASSET_IMPAIRMENT`：资产减值准备（元）
  - `FA_SCRAP_LOSS`：固定资产报废损失（元）
  - `FAIRVALUE_CHANGE_LOSS`：公允价值变动损失（元）
  - `INVEST_LOSS`：投资损失（元）
  - `DEFER_TAX`：递延所得税（元）
  - `INVENTORY_REDUCE`：存货的减少（元，负数为增加）
  - `OPERATE_RECE_REDUCE`：经营性应收项目的减少（元）
  - `OPERATE_PAYABLE_ADD`：经营性应付项目的增加（元）
  - `OPINION_TYPE`：审计意见类型（源表原始值）

### dividends
- 路径：`corporate_actions/dividends/<year>.json.gz`
- 主键：code, report_date, plan_notice_date, ex_dividend_date
  - `pretax_bonus_rmb_per_10_shares`：税前每 10 股现金分红（元）
  - `bonus_it_ratio`：送转总比例（源表口径）
  - `bonus_ratio`：送股比例（源表口径）
  - `it_ratio`：转增比例（源表口径）
  - `progress`：方案进度（源表原文）
  - `plan_profile`：分红方案说明（源表原文）
  - `total_shares`：总股本（股）
  - `record_date`：股权登记日
  - `ex_dividend_date`：除权除息日

### buybacks
- 路径：`corporate_actions/buybacks.json.gz`
- 主键：code, repurchase_code
  - `progress`：回购进度（源表原文）
  - `start_date`：回购开始日
  - `end_date`：回购截止日
  - `finish_date`：完成日
  - `price_cap`：回购价格上限（元）
  - `price_lower`：回购价格下限（元）
  - `amount_limit`：回购金额上限（元）
  - `amount_lower`：回购金额下限（元）
  - `repurchased_shares`：已回购股份数量（股）
  - `repurchased_amount`：已回购金额（元）
  - `objective`：回购用途（源表原文）
  - `note`：是否完成注销需公告级核验，本表未推断

### equity_changes
- 路径：`corporate_actions/equity_changes/<year>.json.gz`
- 主键：code, end_date, reason_detail
  - `end_date`：变动截止日
  - `reason`：变动原因大类
  - `reason_detail`：变动原因说明
  - `total_shares`：总股本（股）
  - `total_a_shares`：A 股合计（股）
  - `limited_shares`：限售股（股）
  - `unlimited_shares`：流通股（股）
  - `total_shares_change`：总股本变动（股）
  - `notice_date`：公告日期
  - `listing_date`：上市日期

### equity_incentives
- 路径：`corporate_actions/equity_incentives/<year>.json.gz`
- 主键：code, announcement_id
  - `date`：公告日期
  - `title`：公告标题
  - `announcement_id`：公告 ID
  - `adjunct_url`：公告 PDF 路径
  - `note`：当前为公告标题级记录，尚未结构化授予数量/行权条件

### bank_metrics
- 路径：`bank_metrics.json.gz`
- 主键：code, report_date
  - `TOTALOPERATEREVE`：银行/金融专用指标（源表字段 TOTALOPERATEREVE，原始口径）
  - `PARENTNETPROFIT`：银行/金融专用指标（源表字段 PARENTNETPROFIT，原始口径）
  - `KCFJCXSYJLR`：银行/金融专用指标（源表字段 KCFJCXSYJLR，原始口径）
  - `ROEJQ`：银行/金融专用指标（源表字段 ROEJQ，原始口径）
  - `ROEKCJQ`：银行/金融专用指标（源表字段 ROEKCJQ，原始口径）
  - `XSMLL`：银行/金融专用指标（源表字段 XSMLL，原始口径）
  - `ZCFZL`：银行/金融专用指标（源表字段 ZCFZL，原始口径）
  - `TOTALDEPOSITS`：银行/金融专用指标（源表字段 TOTALDEPOSITS，原始口径）
  - `GROSSLOANS`：银行/金融专用指标（源表字段 GROSSLOANS，原始口径）
  - `LTDRR`：银行/金融专用指标（源表字段 LTDRR，原始口径）
  - `NEWCAPITALADER`：银行/金融专用指标（源表字段 NEWCAPITALADER，原始口径）
  - `HXYJBCZL`：银行/金融专用指标（源表字段 HXYJBCZL，原始口径）
  - `NONPERLOAN`：银行/金融专用指标（源表字段 NONPERLOAN，原始口径）
  - `BLDKBBL`：银行/金融专用指标（源表字段 BLDKBBL，原始口径）
  - `NZBJE`：银行/金融专用指标（源表字段 NZBJE，原始口径）
  - `TOTAL_ROI`：银行/金融专用指标（源表字段 TOTAL_ROI，原始口径）
  - `NET_ROI`：银行/金融专用指标（源表字段 NET_ROI，原始口径）
  - `EARNED_PREMIUM`：银行/金融专用指标（源表字段 EARNED_PREMIUM，原始口径）
  - `COMPENSATE_EXPENSE`：银行/金融专用指标（源表字段 COMPENSATE_EXPENSE，原始口径）
  - `SURRENDER_RATE_LIFE`：银行/金融专用指标（源表字段 SURRENDER_RATE_LIFE，原始口径）
  - `SOLVENCY_AR`：银行/金融专用指标（源表字段 SOLVENCY_AR，原始口径）
  - `JZB`：银行/金融专用指标（源表字段 JZB，原始口径）
  - `JZC`：银行/金融专用指标（源表字段 JZC，原始口径）
  - `JZBJZC`：银行/金融专用指标（源表字段 JZBJZC，原始口径）
  - `ZYGPGMJZC`：银行/金融专用指标（源表字段 ZYGPGMJZC，原始口径）
  - `ZYGDSYLZQJZB`：银行/金融专用指标（源表字段 ZYGDSYLZQJZB，原始口径）
  - `TOTAL_SHARE`：银行/金融专用指标（源表字段 TOTAL_SHARE，原始口径）
  - `TOTAL_ASSETS_PK`：银行/金融专用指标（源表字段 TOTAL_ASSETS_PK，原始口径）

## 计算口径（下游独立计算，不写入原始表）

- `free_cash_flow_simple`：自由现金流（简化口径） = NETCASH_OPERATE − CONSTRUCT_LONG_ASSET；不使用 0 填补缺失，任一字段缺失则结果 null。
- `net_debt`：净有息负债 = 有息负债 − 货币资金；有息负债可由 SHORT_LOAN + LONG_LOAN + BOND_PAYABLE + LEASE_LIAB + LONG_PAYABLE + SHORT_BOND_PAYABLE + NONCURRENT_LIAB_1YEAR（若源表存在）汇总，具体口径需在计算脚本中固定并版本化。
- `parent_equity`：归母净资产 = TOTAL_PARENT_EQUITY。
- `cash_dividend`：现金分红：dividends 中 pretax_bonus_rmb_per_10_shares 为税前每 10 股派息金额（元），需结合 total_shares 与方案进度使用。

## 缺失值政策

缺失值统一为 null；接口失败、无数据、未披露不区分原因时由 data_quality.json 和 manifest.known_gaps 说明；不得用 0 或估值替代。
