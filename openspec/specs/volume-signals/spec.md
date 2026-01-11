# volume-signals Specification

## Purpose
TBD - created by archiving change add-volume-rule-analysis. Update Purpose after archive.
## Requirements
### Requirement: 成交量规则信号计算接口
系统 MUST 提供纯函数接口，将单个 `symbol` 的日线 DataFrame 转换为包含成交量规则信号列的 DataFrame，且不引入网络或文件 I/O 副作用。

#### Scenario: 计算信号并保持行数不变
- **WHEN** 输入为按 `date` 升序的日线 DataFrame
- **THEN** 输出 DataFrame 行数与输入一致
- **AND** 输出新增信号列（布尔或可空布尔）

### Requirement: 缩量柱（连续三天递减）
系统 MUST 在满足 `volume[t] < volume[t-1] < volume[t-2]` 时标记缩量柱信号（默认 3 日，可参数化）。

#### Scenario: 三连降成交量触发缩量柱
- **WHEN** 最近三天成交量依次递减
- **THEN** 当天被标记为缩量柱信号

#### Scenario: 数据不足不触发信号
- **WHEN** 序列不足 3 个交易日
- **THEN** 系统不标记缩量柱信号（或返回空值表示不可计算）

### Requirement: 梯量柱（连续三天递增）
系统 MUST 在满足 `volume[t] > volume[t-1] > volume[t-2]` 时标记梯量柱信号（默认 3 日，可参数化）。

#### Scenario: 三连增成交量触发梯量柱
- **WHEN** 最近三天成交量依次递增
- **THEN** 当天被标记为梯量柱信号

### Requirement: 梯量柱乏力确认（放量不创新高）
系统 MUST 支持在梯量柱基础上输出“乏力确认”标签：当日收盘价未创新高（默认 lookback=8，可参数化）。

#### Scenario: 梯量柱当日收盘不创新高标记乏力
- **WHEN** 当天为梯量柱
- **AND** 当日 `close` 小于等于过去 lookback 日（不含当日）的最大收盘价
- **THEN** 系统标记梯量柱乏力确认

### Requirement: 高量柱（高于前三日均量50%）
系统 MUST 在满足 `volume[t] >= 1.5 * mean(volume[t-1], volume[t-2], volume[t-3])` 时标记高量柱信号（阈值与窗口可参数化）。

#### Scenario: 成交量大于前三日均量1.5倍触发高量柱
- **WHEN** 当天成交量大于等于前三日均量的 1.5 倍
- **THEN** 系统标记高量柱信号

### Requirement: 低量柱（至少五日窗口内最小量）
系统 MUST 在指定窗口内识别低量柱：当日成交量等于该窗口内最小成交量（默认窗口=5，可参数化且不小于5）。

#### Scenario: 5日窗口内最小成交量触发低量柱
- **WHEN** 当天成交量等于最近 5 个交易日内的最小成交量
- **THEN** 系统标记低量柱信号

### Requirement: 倍量柱（较前一日放量90%+）
系统 MUST 在满足 `volume[t] >= 1.9 * volume[t-1]` 时标记倍量柱信号（阈值可参数化，允许 2.0 或更高）。

#### Scenario: 成交量较前一日放量90%触发倍量柱
- **WHEN** 当天成交量大于等于前一日成交量的 1.9 倍
- **THEN** 系统标记倍量柱信号

### Requirement: 平量柱（连续多日成交量差异≤5%）
系统 MUST 识别连续 k 日平量柱：在窗口 `W` 内满足 `max(volume[W]) / min(volume[W]) - 1 <= 0.05`（k 与容忍度可参数化）。

#### Scenario: 连续3日成交量差异不超过5%
- **WHEN** 最近 3 日成交量最大最小之比的偏离不超过 5%
- **THEN** 系统标记平量柱信号

### Requirement: 趋势与位置上下文标签
系统 MUST 生成可用于解释信号的上下文标签（至少包含趋势 up/down/unknown 与位置 low/mid/high/unknown），且这些标签的计算口径 MUST 可配置。

#### Scenario: 在输出中包含趋势与位置字段
- **WHEN** 系统完成成交量信号计算
- **THEN** 输出包含 `trend_state` 与 `position_state` 字段

### Requirement: 涨跌停干扰处理
系统 MUST 能够识别并标记一字涨跌停（Open=High=Low=Close 且触及涨跌停价）对成交量信号的潜在干扰。在计算低量柱或缩量柱时，SHOULD 提供选项排除一字板交易日。

#### Scenario: 一字涨停不被误判为常规低量柱
- **WHEN** 当日为一字涨停且成交量极小（满足低量条件）
- **THEN** 系统标记该日为低量柱，BUT 同时标记 `is_limit_up` 为真
- **OR**（若配置排除）系统不标记该日为低量柱

