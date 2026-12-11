# Nippi

Neon city at night. Nippi's look comes straight from its logo: a deep, almost-black night sky with violet and electric-blue light cutting through it, and a single magenta spark. The interface is dark-first and quiet. The neon is kept for the moments that matter, the way a skyline has a few lit windows rather than a wall of light.

## Brand principles

- **Dark first.** `bg` (Night, #07060F) is the default canvas. A light theme exists for documents, print and accessibility, but the brand lives in the dark.
- **Neon is earned.** Violet (`primary`) marks the main action. Cyan (`cyan`) marks the secondary path and small labels. Magenta (`magenta`) appears at most once per screen. Glow (`glow-primary`, `glow-cyan`) appears only on hover and on one featured card.
- **Sharp geometry.** The logo's N is built from straight edges and diagonal cuts. Corners stay small (`radius-md` for controls, `radius-lg` for cards). Avoid pills except for avatars and tags.
- **Readable over flashy.** Body text is always `text` or `text-muted` on `bg` or `surface`. Never set paragraphs in violet, blue or magenta.

## Color

| Role | Token | Dark | Light |
| --- | --- | --- | --- |
| Page | `bg` | #07060F | #F7F5FF |
| Card / input | `surface` | #120F24 | #FFFFFF |
| Menu / modal | `surface-raised` | #1C1736 | #EFEBFF |
| Main action | `primary` | #7C3AED | #7C3AED |
| Violet as text | `primary-text` | #A78BFA | #6D28D9 |
| Secondary neon | `cyan` | #22D3EE | #0E7490 |
| Logo blue | `blue` | #3B82F6 | #2563EB |
| Spark | `magenta` | #E879F9 | #A21CAF |

Usage rules:

- Primary buttons are `primary` with `on-primary` text (white, about 5.7:1). On hover, switch to `primary-hover` and add `glow-primary`.
- Links and violet inline text use `primary-text`, not `primary`. The darker `primary` doesn't reach 4.5:1 as text on Night.
- `cyan` is the focus color (`focus`) and the eyebrow color. Every interactive element shows a 2px `focus` outline with a 2px offset.
- Status colors (`success`, `warning`, `danger`) are for state only. They are never decoration.
- For the hero only, a brand gradient is allowed: `linear-gradient(135deg, #7C3AED, #3B82F6 55%, #22D3EE)`. Don't use it on buttons, cards or text.

## Typography

- **Display: Nippi Display**, the brand's own face, in Light (300), Regular (400) and Bold (700). It's wide and squared-off with flat terminals, the same geometry as the logo wordmark, and covers Spanish (á é í ó ú ñ ¿ ¡). The font files are in `fonts/`.
  - Bold: `display` and `h1`.
  - Regular: `h2`, `h3` and the uppercase `eyebrow`. Regular is already heavy, so it carries smaller headings well.
  - Light: `stat`, for big numbers.
- **Text: Inter** (400/500/600) for everything people read or click: paragraphs, buttons, inputs, tables. Nippi Display is too wide for running text or small UI labels, so keep it to 12px+ uppercase or 20px+ headings.
- **Mono: JetBrains Mono** for code and IDs.
- Inter and JetBrains Mono come from Google Fonts, which `components/bundle.css` imports. Nippi Display is self-hosted from `fonts/` (woff2).
- The `eyebrow` style is uppercase Nippi Display with 0.08em tracking, set in `cyan`, and sits above a heading. It is the only all-caps text in the system.
- Nippi Display has no 500 or 600 weight. Ask for 400 or 700 only, so the browser doesn't fake a bold.

## Space and shape

- Spacing runs on a 4px base: `space-1` (4) through `space-16` (64). Cards use `space-6` padding. Sections use `space-16` on desktop and `space-12` on mobile.
- Radii: `radius-sm` 4px (badges), `radius-md` 8px (buttons, inputs), `radius-lg` 12px (cards, modals), `radius-pill` (avatars only).
- Borders are 1px `border` on cards. Controls use `border-strong` so their edges reach 3:1.

## Logo

Seven versions live in **Assets → Logos**: five full logos and the N on its own. Pick by background and size:

| File | What it is | Use on |
| --- | --- | --- |
| `logo_glow.png` | Full color, neon city N, circle frame, with glow | `bg` (Night) only. Hero sections, splash screens, social banners. |
| `logo.png` | Full color, same as above without the glow | `bg` or `surface` (dark). The default for dark UI: headers, app icon, footers. |
| `NIPPI_logo_no_circle.png` | Full color N and wordmark, no circle | Dark backgrounds where the circle feels heavy: wide headers, merch, video intros. |
| `NIPPI_logo.svg` | One-color vector in Nippi violet (#5B2CCC), circle frame | Light backgrounds, documents, print, favicons. Scales to any size and is the master for production. |
| `NIPPI_logo_circle_solid_purple.png` | Raster of the one-color version | Light backgrounds where SVG isn't accepted (email, some social tools). |
| `NIPPI_N.png` | The full-color neon city N alone, transparent background | Dark backgrounds where the wordmark won't fit or the brand is already named: app icon on dark, avatars, loaders, small header marks. |
| `NIPPI_N.svg` | The N alone, one-color violet vector | Favicons, light backgrounds, app icons and anything under 48px. |

Rules:

- The full-color versions have a pale lavender wordmark and are built for dark. Don't put them on white or light photos, where the wordmark disappears.
- On light backgrounds use the one-color violet version. On dark it works too, but it reads dimmer than the full-color logo, so prefer `logo.png` there.
- Clear space: at least a quarter of the logo's width on every side. Minimum size: 32px for the circle versions, and below 48px switch to the N alone (`NIPPI_N.svg` or `NIPPI_N.png`).
- Don't recolor, stretch, rotate or add effects. The glow only exists in `logo_glow.png`, so don't add CSS glows to the other files.
- The logo violet #5B2CCC sits between `primary` (#7C3AED) and `primary-hover`. Use it only for the mark, not for UI.

## Iconography

Use outline icons with a 1.5–2px stroke, square caps and no fill (Lucide or Tabler both match). Icons take the color of the text next to them. Use `cyan` only for an active nav item.

## Voice

Short, confident and a little futuristic, never jokey. Use sentence case for buttons and headings ("Get started", not "Get Started"). Buttons start with a verb. Avoid exclamation marks.

## Using it in Angular

The components are plain CSS classes (`nx-btn`, `nx-card`, `nx-badge`, `nx-input`), so they drop straight into Angular templates or wrap cleanly in your own components:

1. Copy the token CSS variables (the page's generated `tokens.css`, which includes the `@font-face` rules) and `components/bundle.css` into `src/styles.scss`, and put the three `NippiDisplay-*.woff2` files in `src/assets/fonts/` (update the `@font-face` `src` paths to match).
2. Set the theme on the root element with `<html data-theme="dark">`, or use `light`.
3. Use the classes in templates, for example `<button class="nx-btn nx-btn--primary">Get started</button>`.


---

## Consuming this system (generated — do not edit)

Every path named below is under `project/` in this design system: read `project/api/tokens.md`, not `api/tokens.md`.

`components/bundle.js` defines `window.Nippi` (5 components); `components/bundle.css` is its stylesheet; `tokens.css` is every token as a CSS variable plus `@font-face` for the fonts. `components/bundle.css` reads its variables from `tokens.css`. The bundle needs react 18 (not packed in this system: bring your own copy) (`window.React`), react-dom 18 (not packed in this system: bring your own copy) (`window.ReactDOM`), loaded before it. Build any UI by mounting these components; never hand-build a control or draw an icon the system provides.

- **Standalone page:** inline `tokens.css` and `components/bundle.css` in a `<style>`, then the library files and `components/bundle.js` as classic scripts (a file containing `</style`, `</script` or `<!--` breaks an inline element: write the sequence `<\/style`, `<\/script` or `\x3C!--` in your copy, or load that file by URL).
- **Design canvas:** bring `tokens.css`, `components/bundle.css`, `components/bundle.js` and `components/index.d.ts` (for the editor’s props panel) onto the canvas in full, as the canvas type’s design-system components reference says (a server-side copy first where it offers one); in each artboard that uses this system, right after the `support.js` line, load `tokens.css` first, then the stylesheet, then the script; skip the library files (the artboard supplies React); mount with `<x-import component-from-global-scope="Nippi.<Comp>" …>`.
- **Slides deck, or any surface that cannot run the bundle:** tokens and fonts — the values are on `api/tokens.md`; the deck takes `tokens.json` by file path for its colour pickers, and fonts as “Fonts” below says.

Fonts: `tokens.css` loads each font from its file, by path.

- **Design canvas:** copy `fonts/NippiDisplay-Light.woff2`, `fonts/NippiDisplay-Regular.woff2` and `fonts/NippiDisplay-Bold.woff2` to the same paths under the canvas’s `project/ds/<folder>/` (`<folder>` is the folder you install this system under; `fonts/NippiDisplay-Light.woff2` lands on `project/ds/<folder>/fonts/NippiDisplay-Light.woff2`), in the same call that installs this system; the copy of `tokens.css` that each artboard links loads them from there. If the install’s reply leaves a font out, bring that font in as for any other page.
- **Slides deck:** for each family you use in the deck (`faces` holds at most the number of typefaces Slides’ `deck-files.md` gives), install its file with the system and name the path it lands on as that family’s `src` in `project/deck.json` `faces`, under the key in the Slides column. A deck takes a font as a file only under the rule in Slides’ `fonts.md` (no space or leading underscore in its path, for two): any other font, or one kept by id, is uploaded as `fonts.md` says.
- **Any other page:** one file per family is enough (below: the upright face nearest regular weight; bold and italic synthesize). Fetch it as the fetch column says (Artifact tool `read`, that id or path as `path`), upload it as an asset (`publish`, `file_path`, `asset:true`) and declare it with an `@font-face { font-family: "<family>"; src: url(<uploaded>) }` rule.

| family | file | fetch | CSS | Slides `faces` key |
| --- | --- | --- | --- | --- |
| Nippi Display | `fonts/NippiDisplay-Regular.woff2` (weight 400) | `read` the file with `project/` in front | `var(--font-display)` | `nippi-display` |

**Read, per thing:** a component’s props, parts and examples: `api/components/<Comp>.md`; token values: `api/tokens.md`; stored assets and their paths: `api/assets/<Group>.md`. After this README, fetch the cards and fonts you need in ONE message as parallel calls — none depends on another.

**Two rules.** Before you use a thing — a component, a token group, an icon, an asset — read its card from the index below; a value you did not read from a card is a guess. `tokens.json`, `manifest.json`, `components/index.d.ts` and `design-system.json` are sources for tools: hand them over. `components/<Comp>/README.md` and `assets/<Group>/README.md` are the long-form second read a card links to; `SKILL.md` and `artifact-type/` beside them are authoring guidance, not needed to consume the system.

## Index (generated — do not edit)

**Tokens**

- `api/tokens.md` — Every token: surface, text, fill, border, palette, type, spacing, radius, shadow. (12.6k)

**Icons and assets**

- `api/assets/Logos.md` — 7 files, by asset id. (2.0k)

**Guidelines** (the rest of this brand book, a file each)

- `Motion.md`

**Components** (`api/components/<Comp>.md`, 5)

- **Actions**: `Button` — Buttons trigger actions: primary for the single main action, secondary (cyan outline) for the alternative path, ghost for low-emphasis actions, danger for dest…
- **Containers**: `Card` — Cards group one idea (a feature, a project, a result) on surface with a 1px border and radius-lg corners
- **Feedback**: `Badge` — Badges label status or category with an outlined chip in one brand or status color
- **Forms**: `Input` — Text inputs collect short values, wrapped in an nx-field that holds the label, the control, and a hint or error
- **Foundations**: `Motion` — Ready-made entrance and neon animations, driven by the motion variables in components/bundle.css (durations --dur-*, curves --ease-*, --stagger)
