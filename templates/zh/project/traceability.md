> 存为 harness/traceability.md。矩阵两端链接须带对应编号锚点；无法直接挂编号锚点的源码、测试或表格场景，先在下方「产物索引」建立带编号条目并附真实文件链接。

## 编号追溯矩阵

| 产物编号 | 上游编号 | 下游位置 | 上游位置 |
| --- | --- | --- | --- |
| R1 | P1 | [R1](prd.md#R1) | [P1](prd.md#P1) |
| S1 | R1 | [S1](traceability.md#S1) | [R1](prd.md#R1) |
| IMP1 | R1 | [IMP1](traceability.md#IMP1) | [R1](prd.md#R1) |
| TS1 | S1 | [TS1](traceability.md#TS1) | [S1](traceability.md#S1) |

## 产物索引

- S1 <行为场景说明>，见[行为场景](tasks/2/scenarios.md) <a id="S1"></a>
- IMP1 <实现入口说明>，见[实现文件](<相对路径>) <a id="IMP1"></a>
- TS1 <测试入口说明>，见[测试文件](<相对路径>) <a id="TS1"></a>

孤儿项 = 无
