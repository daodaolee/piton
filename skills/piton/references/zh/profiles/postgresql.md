# PostgreSQL
最后核对：2026-12-07
官方来源：
- https://www.postgresql.org/docs/current/tutorial-arch.html
- https://www.postgresql.org/docs/current/tutorial-accessdb.html
- https://www.postgresql.org/docs/current/tutorial-table.html
- https://www.postgresql.org/docs/current/tutorial-populate.html
- https://www.postgresql.org/docs/current/tutorial-select.html
- https://www.postgresql.org/docs/current/sql-copy.html
- https://www.postgresql.org/docs/current/ddl-alter.html
- https://www.postgresql.org/docs/current/auth-pg-hba-conf.html
- https://www.postgresql.org/docs/current/ddl-priv.html
- https://www.postgresql.org/docs/current/sql-dropdatabase.html
- https://www.postgresql.org/docs/current/backup.html
- https://www.sqlite.org/whentouse.html

解决的用户问题 = 把数据集中保存在数据库中，供应用或人员查询和更新。例如把客户资料和订单集中保存，供销售查客户、客服查订单。
前置条件 = 有可连接的 PostgreSQL 服务、目标库和具备所需权限的身份，命令行验收使用 `psql`。
适合谁 = 多个应用或人员需要同时连接同一处数据，并分别获得所需权限的项目。
更省的做法 = 应用和数据在同一台机器、同时写入的人不多且数据量不足一 TB 时，先用 SQLite，省去维护数据库服务。只有一人维护少量订单，只需用表格软件打开和编辑时，一个 CSV 文件就够。
维护成本与风险 = 需要维护服务和定期备份，变更已有列的类型时要考虑旧值能否转换。
命中的风险类别 =
- 数据结构或迁移：已有表的列和约束变更会影响原有记录，新增约束时会检查现有数据。
- 依赖：应用读写依赖可连接的 PostgreSQL 服务。
- 权限与认证：连接规则决定如何验证身份，数据库角色的授权决定可读写哪些表。
- 不可逆操作：`DROP DATABASE` 会删除该数据库的数据目录和目录项，命令无法撤销。
验证方法 = 用 `psql` 连到可写的测试库，建一张新测试表，用 `INSERT` 写入 `ok`，再用 `SELECT` 读回 `ok`。
