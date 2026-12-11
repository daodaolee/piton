# Motion
Last checked: 2026-12-07
Official sources:
- https://motion.dev/docs/quick-start
- https://motion.dev/docs/react
- https://motion.dev/docs/react-installation
- https://motion.dev/docs/react-accessibility
- https://motion.dev/docs/scope-motion

User problem = Make changes in an interface easier to follow through animation.
Prerequisites = Import from motion in JavaScript or load it with a script tag. In [React](react.md), import from motion/react and check the official installation requirements.
Good fit = Enter and exit transitions, dragging, scrolling, or layout motion.
Simpler option = Use CSS transitions for simple feedback such as hover colors.
Maintenance and risks = Movement and parallax can cause discomfort. In React, MotionConfig with reducedMotion="user" disables transform and layout animation while preserving opacity animation. In JavaScript, use scopeMotion media conditions to honor the user's preference.
Risk categories = Dependencies on Motion and, where applicable, React compatibility.
Verification = Trigger a sliding card. Enable the system's reduced-motion preference and verify the same action snaps into place or fades.
