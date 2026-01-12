## ADDED Requirements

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

