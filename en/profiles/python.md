# Python
Last checked: 2026-12-07
Official sources:
- https://docs.python.org/3/using/cmdline.html
- https://docs.python.org/3/library/venv.html
- https://docs.python.org/3/library/http.server.html

User problem = Automate repeated tasks or handle requests in a small service.
Prerequisites = Install Python and follow the project's dependency list for third-party packages.
Good fit = Standalone scripts, scheduled jobs, or local HTTP prototypes.
Simpler option = Deliver a fixed file if sufficient, or run an existing script.
Maintenance and risks = Keep a reproducible dependency list and recreate virtual environments when moving the project. The standard-library http.server is for local experiments and offers only basic security checks.
Risk categories = Dependencies on Python and packages. For local http.server use, bind to 127.0.0.1 with --bind to avoid listening on all interfaces.
Verification = Run the script and inspect expected output. For HTTP, send a local request and check the response.
