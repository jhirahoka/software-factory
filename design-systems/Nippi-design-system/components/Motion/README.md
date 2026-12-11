# Motion

Ready-made entrance and neon animations, driven by the motion variables in `components/bundle.css` (durations `--dur-*`, curves `--ease-*`, `--stagger`).

- `nx-anim-fade`, `nx-anim-rise` (add `style="--i: N"` to stagger), `nx-anim-pop`: entrances for content, cards and overlays.
- `nx-anim-neon-on`: the neon flicker, once per page, for the logo or hero headline only.
- `nx-anim-glow-pulse`: looping glow for one live indicator at most.
- All of them collapse to an instant change under `prefers-reduced-motion`.
- The full rules, including when to animate and the Angular `@angular/animations` equivalents, are in the Motion section of the brand book.
