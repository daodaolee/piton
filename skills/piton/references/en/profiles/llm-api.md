# Model APIs
Last checked: 2026-12-07
Official sources:
- https://platform.claude.com/docs/en/get-started
- https://platform.claude.com/docs/en/manage-claude/api-keys
- https://platform.claude.com/docs/en/build-with-claude/structured-outputs#data-extraction
- https://platform.claude.com/docs/en/about-claude/pricing
- https://platform.claude.com/docs/en/api/rate-limits
- https://platform.claude.com/docs/en/about-claude/glossary
- https://platform.claude.com/docs/en/about-claude/model-deprecations
- https://platform.claude.com/docs/en/test-and-evaluate/develop-tests
- https://platform.openai.com/docs/guides/production-best-practices
- https://platform.openai.com/docs/api-reference/authentication
- https://platform.openai.com/docs/guides/structured-outputs
- https://platform.openai.com/docs/pricing
- https://platform.openai.com/docs/guides/rate-limits
- https://platform.openai.com/docs/guides/latency-optimization
- https://platform.openai.com/docs/deprecations
- https://platform.openai.com/docs/guides/evaluation-best-practices

User problem = Generate text, answer questions, or extract fields from documents through a model API.
Prerequisites = Obtain the provider account and API key if needed. Keep the key in server-side environment variables or a secret manager.
Good fit = Products handling free-form user questions or extracting known fields from inputs such as invoices and articles.
Simpler option = Use ordinary matching for known answers or keywords.
Maintenance and risks = Providers bill by usage and apply rate and spending limits. Account for latency and output variation. Model retirements require updating the integration.
Risk categories = Permissions and authentication via API keys. Security configuration for external processing of submitted data. Dependencies on the provider and model.
Verification = Run fixed cases and judge every output against predefined criteria and a baseline. Rerun after prompt or model changes.
