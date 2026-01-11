## Context
本设计将成交量形态从“口径描述”落地为可计算规则，并围绕 A 股日线数据做批量扫描与复盘输出。目标是：
- 可复现：同一版本代码 + 同一份缓存数据，得到一致结果
- 可参数化：阈值、窗口期、趋势判定口径均可配置
- 可扩展：未来可叠加价格形态、均线系统、回测等能力

## Goals / Non-Goals
### Goals
- 提供统一的日线输入数据结构（包含日期、OHLC、成交量、必要的复权价格字段）
- 为 6 类成交量规则提供严格、可测试的计算定义
- 支持对股票池批量计算信号，并生成结构化输出（用于研究/回测/复盘）

### Non-Goals
- 不构建完整回测系统（撮合、仓位、滑点、组合层等）
- 不引入数据库或服务化架构，优先本地文件缓存（Parquet/CSV）

## Proposed Architecture
### Modules (planned)
- `quantify_stock.data`
  - `akshare_client.py`: AkShare I/O，限流/重试/异常包装
  - `daily_bars.py`: 拉取单股日线、字段标准化、缓存读写
  - `universe.py`: 股票池（全 A / 指定板块 / 自定义列表）
- `quantify_stock.signals`
  - `volume_rules.py`: 6 类成交量规则的纯函数实现
  - `context.py`: 趋势、位置（低位/高位）、突破等上下文特征
- `quantify_stock.screener`
  - `run.py`: 批量运行、并行策略（可选）、输出落盘
  - `report.py`: 结果汇总与可选图表输出（matplotlib）

### Data Contracts
统一使用 pandas DataFrame，推荐最小列集合：
- `date` (datetime64[ns], tz-naive; 表示交易日)
- `open`, `high`, `low`, `close` (float64)
- `volume` (float64 或 int64；单位遵循数据源)
- 可选：`close_qfq`（前复权收盘，用于趋势/位置；若缺省则用 `close`）
- 可选：`high_limit`, `low_limit`（涨跌停价，用于识别一字板干扰）

排序与唯一性：
- 必须按 `date` 升序
- 每日最多一条记录（重复需去重或报错）

### Edge Case Handling: A-Share Specifics
**涨跌停（Limit Up/Down）对成交量的干扰**：
- **一字涨停/跌停**：成交量通常极小（缩量/低量），但这并非市场情绪的自然冷却，而是流动性枯竭或极度一致预期。
- **策略**：
  - 在计算“低量柱”、“缩量柱”时，应提供选项排除“一字板”日期（即 `high == low == close` 且达到涨跌停幅度）。
  - 在输出中标记 `is_limit_up` / `is_limit_down`，由筛选层决定是否过滤。

## Signal Definitions (Default Parameters)
以下定义以交易日序列 t 为索引（t 为当前日，t-1 为前一交易日）。

### Shared Helpers
- `ma(close, n)`: n 日简单均线（SMA）
- `avg_volume(n)`: 前 n 日成交量均值（不含当天）
- `position_rank(window)`: 过去 window 日收盘价分位（0~1）

趋势与位置的默认口径（可配置）：
- 上升趋势：`close_qfq[t] > ma(close_qfq, 20)[t]` 且 `ma20[t] >= ma20[t-1]`
- 下降趋势：`close_qfq[t] < ma(close_qfq, 20)[t]` 且 `ma20[t] <= ma20[t-1]`
- 低位：`position_rank(window=120)[t] <= 0.3`
- 高位：`position_rank(window=120)[t] >= 0.7`

### 1) 缩量柱（反弹前信号）
核心量能形态（默认 3 日）：
- 条件：`volume[t] < volume[t-1] < volume[t-2]`

上下文标签（不强制，但作为筛选字段输出）：
- 下跌缩量：同时满足下降趋势
- 上涨回调缩量（洗盘）：过去 5 日存在上升趋势，且回调日 `close_qfq[t] < close_qfq[t-1]`，并且 `close_qfq[t] >= ma(close_qfq, 20)[t]`（未破关键均线）

### 2) 梯量柱（上涨乏力信号）
核心量能形态（默认 3 日）：
- 条件：`volume[t] > volume[t-1] > volume[t-2]`

乏力确认（默认 lookback=8，可配置）：
- 条件：`close_qfq[t] <= max(close_qfq[t-1 ... t-lookback])`
解释：量能放大但收盘未创新高，可能透支买入。

### 3) 高量柱（市场活跃信号）
定义（默认 3 日均量，阈值 1.5，可配置）：
- 条件：`volume[t] >= high_volume_multiplier * mean(volume[t-1], volume[t-2], volume[t-3])`

位置标签（输出字段）：
- 低位高量：同时满足低位
- 高位高量：同时满足高位

### 4) 低量柱（市场沉没信号）
定义（默认窗口 5 日，可配置）：
- 条件：`volume[t] == min(volume[t-window+1 ... t])` 且 `window >= 5`

说明：该定义保证“至少 5 天内的最小量柱”可检测；可在筛选层同时输出 `window=10/20` 的扩展版本。

### 5) 倍量柱（资金进攻信号）
定义（默认阈值 1.9，可配置；即比前一日高出 90%）：
- 条件：`volume[t] >= double_volume_multiplier * volume[t-1]`

突破确认（可选输出字段，默认禁用强制）：
- 压力位突破：`close_qfq[t] > max(high[t-1 ... t-N])`（默认 N=20）
- 均线突破：`close_qfq[t]` 从下向上穿越 `ma(close_qfq, 20)`

### 6) 平量柱（变盘前兆）
定义（默认容忍度 5%，连续 k 天；k 默认 3，可配置）：
- 对窗口 `W = {t-k+1 ... t}`：
  - 条件：`max(volume[W]) / min(volume[W]) - 1 <= flat_volume_tolerance`

变盘方向提示（输出标签，非强制结论）：
- 上涨途中的平量：若上升趋势且连续平量达到 k 天，标记为“上行衰竭风险”
- 下跌途中的平量：若下降趋势且连续平量达到 k 天，标记为“下行衰竭/反弹风险”

## Output Schema
对每个 symbol-date 输出一行，至少包含：
- `symbol`, `date`
- `close`, `volume`（及可选 `close_qfq`）
- 六类信号布尔列：`shrink_3`, `ladder_3`, `high_vol_3`, `low_vol_5`, `double_vol`, `flat_vol_3`
- 上下文字段：`trend_state`（up/down/flat/unknown）, `position_state`（low/mid/high/unknown）
- 可选确认字段：`ladder_exhausted`, `double_breakout`, `double_ma_cross`

## Validation Strategy (planned)
- 单元测试：使用小型合成序列验证每条规则的边界条件与参数化行为
- 集成测试：对 1~2 个固定 symbol 的离线样例（本地缓存）做端到端运行验证（避免网络不稳定）

## Trade-offs
- 先用纯 pandas 实现，保证可读性与可测性；后续如遇性能瓶颈，再引入并行或增量缓存。
- 位置/趋势口径存在主观性：设计为“信号 + 标签”分离，避免把不可验证的经验结论写死为强制条件。
