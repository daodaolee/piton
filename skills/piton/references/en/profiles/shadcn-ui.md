# shadcn/ui
Last checked: 2026-12-07
Official sources:
- https://ui.shadcn.com/docs
- https://ui.shadcn.com/docs/installation/next
- https://ui.shadcn.com/docs/installation/vite
- https://ui.shadcn.com/docs/installation/manual
- https://ui.shadcn.com/docs/components-json
- https://ui.shadcn.com/docs/cli
- https://ui.shadcn.com/docs/components/base/dialog

User problem = Share consistent, editable buttons, dialogs, and form controls.
Prerequisites = Prepare a [React](react.md) project and Tailwind CSS. Follow the install guide for aliases and the optional standalone Tailwind configuration path. CLI setup creates components.json. Manual copying can omit it.
Good fit = React teams sharing controls who want to own and edit component source.
Simpler option = Use native controls and project styles when they cover the need.
Maintenance and risks = Maintain copied code and the global theme. Dependency upgrades can fix underlying interactions. Preview diffs before overwriting components.
Risk categories = Dependencies, including Tailwind and component packages. Global CSS variables can cause cross-module changes.
Verification = Open a page with the local Dialog. Verify that the styled dialog opens and closes.
