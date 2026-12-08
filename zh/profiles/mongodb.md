# MongoDB
最后核对：2026-12-07
官方来源：
- https://www.mongodb.com/docs/manual/data-modeling/
- https://www.mongodb.com/docs/mongodb-shell/connect/
- https://www.mongodb.com/docs/mongodb-shell/install/
- https://www.mongodb.com/docs/manual/crud/
- https://www.mongodb.com/docs/database-tools/mongoexport/
- https://www.mongodb.com/docs/manual/core/authorization/
- https://www.mongodb.com/docs/manual/reference/method/db.dropdatabase/
- https://www.mongodb.com/docs/manual/core/backups/

解决的用户问题 = 把字段可以不同的记录保存在同一集合中，供应用查询和更新。例如把商品资料集中保存，供店员编辑、顾客浏览，不同商品可以填写不同的属性。
前置条件 = 有可连接的 MongoDB 部署，已启用访问控制时需要具备所需权限的凭据，命令行验收使用 `mongosh`，版本要求见官方安装页和连接页。
适合谁 = 同一类记录的字段经常因具体对象而异，应用需要按字段筛选记录的项目。
更省的做法 = 单人只维护少量商品资料，直接读写能保留不同商品属性的一个 JSON 文件就够。
维护成本与风险 = 需要安排备份。同一集合内的字段和类型可以不同，有统一格式要求时需要配置校验。
命中的风险类别 =
- 数据结构或迁移：添加字段后旧记录可以保留原样，应用读取时要考虑新旧字段并存。
- 依赖：应用读写依赖可连接的 MongoDB 部署。
- 权限与认证：启用访问控制后需要验证用户身份，角色决定可操作的数据和动作。
- 安全配置：自管部署默认未启用访问控制，需要显式配置授权。
- 不可逆操作：`db.dropDatabase()` 删除当前库和关联数据文件。
验证方法 = 用 `mongosh` 连到可写的测试库，向新测试集合执行 `insertOne({value: "ok"})`，再用 `find({value: "ok"})` 读回该记录。
