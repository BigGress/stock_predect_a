## MODIFIED Requirements

### Requirement: 单股日线数据拉取与标准化
系统 MUST 能够按 `symbol` 与日期区间拉取日线数据，并标准化为统一 schema，至少包含 `date, open, high, low, close, volume, turnover`。

#### Scenario: 拉取单股日线并标准化字段
- **WHEN** 用户指定 `symbol` 与 `start_date/end_date`
- **THEN** 系统返回按 `date` 升序排列的 DataFrame
- **AND** 每个交易日最多一条记录
- **AND** 字段名与类型符合约定 schema（包含 `turnover`）
- **AND** `turnover` MUST 为可比较的数值类型（float/number），单位为“百分数值”（例如 5.2 表示 5.2%）
