# signal-screener Specification (Delta)

## ADDED Requirements
### Requirement: 可视化界面入口触发筛选且口径一致
系统 MUST 支持通过可视化界面触发与脚本/库函数一致口径的筛选运行，且运行参数与导出元数据遵循同一约定。

#### Scenario: UI 与脚本运行口径一致
- **WHEN** 用户在 UI 使用与脚本相同的股票池、日期区间与参数运行
- **THEN** UI 展示的结果在字段含义与默认口径上与脚本一致
- **AND** UI 导出的结果包含足以复现的元数据

