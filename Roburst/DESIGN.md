# Adcker — Style Reference
> Giant brutalist poster on warm museum paper

**Theme:** light

Source measurements are normalized; roles and recommendations are interpreted. Font summary lists are independent, not paired by position. HTML examples are reconstructions, not source components.

Adcker operates as a typographic monolith: one warm cream canvas, one near-black ink, and display type so large it becomes architecture. The entire interface runs on the tension between oversized editorial headlines and whisper-quiet metadata, with no chromatic accents to soften the impact. Every visual decision is editorial — this reads like the opening spread of a print magazine, not a software product. The 0% colorfulness is deliberate: chromatic color would dilute the authority that sheer typographic scale already provides. The only non-text element that breaks the monochrome spell is a single candid photograph literally embedded inside the headline, treating the image as punctuation rather than decoration.

## Tokens — Colors

| Name | Value | Token | Role |
|------|-------|-------|------|
| Ink Black | `#191919` | `--color-ink-black` | All text, headlines, borders, link colors — the sole foreground color in the entire system. Near-black rather than pure black adds warmth that harmonizes with the cream canvas |
| Bone Canvas | `#efedea` | `--color-bone-canvas` | Page background, card surfaces, nav bar — the warm off-white ground that makes the near-black ink read with high contrast (15.1:1 AAA) without feeling harsh or clinical |
| Stone Veil | `#e3e1de` | `--color-stone-veil` | Subtle surface variation against Bone Canvas — used sparingly for secondary panels or section backgrounds to create depth without introducing color |

## Tokens — Typography

### nhm — Primary type system spanning body (16-21px) to extreme display (173-185px). Weight 400 carries both the whisper-quiet metadata and the 185px display headlines — the system trusts the scale to create hierarchy rather than reaching for bold weights. Letter-spacing tightens aggressively to -0.05em at display sizes to prevent the large counters from feeling airy. · `--font-nhm`
- **Substitute:** Neue Haas Grotesk, Inter, Helvetica Neue
- **Weights:** 400, 700
- **Sizes:** 16, 21, 173, 185
- **Line height:** 0.78, 1.00, 1.10, 1.20
- **Letter spacing:** -0.8px at 16px, -1.05px at 21px, -8.65px at 173px, -9.25px at 185px

### psl — Mid-scale display for subheadings and section titles. Sits between body text and the extreme display tier, carrying -0.015em tracking for controlled density at smaller display sizes. · `--font-psl`
- **Substitute:** Inter, Söhne
- **Weights:** 400
- **Sizes:** 34, 69
- **Line height:** 1.00, 1.20
- **Letter spacing:** -0.51px at 34px, -1.035px at 69px

### psr — Body text alternative at 21px with normal tracking — used for longer-form passages where the tighter nhm spacing would feel constrained. · `--font-psr`
- **Substitute:** Inter, system-ui
- **Weights:** 400
- **Sizes:** 21
- **Line height:** 1.00
- **Letter spacing:** normal

### Kumbh Sans — Alternate display family at extreme sizes, sharing the same -0.05em tracking and tight 0.78-0.80 line-height as nhm. Provides a geometric counterpoint to nhm's neo-grotesque character for typographic variation within display lockups. · `--font-kumbh-sans`
- **Substitute:** Kumbh Sans (Google Fonts)
- **Weights:** 400
- **Sizes:** 173, 185
- **Line height:** 0.78, 0.80
- **Letter spacing:** -8.65px at 173px, -9.25px at 185px

### Type Scale

| Role | Family | Weight | Size | Line Height | Letter Spacing | Token |
|------|--------|--------|------|-------------|----------------|-------|
| caption | — | — | 16px | 1.2 | -0.8px | `--text-caption` |
| body | — | — | 21px | 1 | -1.05px | `--text-body` |
| subheading | — | — | 34px | 1 | -0.51px | `--text-subheading` |
| heading | — | — | 69px | 1 | -1.035px | `--text-heading` |
| display | — | — | 173px | 0.78 | -8.65px | `--text-display` |
| display-lg | — | — | 185px | 0.8 | -9.25px | `--text-display-lg` |

## Tokens — Spacing & Shapes

**Base unit:** 4px
**Density:** compact

### Spacing Scale

| Name | Value | Token |
|------|-------|-------|
| 4 | 4px | `--spacing-4` |
| 8 | 8px | `--spacing-8` |
| 20 | 20px | `--spacing-20` |
| 24 | 24px | `--spacing-24` |
| 32 | 32px | `--spacing-32` |
| 112 | 112px | `--spacing-112` |
| 200 | 200px | `--spacing-200` |

### Border Radius

| Element | Value |
|---------|-------|
| tags | 0px |
| cards | 0px |
| inputs | 0px |
| buttons | 0px |

### Layout

- **Page max-width:** 1400px
- **Section gap:** 200px
- **Card padding:** 32px
- **Element gap:** 8px

## Do's and Don'ts

### Do
- Use display sizes exclusively at 173px or 185px (or scaled down responsively)
- Maintain line-height 0.78-0.80 for display type
- Set letter-spacing to -0.05em on display text
- Keep all text weight 400 unless explicitly calling for 700 weight
- Let Bone Canvas (#efedea) serve as both background and surface

### Don't
- Never introduce chromatic colors, brand accents, or semantic state colors
- Never apply border-radius to any element — all corners are sharp (0px)
- Never use shadows, glows, or elevation effects — completely flat
- Never use filled CTA buttons — interactive elements are text links with underlines
