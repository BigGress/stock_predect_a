# Technical Design: Volume-Based Bullish Picks

## Context
现有系统已经实现：
- 日线数据拉取与标准化（含 `volume`，并可选 `turnover`、`close_qfq`）
- 成交量规则信号计算（6 类）
- 趋势/位置/确认上下文（`trend_state`、`position_state`、`double_breakout`、`double_ma_cross`、`ladder_exhausted`）
- 批量筛选导出与 UI 浏览

本设计将基于现有字段，新增“看涨候选评分 + 理由生成”，并保持可复现、可测试、可配置。

## Goals / Non-Goals
- Goals:
  - 在不引入网络 I/O 的情况下，为每个交易日生成 `bullish_score` 与 `bullish_reasons`
  - 可配置默认参数（阈值、权重、lookback、Top-N）
  - 输出理由可测试：同样输入数据与参数应产生同样 reasons
- Non-Goals:
  - 不做预测建模（不引入 ML/统计学习）
  - 不直接生成交易信号（买/卖指令），只生成候选与解释

## Data Contract
输入为单个 symbol 的日线 DataFrame（按 `date` 升序），至少包含：
- `date, open, high, low, close, volume`
- 可选：`close_qfq`（用于趋势/位置）、`turnover`

在运行看涨候选前，DataFrame MUST 已包含：
- 成交量规则信号（如 `shrink_3, ladder_3, high_vol_3, low_vol_5, double_vol, flat_vol_3`）
- 上下文字段（`trend_state, position_state, ladder_exhausted, double_breakout, double_ma_cross`）

## Decision: Scoring Model (Rule-to-Score)
设计采用“可解释加权打分”，每条规则触发时贡献正/负分，并将上下文作为加权系数或条件门槛。

### 1) 正向（看涨）贡献
- 倍量柱（double_vol）
  - 若 `double_breakout` 或 `double_ma_cross` 为真：强看涨（突破/站上均线确认）
  - 否则：中等看涨（资金进攻，但缺确认）
- 缩量柱（shrink_3）
  - 若 `trend_state=up`：看涨（上涨途中的缩量回调，视为洗盘）
  - 若 `trend_state=down` 且 `position_state=low`：看涨（下跌末端缩量，抛压衰竭）
- 低量柱（low_vol_{window}）
  - 若 `position_state=low`：看涨（市场沉没，风险相对更小，变盘概率上升）
- 高量柱（high_vol_3）
  - 若 `position_state=low`：看涨（可能吸筹/换手完成后的启动前兆）

### 2) 负向（风险/看跌）贡献
- 梯量柱（ladder_3）
  - 若同时满足 `ladder_exhausted`：显著扣分（放量不创新高，上涨乏力）
  - 否则：轻度扣分（避免“透支买入”的假强）
- 平量柱（flat_vol_{window}）
  - 若 `trend_state=up`：扣分（上涨末端多空平衡，易掉头）
  - 若 `trend_state=down`：加分（下跌末端多空平衡，易反弹）
- 高位放量风险
  - 若 `high_vol_3` 且 `position_state=high`：扣分（可能拉高出货）

### 3) 默认参数（可配置）
建议默认参数（可在 `run_screener` 与 UI 中暴露）：
- `pick_top_n = 50`
- `score_weights`（示例）：
  - `double_vol_confirmed = +5`
  - `double_vol_unconfirmed = +3`
  - `shrink_uptrend = +2`
  - `shrink_downtrend_lowpos = +2`
  - `low_vol_lowpos = +2`
  - `high_vol_lowpos = +2`
  - `ladder_exhausted = -4`
  - `ladder_only = -1`
  - `flat_downtrend = +1`
  - `flat_uptrend = -2`
  - `high_vol_highpos = -3`

输出应包含 `bullish_score`（浮点/整数均可，但应稳定）与 `bullish_level`（例如 strong/medium/weak/none，可选）。

## Decision: Reason Representation (Structured + Rendered)
理由需要既可用于 UI 文本展示，也可用于测试/筛选，因此采用“两层表示”：

1) `bullish_reason_codes`: 结构化代码数组（或以 `;` 连接的字符串），例如：
- `DOUBLE_VOL_CONFIRMED`
- `SHRINK_PULLBACK`
- `LOW_VOL_BOTTOMING`
- `HIGH_VOL_ACCUMULATION`
- `LADDER_EXHAUSTED_RISK`
- `HIGH_VOL_DISTRIBUTION_RISK`

2) `bullish_reasons`: 可读中文理由（稳定模板渲染），例如：
- “倍量柱且突破近 N 日高点/站上 MA20，资金进攻更可信”
- “上涨趋势中缩量回调，可能是洗盘，等待反弹”
- “低位出现高量柱，可能是吸筹换手，后续有望启动”

同时输出 `risk_flags`（可选）：用于明确风险类信息（例如 `RISK_HIGH_POS_HIGH_VOL`）。

## Integration Points
- 新增模块：`src/quantify_stock/screener/bullish_picks.py`（或同级命名），提供纯函数：
  - `add_bullish_picks_fields(df, params) -> df`
  - `select_latest_top_picks(all_results_df, top_n, ...) -> df`
- 在 `run_screener` 中，在 `calculate_volume_signals` 与 `calculate_context` 之后调用上述函数，为输出追加字段。
- UI：
  - 结果表格增加默认排序：最新交易日按 `bullish_score` 降序
  - 单股复盘页展示触发理由与风险提示（与导出口径一致）

## Verification Plan
- 单测：给定一组可控的成交量序列与上下文字段，断言 `bullish_score` 与 `bullish_reason_codes` 确定且可复现。
- 集成测试：对 2-3 个 symbol 的模拟数据跑完整 pipeline，确认导出字段包含新增列，且 Top-N 选择逻辑正确。

