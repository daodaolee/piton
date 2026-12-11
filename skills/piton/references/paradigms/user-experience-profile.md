# User experience assessment

Adjust discovery questions to what the user knows while keeping decision ownership with the user (F17).

## Required fields

- **Product experience** is Limited when the user cannot yet identify users or problems, Intermediate when they can explain both but have not written a PRD, or Proficient when they can write requirements and acceptance criteria.
- **Development experience** is Limited when the user has not coded or deployed, Intermediate when they can read or modify scripts without deploying independently, or Proficient when they can debug, test, and deploy.
- **Assessment basis** links self-reported experience or a specific answer. Ask one concrete question when evidence is weak.
- State how questions will be asked and when the assessment was shared. **User correction** records the correction, timing, and updated assessment or None.

## Minimal example

```text
Product experience = Intermediate
Development experience = Limited
Assessment basis = [Lin's description](evidence/discovery.md). She knows her customers and prices and has never written a PRD or code.
User correction = None
```

Explain the proposed reminder in everyday language and ask when it should be sent before asking about the channel.

## Checks

Scripts check both ratings, their basis, and the correction field. Review evidence and whether language changes with experience while gate requirements remain in force.

## Common mistakes

- Use “beginner” as a single rating for product and development experience. (Scenario 60)
- Omit the basis for the assessment. (Scenario 61)
- Make the decision on the user's behalf because they have limited experience. (Scenario 62)
- Continue to use the previous assessment after a correction. (Scenario 63)
