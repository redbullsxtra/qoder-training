---
trigger: always_on
---

# Spec-Driven Development Policy

All feature development must follow an approved specification.

## Required artifacts

- spec.md
- plan.md
- tasks.md
- acceptance-criteria.md
- traceability.md

## Workflow

1. Analyze the existing repository.
2. Define business requirements with unique IDs.
3. Generate specifications and acceptance criteria.
4. Generate architecture and implementation plans.
5. Obtain human approval before implementation.
6. Implement using the TDD policy.
7. Verify implementation against specifications.
8. Record actual test evidence.

## Governance

- Never silently modify approved requirements.
- Map implementation tasks to requirement IDs.
- Map test cases to requirement IDs.
- Execute only the currently assigned SDLC role.
- Do not automatically delegate to another agent.
- Stop for human approval at each role handover.