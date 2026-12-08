# MySQL
最后核对：2026-12-07
官方来源：
- https://dev.mysql.com/doc/refman/9.7/en/what-is-mysql.html
- https://dev.mysql.com/doc/refman/9.7/en/connecting-disconnecting.html
- https://dev.mysql.com/doc/refman/9.7/en/creating-tables.html
- https://dev.mysql.com/doc/refman/9.7/en/loading-tables.html
- https://dev.mysql.com/doc/refman/9.7/en/retrieving-data.html
- https://dev.mysql.com/doc/refman/9.7/en/load-data.html
- https://dev.mysql.com/doc/refman/9.7/en/alter-table.html
- https://dev.mysql.com/doc/refman/9.7/en/access-control.html
- https://dev.mysql.com/doc/refman/9.7/en/drop-database.html
- https://dev.mysql.com/doc/refman/9.7/en/backup-and-recovery.html
- https://www.sqlite.org/whentouse.html

解决的用户问题 = 把数据集中保存在数据库中，供应用或人员查询和更新。例如把商品和库存集中保存，供店员更新库存、顾客查询商品。
前置条件 = 有可连接的 MySQL 服务、数据库和具备所需权限的账号，命令行验收使用 `mysql`。
适合谁 = 需要让应用共享同一批记录，并按账号区分读取和写入权限的项目。
更省的做法 = 应用和数据在同一台机器、同时写入的人不多且数据量不足一 TB 时，先用 SQLite，省去维护数据库服务。只有店主一人维护少量商品，能在表格软件里读写时，一个 CSV 文件就够。
维护成本与风险 = 需要管理账号授权和备份。
命中的风险类别 =
- 数据结构或迁移：改表可以删除列或改变已有列的类型，已有数据会随之受影响。
- 依赖：应用读写依赖可连接的 MySQL 服务。
- 权限与认证：服务核验账号身份，并按授权允许查询、写入或删除。
- 不可逆操作：`DROP DATABASE` 删除整个数据库及其中所有表。
验证方法 = 用 `mysql` 连到可写的测试库，建一张新测试表，用 `INSERT` 写入 `ok`，再用 `SELECT` 读回 `ok`。
