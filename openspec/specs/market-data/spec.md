# market-data Specification

## Purpose
TBD - created by archiving change add-volume-rule-analysis. Update Purpose after archive.
## Requirements
### Requirement: A股股票池获取
系统 MUST 能够获取用于研究的 A 股股票池（至少支持“全 A”与“用户自定义列表”两种来源），并输出稳定的 `symbol` 列表。

#### Scenario: 获取全A股票池
- **WHEN** 用户请求全 A 股票池
- **THEN** 系统返回去重后的 `symbol` 列表
- **AND** 列表中每个 `symbol` 满足统一格式（例如 6 位数字字符串）

#### Scenario: 使用自定义股票列表
- **WHEN** 用户提供一组 `symbol`
- **THEN** 系统返回规范化后的 `symbol` 列表
- **AND** 对无法识别或格式非法的 symbol 提供明确错误

### Requirement: 单股日线数据拉取与标准化
系统 MUST 能够按 `symbol` 与日期区间拉取日线数据，并标准化为统一 schema，至少包含 `date, open, high, low, close, volume, turnover`。

#### Scenario: 拉取单股日线并标准化字段
- **WHEN** 用户指定 `symbol` 与 `start_date/end_date`
- **THEN** 系统返回按 `date` 升序排列的 DataFrame
- **AND** 每个交易日最多一条记录
- **AND** 字段名与类型符合约定 schema（包含 `turnover`）
- **AND** `turnover` MUST 为可比较的数值类型（float/number），单位为“百分数值”（例如 5.2 表示 5.2%）

### Requirement: 本地缓存与可复现读取
系统 MUST 支持将标准化后的单股日线数据持久化到本地缓存（优先 Parquet），并能够在不访问网络的情况下再次读取相同数据集用于复现分析结果。

#### Scenario: 写入并命中本地缓存
- **WHEN** 系统已缓存某 `symbol` 的日线数据
- **AND** 用户再次请求相同 `symbol` 与日期范围
- **THEN** 系统优先从本地缓存读取并返回数据

### Requirement: 复权价格的使用约定
系统 MUST 明确区分“成交量”和“价格复权”的口径：成交量不复权；用于趋势/位置等上下文判断的价格字段 SHOULD 支持使用前复权（若可获得）。

#### Scenario: 使用前复权价格进行趋势判断
- **WHEN** 数据源提供前复权收盘价
- **THEN** 系统在趋势/位置计算中优先使用前复权收盘价字段
- **AND** 若前复权字段缺失则回退到未复权 `close`

