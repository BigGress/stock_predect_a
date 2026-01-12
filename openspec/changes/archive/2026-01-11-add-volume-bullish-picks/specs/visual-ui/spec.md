## ADDED Requirements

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

