# Proposal: Add Turnover Rate Filter

## Background
用户希望在股票筛选器中增加换手率过滤功能，具体要求是能够筛选出当日换手率在 5% 到 15% 之间的股票。换手率（Turnover Rate）是反映股票流通性强弱的指标之一。

## Goal
1.  **数据层**：确保日线数据包含换手率字段（`turnover`）。
2.  **筛选层**：支持按换手率范围（如 5% <= turnover <= 15%）进行过滤。

## Scope
- **Spec Changes**:
    - `market-data`: 标准化数据 Schema 中增加 `turnover` 字段。
    - `signal-screener`: 筛选逻辑中增加换手率条件。

- **Code Changes**:
    - 数据获取/处理模块：从数据源获取换手率或计算换手率，并存入标准化数据结构。
    - 筛选器模块：实现换手率过滤逻辑。

## Risks
- 若数据源未直接提供换手率，需额外获取“流通股本”进行计算，可能增加数据依赖。
