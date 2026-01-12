# signal-screener Specification

## Purpose
TBD - created by archiving change add-volume-rule-analysis. Update Purpose after archive.
## Requirements
### Requirement: 批量计算成交量信号
系统 MUST 支持对股票池批量计算成交量规则信号，并允许指定日期区间与参数配置。

#### Scenario: 对股票池运行信号计算
- **WHEN** 用户提供股票池与日期区间
- **THEN** 系统对每个 symbol 计算信号并返回合并后的结构化结果

### Requirement: 可复现的结果导出
系统 MUST 支持将批量结果导出为结构化文件（至少 CSV 或 Parquet），并记录足以复现的元数据（如参数、数据时间范围、生成时间）。

#### Scenario: 导出筛选结果并包含元数据
- **WHEN** 用户请求导出筛选结果
- **THEN** 系统生成可读的结构化文件
- **AND** 导出内容包含参数与时间范围等元数据

### Requirement: 按信号筛选与排序
系统 MUST 支持按一种或多种信号条件（包括但不限于成交量信号、换手率范围）筛选结果，并支持按日期、成交量、涨跌幅等字段排序输出（字段集合可扩展）。

#### Scenario: 筛选最近一日出现倍量柱的股票
- **WHEN** 用户指定筛选条件为“最新交易日倍量柱=true”
- **THEN** 系统返回满足条件的股票列表

#### Scenario: 筛选换手率在特定范围内的股票
- **WHEN** 用户指定筛选条件为“5% <= turnover <= 15%”
- **THEN** 系统返回当日换手率在 [5, 15] 区间内的股票列表
- **AND** `turnover` 字段的单位为“百分数值”（例如 5.2 表示 5.2%）
- **AND** 当 `turnover` 缺失或不可解析为数值时，该日记录不进入结果列表

### Requirement: 单股复盘输出（可选）
系统 MUST 支持在用户显式启用时对单个 symbol 生成复盘输出（至少包含价格曲线与成交量柱，并对信号触发日做标记）。

#### Scenario: 生成单股复盘图
- **WHEN** 用户指定单个 symbol 并开启复盘输出
- **THEN** 系统生成包含价格与成交量的图表文件

### Requirement: 可视化界面入口触发筛选且口径一致
系统 MUST 支持通过可视化界面触发与脚本/库函数一致口径的筛选运行，且运行参数与导出元数据遵循同一约定。

#### Scenario: UI 与脚本运行口径一致
- **WHEN** 用户在 UI 使用与脚本相同的股票池、日期区间与参数运行
- **THEN** UI 展示的结果在字段含义与默认口径上与脚本一致
- **AND** UI 导出的结果包含足以复现的元数据

### Requirement: 看涨候选打分与上涨理由输出
系统 MUST 基于成交量规则信号与上下文标签，为每个交易日输出可复现的“看涨候选”打分字段与上涨理由字段，用于筛选接下来可能上涨的个股。

#### Scenario: 为每条记录生成得分与结构化理由
- **WHEN** 系统完成某 `symbol` 的成交量信号与上下文计算
- **THEN** 系统在输出中新增 `bullish_score` 字段
- **AND** 系统新增结构化理由字段（例如 `bullish_reason_codes`）用于机器筛选与测试
- **AND** 系统新增可读理由字段（例如 `bullish_reasons`）用于 UI 展示与导出

#### Scenario: 倍量柱在确认突破时获得更高得分
- **WHEN** 最新交易日满足 `double_vol=true`
- **AND** 同时满足 `double_breakout=true` 或 `double_ma_cross=true`
- **THEN** 系统为该日分配更高的 `bullish_score`
- **AND** `bullish_reason_codes` 包含 `DOUBLE_VOL_CONFIRMED`

#### Scenario: 梯量柱乏力确认产生风险提示并降低得分
- **WHEN** 最新交易日满足 `ladder_3=true`
- **AND** 同时满足 `ladder_exhausted=true`
- **THEN** 系统降低该日 `bullish_score`
- **AND** `bullish_reason_codes` 包含 `LADDER_EXHAUSTED_RISK`

### Requirement: 最新交易日 Top-N 看涨候选输出
系统 MUST 支持在最新交易日对股票池输出 Top-N 看涨候选（按 `bullish_score` 降序），并在导出元数据中记录足以复现的打分参数。

#### Scenario: 输出 Top-50 候选并记录参数
- **WHEN** 用户对股票池运行筛选并设置 `pick_top_n=50`
- **THEN** 系统输出最新交易日的 Top-50 候选列表（按 `bullish_score` 降序）
- **AND** 导出元数据包含打分权重与阈值参数（例如每条规则的权重、确认条件、窗口大小）

