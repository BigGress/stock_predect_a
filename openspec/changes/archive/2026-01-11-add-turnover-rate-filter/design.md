# Technical Design: Add Turnover Rate Filter

## 1. Overview
本设计文档详细描述如何在现有架构中引入换手率数据并实现筛选功能。

## 2. Data Layer Changes
### Target File
`src/quantify_stock/data/daily_bars.py`

### Changes
1.  **Schema Definition**:
    *   在 `REQUIRED_COLUMNS` 中添加 `"turnover"`（换手率）。
    *   在 `COLUMN_MAPPING` 中添加映射：`"换手率": "turnover"`。
    *   字段单位约定：`turnover` 使用“百分数值”（例如 5.2 表示 5.2%），与用户需求“5%～15%”一致。

2.  **Validation**:
    *   在 `validate_daily_bars` 函数中，增加对 `turnover` 列的数据类型检查（Float）。

3.  **Normalization**:
    *   在 `normalize_akshare_data` 的数值转换中加入 `turnover`，确保其为可比较的数值类型。
    *   仍然维持“按 `REQUIRED_COLUMNS` 过滤列”的策略，这能保证 downstream schema 稳定。

4. **Cache Compatibility**:
    *   当历史缓存 parquet 不包含 `turnover` 时，读取缓存会触发校验失败并自动走“重新拉取并覆盖缓存”的路径，这是预期行为。

## 3. Screener Logic Changes
### Target File
`src/quantify_stock/screener/run.py`

### Changes
在 `run_screener` 主循环中，数据获取和信号计算之后，结果收集之前，插入过滤逻辑。

```python
# Insertion point after df_out is created (run.py around df_out = df[mask].copy())
if "turnover" in df_out.columns:
    df_out = df_out[df_out["turnover"].between(5.0, 15.0, inclusive="both")]
else:
    # 若数据源缺失 turnover，则该 symbol 在该日不应进入结果列表
    df_out = df_out.iloc[0:0]
```

**Missing Data Policy**: 当 `turnover` 缺失或为 NaN 时，该日记录不进入结果列表（与“必须处于 5%～15% 才能进入结果列表”一致）。

## 4. UI/Output Changes
*   输出的 DataFrame (CSV/Parquet) 将自动包含 `turnover` 列（因为它被加入到了 `REQUIRED_COLUMNS`）。
*   UI 展示层 (`app.py`) 如果是动态读取结果列，则无需修改即可展示。

## 5. Verification Plan
1.  **Unit Test**: 编写测试用例，mock 包含换手率的数据，验证 `daily_bars` 能正确解析。
2.  **Integration Test**: 运行 `run_screener`，检查输出结果中所有股票的换手率是否都在 5-15 范围内。
