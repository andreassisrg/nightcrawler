---
name: accessibility-review
description: "Review a change's user interface against WCAG 2.2 AA in the running app: keyboard use, screen reader names and roles, focus, contrast, zoom and reflow, forms and errors, motion. Writes review/accessibility-review.md in the shared finding format, ready for tdd. Use for /accessibility-review, or for an a11y review of a branch or PR."
---

# Accessibility review

Find where this change stops someone from using the product: a keyboard user who can't reach a button, a screen reader user who hears "button" with no name, a low-vision user who can't read grey text at 200% zoom. Judge by whether a person can finish the task, not by how many rules a scanner flags.

Follow [review-process.md](../../shared/review-process.md), including _When the review runs the app_. The file is `review/accessibility-review.md`, with findings numbered `A1`, `A2`.

If the diff changes nothing a person sees or hears (no markup, components, styles, copy, or terminal output a person reads), skip the sub-agent: write the file with its `Context` and "No user interface in this change." under `## Findings`, then report. The brief:

> The standard is WCAG 2.2 level AA, unless the project or the PRD names another. Walk each flow the change adds or touches, in the running app:
>
> - **Keyboard**: reach and use every control with Tab, Shift+Tab, Enter, Space, Escape and the arrow keys; focus is always visible, moves in a sensible order, never gets trapped, and lands somewhere useful after a dialog opens or closes or content changes.
> - **Screen reader**: every control has a name, a role and a state that match what it does; images have text alternatives, or are hidden when decorative; headings and landmarks give the page a structure; changes that appear without a page load (errors, toasts, results) are announced. Prefer native elements to ARIA, and flag ARIA that contradicts the element.
> - **Forms**: every field has a visible label; errors say what is wrong and how to fix it, next to the field, and are announced.
> - **Vision**: text contrast at least 4.5:1 (3:1 for large text and for icons and borders that carry meaning); information never conveyed by colour alone; content usable at 200% zoom and at 320 CSS pixels wide without horizontal scrolling.
> - **Motion and timing**: respects `prefers-reduced-motion`; nothing flashes more than three times a second; time limits can be extended.
> - **Pointer**: targets at least 24 by 24 CSS pixels; nothing needs a drag or a multi-finger gesture without an alternative.
>
> Run the project's accessibility tooling if it has any (axe, `eslint-plugin-jsx-a11y`, pa11y, Lighthouse), and its browser automation if a scanner needs one, but treat a scanner's result as a lead to confirm by hand: scanners miss focus order, meaning and most screen reader problems. Save screenshots in `review/evidence/`.
>

## Applicability and stopping rule

Run this axis when selected by the effective agreement or added for demonstrated risk. Mandatory user/project reviews cannot be waived. Use the common review template's open/resolved findings; report only evidenced necessary defects, not speculative improvements. No findings is valid. Keep explanations to 2–3 short lines with precise reviewed-code references. Review-only work never implements or publishes without the explicit publication choice. Revalidate affected conclusions after changes, preserving others only with evidence.
