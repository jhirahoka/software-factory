# Button

Buttons trigger actions: `primary` for the single main action, `secondary` (cyan outline) for the alternative path, `ghost` for low-emphasis actions, `danger` for destructive ones.

- Markup: `<button class="nx-btn nx-btn--primary">Get started</button>`. Sizes: add `nx-btn--sm` (32px) or `nx-btn--lg` (48px). Default is 40px.
- One `primary` per view. Put it last (rightmost) in a button group.
- The consumer provides the label (verb first, sentence case) and an optional leading icon inside the button.
- Disabled: set `disabled` (or `aria-disabled="true"` on links). Prefer keeping buttons enabled and validating on click.
- Hover adds the neon glow (`glow-primary` / `glow-cyan`). Focus shows a 2px `focus` (cyan) outline.
