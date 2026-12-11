# React
Last checked: 2026-12-09
Official sources:
- https://react.dev/learn/creating-a-react-app
- https://react.dev/learn/build-a-react-app-from-scratch
- https://react.dev/reference/react/StrictMode
- https://nextjs.org/docs/app/getting-started/installation
- https://vite.dev/guide/
- https://zustand.docs.pmnd.rs/learn/getting-started/introduction
- https://react-hook-form.com/get-started
- https://zod.dev/

User problem = Compose an interactive UI and reuse form, state, animation, and component libraries.
Prerequisites = Check the starter's Node.js requirements. Use Next.js App Router for filesystem routing, server rendering, or static export. Use React and Vite for a client-only SPA. Consider Zustand for shared client state and React Hook Form with Zod through @hookform/resolvers. See [Motion](motion.md), [shadcn/ui](shadcn-ui.md), [Charts](charts.md), and [three.js](three-js.md). Verify other dependencies against their official docs.
Good fit = Web apps with coordinated state, filters, or forms.
Simpler option = Use [web basics](web-basics.md) for static pages and small DOM interactions.
Maintenance and risks = Next.js adds framework, build, and deployment conventions. Adding SSR to a Vite SPA needs further work. StrictMode can expose missing effect cleanup through extra rendering and effect runs in development. Use TypeScript strict mode with Zod. Check maintenance status and compatibility of added libraries.
Risk categories = Dependencies and runtime compatibility across React, starters, and packages.
Verification = Open the dev server, verify the main view and one state change or validation, check for cleanup issues in StrictMode, and run a production build.
