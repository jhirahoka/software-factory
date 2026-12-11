# Motion

Nippi moves like a city's lights coming on at night: things fade up and settle into place, quickly and quietly. Neon flickers on once, in the hero, and never loops for attention. Motion explains what changed. It isn't decoration.

## Principles

- **Fast and quiet.** Most UI motion lasts 120–200ms. Nothing in the interface takes longer than 320ms, except the hero entrance.
- **Fade and rise.** Elements enter with an opacity fade plus a short 8px upward move. No bounces, spins, zooms or elastic overshoot.
- **Exits are quicker.** Leaving takes about three quarters of the entrance time, with `--ease-in`, so the next thing can take over.
- **Neon is rare.** `nx-neon-on` (the flicker) is for the logo or hero headline on first load only. `nx-glow-pulse` is for one live indicator at most (a "live" badge, a recording dot), never for buttons.
- **Respect reduced motion.** With `prefers-reduced-motion: reduce`, every animation becomes an instant fade, and loops stop. `components/bundle.css` already does this.

## Durations

| Variable | Value | Use |
| --- | --- | --- |
| `--dur-fast` | 120ms | Hover, focus, color and glow changes, button press |
| `--dur-base` | 200ms | Dropdowns, tooltips, tabs, toggles, small panels |
| `--dur-slow` | 320ms | Modals, drawers, page sections entering |
| `--dur-hero` | 900ms | The hero entrance and neon flicker only |
| `--stagger` | 40ms | Delay between items in a list (cap at 6 items, then show the rest together) |

## Easing

| Variable | Curve | Use |
| --- | --- | --- |
| `--ease-out` | `cubic-bezier(0.2, 0.8, 0.2, 1)` | Anything entering or growing |
| `--ease-in` | `cubic-bezier(0.4, 0, 1, 1)` | Anything leaving |
| `--ease-standard` | `cubic-bezier(0.4, 0, 0.2, 1)` | Moving or resizing something already on screen |

## Ready-made animations (in `components/bundle.css`)

| Class | What it does | Use on |
| --- | --- | --- |
| `nx-anim-fade` | Opacity 0 → 1, `--dur-base` | Tooltips, overlays, images loading |
| `nx-anim-rise` | Fade + 8px up, `--dur-slow` | Cards, sections, list items, toasts |
| `nx-anim-pop` | Fade + scale 0.96 → 1, `--dur-base` | Menus, popovers, modals |
| `nx-anim-neon-on` | Neon flicker on, `--dur-hero` | The logo or hero headline, once per page load |
| `nx-anim-glow-pulse` | Soft glow breathing, 2.4s loop | One live indicator at most |

For staggered lists, set `style="--i: 0"`, `--i: 1` and so on on each item along with `nx-anim-rise`. The delay is `calc(var(--i) * var(--stagger))`.

## Interaction states

- **Buttons:** background and glow change over `--dur-fast` with `--ease-out`. On press (`:active`) they scale to 0.98. No movement on hover.
- **Cards:** on hover, the border shifts to `border-strong` over `--dur-fast`. Only the featured card glows, and its glow never animates.
- **Inputs:** the focus ring appears instantly (no transition), because focus must be visible right away.
- **Theme switch (dark ↔ light):** cross-fade `background-color` and `color` over `--dur-base`. Don't animate anything else.

## In Angular

Use the CSS classes for simple entrances. For enter and leave with `@angular/animations`, reuse the same values:

```ts
import { trigger, transition, style, animate } from '@angular/animations';

export const nxRise = trigger('nxRise', [
  transition(':enter', [
    style({ opacity: 0, transform: 'translateY(8px)' }),
    animate('320ms cubic-bezier(0.2, 0.8, 0.2, 1)', style({ opacity: 1, transform: 'none' })),
  ]),
  transition(':leave', [
    animate('240ms cubic-bezier(0.4, 0, 1, 1)', style({ opacity: 0, transform: 'translateY(4px)' })),
  ]),
]);
```
