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
系统 MUST 支持按一种或多种信号条件筛选结果，并支持按日期、成交量、涨跌幅等字段排序输出（字段集合可扩展）。

#### Scenario: 筛选最近一日出现倍量柱的股票
- **WHEN** 用户指定筛选条件为“最新交易日倍量柱=true”
- **THEN** 系统返回满足条件的股票列表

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

