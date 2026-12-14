# 图表（Chart.js）
最后核对：2026-12-07
官方来源：
- https://www.chartjs.org/docs/latest/getting-started/
- https://www.chartjs.org/docs/latest/getting-started/integration.html
- https://www.chartjs.org/docs/latest/general/accessibility.html
- https://www.chartjs.org/docs/latest/developers/updates.html

解决的用户问题 = 让人从页面上的数字看出各项差异和变化趋势。
前置条件 = 准备浏览器里的 `canvas` 元素和待绘制的数据。可用 `script` 标签直接载入 Chart.js，也可通过 npm 安装后在项目中导入。经打包工具使用时，要导入 `chart.js/auto`，或按官方文档显式注册所用的组件。React 项目可结合 [React](react.md) 使用，如需 React 图表库由 AI 按需检索 GitHub 并核对官方文档。
适合谁 = 需要用柱状图比较多个类别，或用折线图看趋势，并在数据变化后更新图表的页面。
更省的做法 = 要查准确数值时用 HTML 表格，只需传达总数或变化方向时用一句文字。只画一次简单的小图时，可用浏览器原生 SVG 或 Canvas。
维护成本与风险 = 数据更新后要同步图表数据并调用 `update()`。屏幕阅读器无法直接读取画布里的图形，要提供无障碍标签或文字替代内容。
命中的风险类别 =
- 依赖：页面运行时需要 Chart.js，通过 npm 打包或从脚本地址载入。
验证方法 = 打开页面能看到与输入数据相符的类别标签和柱高。改动一个数值并触发更新后，对应柱高随之变化。
