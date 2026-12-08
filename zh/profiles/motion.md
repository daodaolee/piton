# Motion
最后核对：2026-12-07
官方来源：
- https://motion.dev/docs/quick-start
- https://motion.dev/docs/react
- https://motion.dev/docs/react-installation
- https://motion.dev/docs/react-accessibility
- https://motion.dev/docs/scope-motion

解决的用户问题 = 让用户看清页面元素何时出现、移到哪里，或怎样响应操作。
前置条件 = 纯 JavaScript 页面可从 `motion` 导入，也可通过 HTML 的 `script` 标签直接载入，无需 React。React 项目使用同一个 `motion` 包，从 `motion/react` 导入。React 版本要求见官方安装页。项目选型与基础准备见 [React](react.md)。
适合谁 = 页面需要在元素进出、拖动、滚动或布局变化时播放动效的项目。
更省的做法 = 只有鼠标悬停变色等简单反馈时，用 CSS `transition`。
维护成本与风险 = 大幅位移或视差可能让用户不适。React 可用 `MotionConfig` 的 `reducedMotion="user"` 跟随系统设置，停用位移等变换及布局动画，保留淡入淡出。纯 JavaScript 可用 `scopeMotion` 的 `matchMedia` 条件，按系统设置决定是否播放位移动画。
命中的风险类别 =
- 依赖：页面需要载入 `motion` 包，React 写法还需满足 React 的兼容要求。
验证方法 = 打开页面，触发示例卡片进入时可见滑入。开启系统的减少动态效果设置，再触发同一动作时，卡片直接到位或只淡入。
