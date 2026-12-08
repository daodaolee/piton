# 通用能力条目
每个条目写一项能力：解决什么问题、要先具备什么、有没有更省的做法、风险和验证方法，并附官方来源。

## 怎么用
- 用户：想知道某项技术值不值得上，读对应条目的「解决的用户问题」「更省的做法」「维护成本与风险」。
- AI：选型和引入新依赖前，先在下面的索引里找命中的条目，只读这些条目。条目里的事实以官方来源为准；最后核对日期较早或有疑问时，重读来源页面（宪法 C5）。「命中的风险类别」用 [F2](../flow/tiers.md) 的七类，「验证方法」写进任务记录的验证结果。

## 索引

运行环境
- [Python](python.md)：脚本和小型服务
- [Node.js](nodejs.md)：服务端和构建工具
- [网页基础](web-basics.md)：HTML、CSS、浏览器里的 JavaScript
- [Java](java.md)：已熟悉时选用。适合维护现有 Java 系统的团队，前提是能用项目现有的 JDK 和启动方式运行应用。

数据存储
- [SQLite](sqlite.md)：本机文件数据库
- [PostgreSQL](postgresql.md)：多人共用的关系数据库
- [MySQL](mysql.md)：已熟悉时选用。适合需要共享业务数据的团队，前提是有可连接的 MySQL 服务和具备所需权限的账号。
- [MongoDB](mongodb.md)：字段因对象而异的文档数据库

界面与表现
- [React](react.md)：交互式网页界面
- [shadcn/ui](shadcn-ui.md)：React 界面组件
- [图表](charts.md)：Chart.js
- [three.js](three-js.md)：网页里的 3D
- [Motion](motion.md)：网页动效

产品里的 AI
- [调用大模型](llm-api.md)：通过服务商 API 调用

## 写法
- 条目不写版本号。官方文档按版本分页时，链接里的版本号是官方地址的一部分，正文仍不写。
- 来源只用项目自己的文档站。
- 格式和索引由 `python3 -B maintenance/profiles/check.py` 校验。
