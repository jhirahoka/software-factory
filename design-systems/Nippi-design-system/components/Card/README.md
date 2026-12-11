# Card

Cards group one idea (a feature, a project, a result) on `surface` with a 1px `border` and `radius-lg` corners.

- Markup: `<article class="nx-card">` with optional `nx-card__eyebrow`, `nx-card__title`, `nx-card__body` and `nx-card__actions`.
- `nx-card--featured` swaps the border to `primary` and adds `glow-primary`. Use it on one card per page at most.
- The consumer provides the content. Keep a single primary button per card, and use `secondary` or `ghost` for the rest.
- Don't nest cards, and don't add colored left borders.
