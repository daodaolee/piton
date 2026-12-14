# From ideas to requirements

Start new ideas with F17–F20. For an existing project with unclear goals, start with F22. Choose a tier under [F1](tiers.md), apply [F8](lifecycle.md) for New project, and follow [F12–F14](gates.md) at confirmation gates. F rules are MUST under [M1](../constitution/constitution.md#meta-rules).

**F17 Assess product and development experience before discovery.** Rate each dimension Limited, Intermediate, or Proficient based on what the user says or answers. If evidence is insufficient, ask one concrete question. Record the ratings and basis, state them in one sentence, and invite corrections. For Small change, assess only if you need to ask the user a question.

- For limited experience, use everyday words, explain new terms, and ask for one decision at a time with a suggestion. For proficient users, group related questions and use domain terms. Adjust communication when corrected. Confirmation points, approvers, and checks remain governed by the workflow and decisions stay with the user.
- Check both ratings, their basis, and a correction field [Script]. Review the source, communication adjustment, and ownership of decisions [Review].

**F18 Turn unclear ideas into a confirmed PRD.** When the goal is unclear or acceptance cannot be verified, write the product requirements document before specification and implementation.

- Include the problem and evidence, target users, first release work, exclusions, first user path, observable success criteria, numbered requirements, acceptance scenarios per requirement, and open questions. Trace to problems under C2 and write scenarios under C3. Label assumptions and give each a minimal check.
- Ask only questions needed for the current part under F13 and adapt options to F17. Keep reply links in the PRD.
- For New project, the PRD covers the four F8 intent and boundaries fields and serves that confirmation. For New feature, confirm the PRD requirements and scenarios with the specification increment at F7. Small change needs no PRD. Wait before implementing dependent work, and apply F14 to approved scope changes.
- Check sections, upstream IDs, per-requirement scenarios, and confirmation link [Script]. Review real need, observable success, and scope exclusions [Review].

**F19 Keep an overview of what the user wants, needs, and can do next.** For New project or a task with an F18 PRD, show a one-screen overview before each confirmation and on request. Use language appropriate under F17, link details, and update under F10.

- **What I want** links to the PRD and states the goal and success criteria.
- **What I need** lists open questions and missing information, permission, skills, or resources, with a proposed way to close each gap.
- **How to proceed** gives the current approach, chosen option, cost of alternatives, and smallest next step. Specify which decisions need the user and which reversible work can proceed under F12.
- Check all three sections, the PRD link, and agreement between pending items in the overview and task [Script]. Review completeness, actionability, and scope [Review].

**F20 Check scale, maintenance cost, and user skills before selecting technology.** Record all three and a do-nothing or use-existing option in decisions about stacks, vendors, or deployment under F8 or C13.

- Estimate initial users, data, and update frequency. Label future scale as an assumption and give a trigger to reconsider. State who upgrades, backs up, and handles incidents along with ongoing time and fees. Identify what the user can maintain and who handles the rest.
- Explain conflicts with these conditions and stop for the user's decision under M3. Apply C5 and C13 to the evidence.
- Check the three fields and comparison [Script]. Review the conditions, fit, and human confirmation [Review].

**F21 Work in verifiable milestones toward the main goal.** Before New feature or New project implementation, record the main goal linked to a PRD requirement or approved specification increment, and a current milestone that yields one observable result in one session. Small change uses F4.

- Record findings outside the milestone under C7. Finish this milestone before opening another. Begin from the goal, milestone, applicable requirements and scenarios, and task record. Read contracts, decisions, or pending items when relevant. Update progress under F10.
- If authorized to proceed autonomously, complete multiple milestones within confirmed scope and retain evidence for each. Stop at M3 or F14 direction changes.
- Check goal, requirement ID, milestone, and evidence for completed milestones [Script]. Review size, observability, and contribution to the goal [Review].

**F22 Align goals, evaluate requirements, and assess progress before taking over an existing project.** For first-time assessment without agreed goals or requirements, inspect the product and user journeys in read-only mode. Identify visible working features, proven paths, and incomplete pieces before reviewing implementation style or suggesting a rewrite.

- Align with the owner on purpose, users, release form, and observable success at this stage, adapting under F17. Assess each requirement against that objective. Identify excess or shell features, conflicting users, broken core paths, and untested assumptions critical to success under C2 and C13.
- Put the agreed objective, current progress, gaps, and smallest next step in the F19 overview. Use F13 to get decisions. Wait to implement until objectives and boundaries align, then choose tiers under F1.
- Review the evidence and whether alignment, requirement assessment, and progress review preceded implementation proposals [Review]. Confirm the owner's intent matches the findings and choices [Human].
