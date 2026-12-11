# Charts with Chart.js
Last checked: 2026-12-07
Official sources:
- https://www.chartjs.org/docs/latest/getting-started/
- https://www.chartjs.org/docs/latest/getting-started/integration.html
- https://www.chartjs.org/docs/latest/general/accessibility.html
- https://www.chartjs.org/docs/latest/developers/updates.html

User problem = Help readers compare quantities and see trends.
Prerequisites = Prepare a canvas and data. Load Chart.js directly with a script tag or install with npm. A bundler can import chart.js/auto or register the required components explicitly. React projects can use it alongside [React](react.md). Verify the official docs for any React wrapper.
Good fit = Pages that need bar or line charts updated as data changes.
Simpler option = Use a table for precise values, text for a single total or direction, and SVG or Canvas for a small one-off graphic.
Maintenance and risks = Update the data and call update(). Provide accessible labels or text alternatives because a canvas graphic does not expose its contents to screen readers.
Risk categories = Dependencies.
Verification = Open the page and compare labels and bar heights with input. Change one value and verify its bar updates.
