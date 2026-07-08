# Design System Document

## 1. Overview & Creative North Star

### The Creative North Star: "The Ethereal Laboratory"
This design system rejects the cluttered, "dashboard-heavy" aesthetics of legacy scientific software. Instead, it adopts the persona of a high-end digital curator. The goal is to transform complex metabolite data into an experience that feels like an editorial spread in a prestigious medical journal. 

We achieve a "High-End Editorial" feel through:
*   **Intentional Asymmetry:** Utilizing a wide-screen layout where the sidebar acts as a weighted anchor to a fluid, spacious content area.
*   **Atmospheric Depth:** Moving away from rigid grids toward layered, translucent surfaces that suggest a sophisticated, multi-dimensional data environment.
*   **The "Quiet" Interface:** Maximizing whitespace to reduce cognitive load, ensuring that the scientific data remains the undisputed protagonist of the screen.

---

## 2. Colors & Tonal Logic

The palette is rooted in deep intellectualism. Deep Purple provides the "Academic Gravity," while Soft Lavender and extensive Whitespace provide "Aerated Clarity."

### The "No-Line" Rule
**Explicit Instruction:** Do not use 1px solid borders to define sections. Traditional borders create visual noise that cheapens the interface. 
*   **Boundary Definition:** Separate sections exclusively through background color shifts. For example, a `surface_container_low` sidebar should sit against a `surface` background. 
*   **Logical Transitions:** Use the contrast between `surface_container` tiers to denote functional changes.

### Surface Hierarchy & Nesting
Treat the UI as a series of physical layers—like stacked sheets of frosted glass.
*   **Base:** `surface` (#fef7ff)
*   **Structural Containers:** Use `surface_container_low` for large background areas.
*   **Interactive Cards:** Use `surface_container_lowest` (Pure White) to make data "pop" forward.
*   **Nesting:** An inner data table should reside on `surface_container_high` to provide a subtle "recessed" look within a main content block.

### The "Glass & Gradient" Rule
To elevate the experience beyond a standard flat UI:
*   **Backdrop Blur:** Use semi-transparent `surface_variant` with a 20px-30px backdrop-blur for floating overlays or modal headers.
*   **Signature Gradients:** Apply a subtle linear gradient from `primary` (#630ed4) to `primary_container` (#7c3aed) on primary CTAs and key data highlights. This adds a "soul" and liquid-like quality to the metabolite interactions.

---

## 3. Typography

The system utilizes **Inter** as a singular, powerhouse typeface. The sophistication comes from the contrast in scale rather than a mix of fonts.

*   **Display (lg/md):** Reserved for high-level screening summaries. These should have a slight negative letter-spacing (-0.02em) to feel authoritative and tight.
*   **Headline (sm/md):** Used for section titles. These act as the "Editorial Headers" and should be paired with generous bottom margins to allow the content to breathe.
*   **Body (md/lg):** Optimized for long-form data reading. Line height must be set to 1.5–1.6 for maximum scientific legibility.
*   **Label (sm/md):** Strictly for metadata and button text. Use `on_surface_variant` (#4a4455) to de-emphasize technical labels relative to primary data values.

---

## 4. Elevation & Depth

We convey hierarchy through **Tonal Layering** rather than traditional structural lines.

*   **The Layering Principle:** Depth is achieved by stacking. A `surface_container_lowest` card on a `surface_container_low` section creates a soft, natural lift.
*   **Ambient Shadows:** For floating elements (like active metabolite detail panels), use an extra-diffused shadow:
    *   *Blur:* 40px–60px.
    *   *Opacity:* 4%–8%.
    *   *Color:* Use a tinted version of `primary` (#630ed4) instead of grey to simulate light passing through purple-tinted glass.
*   **The "Ghost Border" Fallback:** If a border is required for accessibility, use the `outline_variant` token at **15% opacity**. Never use a 100% opaque border.

---

## 5. Components

### Buttons
*   **Primary:** Capsule-shaped (`rounded-full`), using the signature purple gradient.
*   **Secondary:** Ghost-style. No background, no border; use `primary` text with a subtle `surface_container_high` hover state.
*   **Action Chips:** Use `secondary_container` for selected states and `surface_container_highest` for unselected. Corners should be `md` (1.5rem) to maintain the organic feel.

### Sidebar & Navigation
*   **Sidebar:** A fixed width, high-utility zone using `surface_container_low`. 
*   **Tabs:** Organized, minimalist tabs. Indicate the active state with a `primary` pill-shaped underline rather than a boxed-in "tab" look.

### Input Fields & Data Entry
*   **Structure:** No heavy boxes. Use `surface_container_highest` as the background with a `sm` (0.5rem) rounded corner.
*   **Status Accents:** 
    *   **Error:** Use `error` (#ba1a1a) for invalid metabolite ranges.
    *   **Functional Blue:** Use `tertiary` (#004ba4) for active screening processes or "Processing" states.

### Cards & Lists
*   **The Divider Prohibition:** Forbid the use of divider lines in lists. Use vertical white space (32px–48px) to separate distinct research nodes. 
*   **Nesting:** Place metabolite detail cards on `surface_container_lowest` to give them a "lifted" importance.

---

## 6. Do’s and Don’ts

### Do:
*   **Do** use overlapping elements. A data visualization that slightly overlaps a sidebar creates a high-end, custom-built feel.
*   **Do** use `display-lg` typography for single, impactful data points (e.g., a "Confidence Score").
*   **Do** utilize `surface_tint` at very low opacities (2-5%) over large white areas to maintain the "Lavender" brand warmth.

### Don't:
*   **Don't** use black (#000000) for text. Always use `on_surface` (#1d1a24) to keep the contrast "academic" rather than "stark."
*   **Don't** use standard 4px or 8px corners. Only use the Roundedness Scale (`DEFAULT` 1rem or `md` 1.5rem) to ensure a soft, premium feel.
*   **Don't** crowd the layout. If you feel a section is too small, increase the padding rather than adding a border.