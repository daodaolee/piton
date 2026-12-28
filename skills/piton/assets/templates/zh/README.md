# Piton 工作区说明（轻量模式与四杠杆快车道）

本目录保存项目的 Piton 规则、模板与任务记录（`status.md` 与 `tasks/`）。

## 轻量模式：四杠杆快车道

少写重复文档，把精力集中在最高信噪比的四个保护点：

1. **一行人工确认**：改动行为、权限或发布前先冻结范围（F7/F12）；绝不伪造或倒填事前批准。
2. **红绿反例测试 + 真实运行/浏览器实证**：先复现失败再修复，记录真实可重跑命令与关键输出（C4/F11），避免命令与声称验证脱节。
3. **独立上下文 / 跨模型对抗评审（最高 ROI 杠杆）**：用 `piton.py review-bundle` 锁定不可变版本标识，交由全新只读上下文挑错并逐项复核（F15/F16）。
4. **`--base` 变更触发门禁**：在 CI 或合并前运行 `piton.py check . --base origin/main`，只要实质代码路径改动而未在 `piton/status.md` 登记任务即显式失败，彻底杜绝 F7/F15/F16 静默跳过。

## 与 `openspec/` 等权威规格零双录

若仓库已有权威变更规格（如 `openspec/changes/<id>/spec.md` 或 ADR），**无需复制正文**。在 `piton/tasks/<编号>/specification.md` 使用 4 行薄指针即可满足 F7/C12/F15：

```text
材料版本 = v1
规格变更 = 增量
权威规格 = [变更规格](../../../openspec/changes/my-change/spec.md)
验收场景 = [变更场景](../../../openspec/changes/my-change/spec.md)
```

任务记录的 `主线目标` 直接链接该增量规格（或注明「无独立 PRD」），F21 会按轻量增量规格校验链接并跳过独立 PRD 编号噪声提示。

## 事后补审：如实记录事后豁免（绝不倒填）

若改动先实施后补审计，**严禁倒填**「已确认」。将确认文件的 `关口状态` 记为 `已事后豁免`，并填写 `事后补录与风险豁免`（缺失的前置关口、豁免日期、负责人确认人、`来源类型 = 人工答复`、可定位答复链接、原消息、豁免范围、残余风险与未倒填声明）。

## 常用命令

```sh
export PYTHONDONTWRITEBYTECODE=1
# 运行全部 4 支记录校验 + --base 变更门禁：
python3 -B "$PITON_SCRIPTS/piton.py" check . --base main
# 按档位新建任务并同步更新 piton/status.md：
python3 -B "$PITON_SCRIPTS/piton.py" new-task . --tier feature --title "简短标题"
# 生成纯净送审包与不可变改动版本标识：
python3 -B "$PITON_SCRIPTS/piton.py" review-bundle . --task 1
```
