# three.js
最后核对：2026-12-07
官方来源：
- https://threejs.org/manual/pages/installation.html
- https://threejs.org/manual/pages/creating-a-scene.html
- https://threejs.org/docs/pages/WebGLRenderer.html
- https://threejs.org/manual/pages/cleanup.html

解决的用户问题 = 让用户在网页里从不同角度查看立体物体或场景。
前置条件 = 按官方入门示例使用 `WebGLRenderer` 时，浏览器与设备须支持该渲染器要求的 WebGL，具体要求见渲染器文档。项目需准备 HTML 和 JavaScript 模块。官方建议多数项目用 Node.js、npm 和支持 ES 模块的构建工具，例如 Vite。也可通过 `import map` 从 CDN 引入，开发时用本地静态服务器打开页面。React 项目可结合 [React](react.md) 使用，如需 React 封装库由 AI 按需检索 GitHub 并核对官方文档与兼容要求。
适合谁 = 需要实时绘制立体物体或场景，并随相机角度或物体位置改变画面的网站。
更省的做法 = 只需看几个固定角度时，用事先生成的图片。只需演示一段固定的旋转时，用录好的视频。
维护成本与风险 = 页面内动态替换或移除资源时，要显式释放不再使用的几何体、材质和纹理。用 CDN 时要让核心库与扩展来自同一 CDN 且版本一致，CDN 中断会影响加载。
命中的风险类别 =
- 依赖：页面需要 `three`，通过 npm 安装后打包或由浏览器从 CDN 载入。
验证方法 = 用官方入门示例打开页面，能看到绿色立方体持续旋转，转动时能看见不同的面。
