# Web basics
Last checked: 2026-12-07
Official sources:
- https://developer.mozilla.org/en-US/docs/Web/HTML
- https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/form
- https://developer.mozilla.org/en-US/docs/Web/HTML/Guides/Constraint_validation

User problem = Let a visitor read information, click controls, or fill out a form in a browser.
Prerequisites = Use a browser and editable HTML. Form submission needs a receiving endpoint.
Good fit = Single pages, small interactions, or forms with an existing endpoint.
Simpler option = Use HTML and CSS for static work. Basic forms can use required, type="email", and action. Add browser JavaScript for additional interaction.
Maintenance and risks = Server-side validation is still needed when data is submitted.
Risk categories = Public interfaces if form submission fields or methods change.
Verification = Open the page. Verify the form blocks missing required input and the endpoint responds to valid input.
