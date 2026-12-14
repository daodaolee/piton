# three.js
Last checked: 2026-12-07
Official sources:
- https://threejs.org/manual/pages/installation.html
- https://threejs.org/manual/pages/creating-a-scene.html
- https://threejs.org/docs/pages/WebGLRenderer.html
- https://threejs.org/manual/pages/cleanup.html

User problem = Let users explore a 3D object or scene in a browser.
Prerequisites = Check browser and device WebGL support for WebGLRenderer. Prepare HTML and JavaScript modules. Use Node.js, npm, and a bundler such as Vite, or an import map with a CDN and a local static server. See [React](react.md) for project setup and verify any wrapper's docs and compatibility.
Good fit = Real-time 3D that responds to changes in camera or object position.
Simpler option = Use rendered images for fixed views and a video for a predetermined motion.
Maintenance and risks = Dispose of unused geometry, materials, and textures. Keep CDN dependencies and extensions on matching releases at one CDN and consider outages.
Risk categories = Dependencies on three via the bundle or CDN.
Verification = Run the official starter and verify the rotating cube shows different sides.
