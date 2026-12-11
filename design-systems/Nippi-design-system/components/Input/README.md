# Input

Text inputs collect short values, wrapped in an `nx-field` that holds the label, the control, and a hint or error.

- Markup: `<label class="nx-field"><span class="nx-field__label">Email</span><input class="nx-input" placeholder="name@nippi.dev"><span class="nx-field__hint">We'll never share it.</span></label>`.
- The border uses `border-strong` (3:1 on `surface`). Focus shows a 2px `focus` (cyan) outline.
- Errors: set `aria-invalid="true"` on the input and swap the hint for `nx-field__error` text that says what to fix.
- The consumer provides the label (always visible, never placeholder-only) and the validation messages. In Angular, bind `aria-invalid` to the control's `invalid && touched` state.
