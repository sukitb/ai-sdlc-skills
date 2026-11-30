---
name: ui-baseline
description: >
  Default behaviour for every screen in <product>: loading, empty, error,
  submit, validation, destructive actions, unsaved changes, keyboard, and
  narrow screens. Use when designing, building, or reviewing any screen,
  form, list, or dialog. A spec only states departures from this baseline.
---

# UI baseline: <product>

Owner: <design or frontend lead>. Applies to every screen unless its spec states a departure. Copy this folder to the project's `.claude/skills/ui-baseline/` and list it in the agent instructions file.

## Without a prototype

- A screen whose pattern already exists in the app copies the closest existing screen and its components. Name that screen in the plan.
- A new pattern gets a small throwaway prototype that the operator (and a designer, if the project names one) sees before the build.
- Never invent a component that the design system already provides.

## Defaults

| Situation | Behaviour | Enforced by |
| --- | --- | --- |
| Loading content | Skeleton in place of the content; never a blank page | review |
| Submitting | Button shows progress and is disabled until the request ends; a second click sends nothing | review |
| Empty | Says why it is empty and offers the next action | review |
| Error | Plain-language message, a retry, and the user's input kept | review |
| Validation | On leaving a field and on submit; message under the field; focus moves to the first invalid field | review |
| Success | Confirms what happened and where the user is now | review |
| Destructive action | Confirmation naming what will be deleted, unless it can be undone | review |
| Unsaved changes | Warn before leaving the page | review |
| Keyboard and focus | Every action reachable by keyboard; visible focus; dialogs trap and return focus | review |
| Accessibility | Labels on every control and image; contrast meets WCAG AA | review |
| Narrow screens | Usable at <breakpoint> px without horizontal scroll | review |

When a row gains a component, lint rule, or test that enforces it, name it in "Enforced by" and stop checking it by hand.

## Sources

Start from these and record only the team's choices and exceptions here:

- GOV.UK Design System patterns (forms, errors, validation): https://design-system.service.gov.uk/patterns/
- WAI-ARIA Authoring Practices (keyboard and focus): https://www.w3.org/WAI/ARIA/apg/
- Platform guidelines where they apply, e.g. Apple Human Interface Guidelines: https://developer.apple.com/design/human-interface-guidelines
