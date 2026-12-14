# shadcn/ui
最后核对：2026-12-07
官方来源：
- https://ui.shadcn.com/docs
- https://ui.shadcn.com/docs/installation/next
- https://ui.shadcn.com/docs/installation/vite
- https://ui.shadcn.com/docs/installation/manual
- https://ui.shadcn.com/docs/components-json
- https://ui.shadcn.com/docs/cli
- https://ui.shadcn.com/docs/components/base/dialog

解决的用户问题 = 让页面里的按钮、弹窗和表单控件保持同一套样式，并能按自己的需要修改。
前置条件 =
- 项目：React 项目按对应安装页准备，例如 Next.js 或 Vite + React。新项目也可由 CLI 创建。React 基础准备与常用搭配见 [React](react.md)。
- 样式：安装 Tailwind CSS，并在全局样式文件中引入它。使用独立 Tailwind 配置文件时，在 `components.json` 填其路径。采用无独立配置文件的写法时，按官方文档留空。
- 导入路径：在 `tsconfig.json` 或 `jsconfig.json` 配好别名，写法见官方安装页。
- CLI：用 CLI 添加组件前先初始化，生成 `components.json`。手动复制组件可省去该文件。
适合谁 = 已有 React 项目，需要在多处复用同一套控件，并希望直接修改组件源码的团队。
更省的做法 = 只有普通按钮或输入框时，用原生 HTML 控件和项目已有样式。
维护成本与风险 = 组件源码复制进项目，由项目维护。底层交互的修复可通过升级所用的依赖包获得。覆盖已有组件前，可用 CLI 的预览选项查看差异。全局主题也要一并维护。
命中的风险类别 =
- 依赖：初始化会安装依赖，手动安装也要引入 Tailwind CSS 和组件所需的包。
- 跨模块改动：初始化会配置全局 CSS 变量，使用同一主题的页面都可能受影响。
验证方法 = 打开引用本地 Dialog 组件的页面，点按钮能看到带主题样式的弹窗，点关闭按钮后弹窗消失。
