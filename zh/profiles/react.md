# React
最后核对：2026-12-09
官方来源：
- https://react.dev/learn/creating-a-react-app
- https://react.dev/learn/build-a-react-app-from-scratch
- https://react.dev/reference/react/StrictMode
- https://nextjs.org/docs/app/getting-started/installation
- https://vite.dev/guide/
- https://zustand.docs.pmnd.rs/learn/getting-started/introduction
- https://react-hook-form.com/get-started
- https://zod.dev/

解决的用户问题 = 用组件拆分可交互的网页界面，并按需选用全栈框架或轻量客户端工程，复用成熟的表单、状态、动效与界面组件生态。
前置条件 =
- 起步方式：准备 Node.js（版本要求见各官方安装页）。需要文件系统路由、服务端渲染或静态导出等全栈能力时优先用 Next.js（App Router，可用 `create-next-app` 起步）；只需纯客户端单页应用时优先用 React + Vite（Vite 的 React 模板）。
- 优先搭配：跨组件客户端状态优先用 Zustand；表单与校验优先用 React Hook Form 配 Zod（经 `@hookform/resolvers`）。动效、界面组件、图表和 3D 见 [Motion](motion.md)、[shadcn/ui](shadcn-ui.md)、[图表](charts.md)、[three.js](three-js.md)；其余三方库由 AI 按需在 GitHub 检索并核对官方文档后选用。
适合谁 = 有多处状态联动、列表筛选、表单交互，或计划配合 Motion、shadcn/ui 等生态的网页项目。
更省的做法 = 只有展示型静态页或少量 DOM 交互时，直接用[网页基础](web-basics.md)，无需框架和构建工具。
维护成本与风险 = Next.js 引入框架约定、构建与部署配置；React + Vite 默认只做客户端单页应用，扩展服务端渲染成本较高。开发期开启 `StrictMode` 会额外重渲染并重跑 Effect，未写清理函数会暴露重复订阅或请求；Zod 搭配 TypeScript 时须开启 `strict` 模式。按需从 GitHub 引入的其他三方库须先核对维护状态与 React 兼容要求。
命中的风险类别 =
- 依赖：引入 React、Next.js 或 Vite 及所选三方库，须满足 Node.js 与各依赖之间的兼容要求。
验证方法 = 启动开发服务打开页面，确认主视图渲染且一次状态切换或表单校验生效；在开启 `StrictMode` 时控制台无未清理副作用报错，并能完成一次生产构建。
