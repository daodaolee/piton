# SQLite
最后核对：2026-12-07
官方来源：
- https://www.sqlite.org/whentouse.html
- https://www.sqlite.org/serverless.html
- https://www.sqlite.org/cli.html
- https://www.sqlite.org/lang_altertable.html
- https://www.sqlite.org/lang_droptable.html

解决的用户问题 = 把数据保存在本机的一个文件里，供应用读写。例如记账工具保存收支。
前置条件 = 应用需集成 SQLite 库并能读写存放数据的本地文件，命令行验收使用 `sqlite3`。
适合谁 = 应用和数据在同一台机器、同时写入的人不多的工具或低到中等流量的网站。
更省的做法 = 只有一人维护少量收支记录，使用表格软件打开和编辑一个 CSV 文件就够。
维护成本与风险 = 同一数据库文件一次只允许一个写入者，写入重叠时需要轮流进行。
命中的风险类别 =
- 数据结构或迁移：变更现有表结构时，部分改法需要建新表并复制原数据。
- 依赖：应用需集成 SQLite 库。
- 不可逆操作：删除表并提交后，表及其中的记录从数据库移除且无法恢复。
验证方法 = 用 `sqlite3 probe.db` 打开一个新的测试文件，建一张表并用 `INSERT` 写入 `ok`，退出后重开同一文件，用 `SELECT` 读回 `ok`。
