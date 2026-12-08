# Node.js
最后核对：2026-12-07
官方来源：
- https://nodejs.org/en/download
- https://nodejs.org/api/synopsis.html
- https://nodejs.org/learn/getting-started/introduction-to-nodejs
- https://nodejs.org/learn/getting-started/an-introduction-to-the-npm-package-manager

解决的用户问题 = 让网页有个能接收请求的服务，或让电脑运行项目的构建工具。
前置条件 = 按操作系统安装 Node.js。已有项目用 npm 管理依赖时，在含 `package.json` 的目录按项目方式安装依赖。
适合谁 = 已经在写 JavaScript、还要用同一语言开发小型服务的用户，或已有 npm 构建命令的项目。
更省的做法 = 页面只需静态展示或浏览器里的交互时，直接交付页面文件，由浏览器加载。确实需要做一个简单 HTTP 服务时，可先用 Node.js 自带的 `node:http`。
维护成本与风险 = 维护 `package.json` 里的依赖和构建命令。升级包时核对依赖之间的版本兼容性。
命中的风险类别 =
- 依赖：运行服务或构建工具的环境需要安装 Node.js 和项目用到的包。
验证方法 = 跑通项目的服务启动命令，或用 `npm run` 加项目里定义的任务名跑构建命令，确认本地请求得到预期响应或生成预期文件。
