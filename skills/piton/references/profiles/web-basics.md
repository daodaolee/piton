# 网页基础（HTML、CSS、浏览器里的 JavaScript）
最后核对：2026-12-07
官方来源：
- https://developer.mozilla.org/en-US/docs/Web/HTML
- https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/form
- https://developer.mozilla.org/en-US/docs/Web/HTML/Guides/Constraint_validation

解决的用户问题 = 做一张能在浏览器里打开的页面，让访客看信息、点按钮或填表。
前置条件 = 准备浏览器和可编辑的 HTML 文件。表单要把数据送出去时，需要有接收请求的地址。
适合谁 = 只需做单页展示、简单交互，或接入已有接收地址的表单。
更省的做法 = 一张静态页用 HTML 和 CSS 就够。简单表单用 HTML 的 `required` 和 `type="email"` 做基础检查，用 `action` 提交给现有地址。这两种做法都无需框架或 Node.js，页面需要额外交互时再加浏览器里的 JavaScript。
维护成本与风险 = 浏览器校验可以绕过，接收端仍需要校验数据。
命中的风险类别 =
- 公共接口：新增或改动表单提交接口时，要核对接收端约定的字段和提交方式。
验证方法 = 在浏览器打开页面，检查显示和交互。表单留空必填项时应阻止提交，填入有效数据时检查接收端的响应。
