---
trigger: always_on
---

# Native Qoder Test-Driven Development Policy

All new features and bug fixes must follow TDD.

## RED

- Write a failing test before production code.
- Execute the test using Qoder's native terminal.
- Confirm failure for the expected reason.

## GREEN

- Implement the minimum required production code.
- Execute the test and confirm it passes.

## REFACTOR

- Improve code quality and maintainability.
- Execute all affected regression tests.

## Mandatory evidence

- Requirement ID.
- Test command.
- Failing result before implementation.
- Passing result after implementation.
- Final regression test results.

Do not weaken tests to hide defects.
Do not fabricate test results.
Do not use the Superpowers TDD skill.
Use native Qoder Agent Mode and terminal.

TDD is not required for documentation-only tasks.