## Context
现有能力主要位于：
- `quantify_stock.data`：股票池、单股日线拉取/标准化/缓存
- `quantify_stock.signals`：成交量规则与上下文特征
- `quantify_stock.screener`：批量运行与结果导出

本 change 新增的可视化界面仅作为“调用与展示层”，目标是让用户更容易使用与复盘，而不是把信号计算或数据契约写进 UI。

## Goals / Non-Goals
### Goals
- 提供本地 UI 入口：选择股票池与参数并触发运行，展示结果与复盘视图。
- 保持与现有后端一致的默认值、字段含义与导出约定，确保可复现性。
- 对长任务提供清晰状态（进行中/完成/失败），并在失败时输出可读错误信息。

### Non-Goals
- 不做前后端分离的复杂 Web 应用架构；优先单进程本地应用。
- 不增加新的数据源或额外的信号类别；重点在“交互与可视化”。

## Proposed Architecture
### UI Layer
- 框架选型：Streamlit
  - 理由：开发速度快，原生支持 pandas DataFrame 展示，适合数据密集型应用。
- 绘图增强：mplfinance
  - 理由：基于 matplotlib 但专门针对金融 K 线优化，能以极低成本绘制包含 OHLC、成交量、均线的专业图表。
  - 交互性：通过 Streamlit 的 `st.pyplot` 渲染静态图（MVP），后续可探索 `mplfinance` 的交互模式或切换到 `plotly`。

### Backend Integration
UI 层复用现有后端模块：
- 股票池：复用 `quantify_stock.data.universe`
- 数据读取/缓存：复用 `quantify_stock.data.daily_bars`
- 信号与上下文：复用 `quantify_stock.signals`
- 批量筛选与导出：复用 `quantify_stock.screener.run`

关键原则：
- UI 不直接实现信号规则；只负责参数收集、调用、展示与导出。
- UI 使用与脚本一致的参数对象或参数字典，并在导出元数据中记录关键参数。

## UX Flows
### Flow A: 运行筛选并浏览结果
1) 选择股票池来源（全 A / 自定义 symbols）
2) 选择日期区间与信号参数（提供默认值，并允许覆盖）
3) 点击运行：展示进度与状态；完成后展示结果表格
4) 在表格中进行基础交互（过滤或排序）

### Flow B: 单股复盘
1) 从表格选择一个 symbol
2) 展示该 symbol 的价格曲线与成交量柱
3) 对信号触发日做标记（至少覆盖核心成交量信号列）

### Flow C: 导出与复现
1) 用户点击导出并选择格式（CSV/Parquet）
2) 输出包含结果与元数据（参数、时间范围、生成时间等）
3) UI 提示导出路径与复现方式（使用同一套参数调用后端 API）

## Error Handling
- 数据拉取失败：UI 展示失败状态与错误摘要，并建议缩小范围或重试。
- 参数非法：UI 在开始运行前进行校验，并提示具体问题（例如 symbols 格式）。
- 部分数据缺失：UI 清晰提示“结果可能不完整”，并提供失败/跳过策略的说明入口（由后端语义决定）。

