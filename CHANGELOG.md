# Changelog

## 2026-04-10

### Added

- 为 benchmark framework 补充独立变更记录，便于追踪协议演进。
- 收紧 `valid / hidden / regression` 的说明，明确 `hidden` 仅对验证流程可用，不对 candidate 直接暴露。
- 统一 `outputs/{experiment_id}/` 的多实验并存约定。

### Changed

- 将 `source-pattern-catalog.md` 中的真实项目名替换为匿名 source label，避免在 benchmark 文档中泄露仓库关键信息。
- 将 `input-contract.md` 中的证据路径替换为匿名示意路径。
- 补齐 `benchmark-protocol.md` 的 `expected_output_type` 枚举，覆盖全部任务族。
- 对齐 `scorecard.sample.json` 与 `whole-work.sample.json` 的正式输出形态，补上 `evidence_policy`，并将作品级字段提升到顶层。
- 扩展 `benchmark_scores.py` 的校验与汇总口径，加入 `hard_fail` 和 `verdict` 校验，以及 `conditional_rate`、`fail_rate` 汇总字段。

### Fixed

- 修正少量示例字段与正式 schema 的不一致。
- 清理了仍会反推出当前仓库项目名或路径的文档引用。

## 说明

- 这里只记录影响 benchmark 协议、输入输出契约、验证逻辑、示例结构和安全边界的变更。
- 创作内容本身不进入这个 changelog。
