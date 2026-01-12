# visual-ui Specification

## Purpose
TBD - created by archiving change add-visual-ui. Update Purpose after archive.
## Requirements
### Requirement: 本地可视化界面启动与访问
系统 MUST 提供可在本机启动的可视化界面入口，并在 localhost 上提供交互式页面用于运行筛选与浏览结果。

#### Scenario: 启动后可访问主页
- **WHEN** 用户以仓库提供的方式启动 UI
- **THEN** 用户可在本机浏览器访问 UI 主页
- **AND** 主页展示股票池选择、日期区间、参数配置与运行入口等核心控件

### Requirement: 股票池与参数配置
系统 MUST 允许用户在 UI 中选择股票池来源（至少支持“全 A/自定义列表”）并配置日期区间与信号参数（有默认值）。

#### Scenario: 使用自定义股票列表运行
- **WHEN** 用户在 UI 输入一组 symbols 并选择日期区间
- **THEN** UI 使用规范化后的 symbols 发起运行
- **AND** 若 symbols 非法则 UI 给出明确错误提示且不开始运行

### Requirement: 运行状态与失败语义
系统 MUST 在 UI 中展示运行状态（进行中/完成/失败），并在失败时给出可读的错误信息。

#### Scenario: 数据源失败时显示失败并提示重试
- **WHEN** 运行过程中发生数据拉取失败或不可恢复错误
- **THEN** UI 标记本次运行为失败
- **AND** UI 显示错误摘要与建议动作（例如重试或缩小范围）

### Requirement: 结果表格浏览
系统 MUST 在 UI 中以结构化表格展示筛选结果，并支持至少一种常用交互（过滤或排序）。

#### Scenario: 按信号字段过滤或排序
- **WHEN** 运行完成并产生结果表格
- **THEN** 用户可按某个信号字段对结果进行过滤或排序
- **AND** 表格展示字段与后端导出字段保持一致口径

### Requirement: 单股复盘可视化
系统 MUST 支持在 UI 中对选中的单个 symbol 展示复盘视图，包含 K 线（OHLC）、成交量柱、常用均线（至少 MA20），并对信号触发日做可视化标记。

#### Scenario: 点击某 symbol 展示包含均线与信号的复盘图
- **WHEN** 用户在结果表格中选择某个 symbol
- **THEN** UI 展示该 symbol 的 K 线图、成交量图与均线
- **AND** UI 对信号触发的交易日做可视化标记

### Requirement: 导出与可复现元数据
系统 MUST 允许用户从 UI 导出本次运行结果（至少 CSV 或 Parquet）并包含足以复现的元数据（参数、时间范围、生成时间）。

#### Scenario: 导出文件包含元数据
- **WHEN** 用户在 UI 点击导出
- **THEN** 系统生成结构化结果文件
- **AND** 导出内容包含参数与时间范围等元数据

### Requirement: 看涨候选列表与上涨理由展示
系统 MUST 在 UI 中提供“看涨候选”浏览方式，展示最新交易日的候选列表、看涨得分与上涨理由，并保持与后端导出口径一致。

#### Scenario: 结果表格显示得分与理由并支持按得分排序
- **WHEN** 用户在 UI 运行筛选并得到结果表格
- **THEN** UI 表格包含 `bullish_score` 与 `bullish_reasons`（或等价字段）
- **AND** 用户可按 `bullish_score` 对结果排序查看 Top 候选

#### Scenario: 单股复盘页展示触发的规则与风险提示
- **WHEN** 用户在 UI 选择某个 symbol 进入复盘视图
- **THEN** UI 展示该 symbol 最新交易日的上涨理由与理由代码（或等价信息）
- **AND** 若存在风险类理由（例如高位放量、梯量乏力），UI 明确展示风险提示

