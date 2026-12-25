---
name: "Shisir Editorial"
description: "Minimalist editorial design system built for focused long-form reading, clear typographic hierarchy, and distraction-free portfolio presentation."
---

## Overview

**Shisir Editorial** is a minimalist, content-first design system crafted for **Shisir Adhikari**—an AI Intern and BSc. CSIT student specializing in Retrieval-Augmented Generation (RAG), machine learning, networking, and cybersecurity.

Inspired by classic editorial journals and technical monographs, the system strips away decorative clutter to prioritize reading comfort, scannable hierarchy, and low cognitive load. The interface pairs warm stone paper surfaces with deep slate-teal ink and muted rust accents, supporting both light-first archival reading and an optional low-glare dark mode.

## Colors

The palette pairs warm archival stone (`#FAF9F6`) with deep slate-teal (`#003A3E` / `#0F5257`) for primary ink and interactive anchors, and muted terracotta-rust (`#A73923`) for restrained editorial accents. Every foreground-background pair meets WCAG AA contrast (≥ 4.5:1 for body text, ≥ 3:1 for large text and UI controls).

- **Primary:** Deep slate-teal for primary actions, active reading indicators, and key links.
- **Secondary:** Muted rust for subtle editorial tags, active highlights, and status accents.
- **Surface & Neutral:** Warm stone paper in light mode and deep charcoal-neutral in dark mode (never pure `#000000`) to prevent halation during long reading sessions.

```yaml
colors:
  success: "#1B6B46"
  light:
    primary: "#003A3E"
    on-primary: "#FFFFFF"
    primary-container: "#0F5257"
    on-primary-container: "#89C4C9"
    secondary: "#A73923"
    on-secondary: "#FFFFFF"
    secondary-container: "#FD795D"
    on-secondary-container: "#701101"
    tertiary: "#50290C"
    on-tertiary: "#FFFFFF"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000A"
    background: "#FAF9F6"
    on-background: "#1B1C1A"
    surface: "#FAF9F6"
    surface-dim: "#DBDAD7"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F4F3F0"
    surface-container: "#EFEEEB"
    surface-container-high: "#E9E8E5"
    surface-container-highest: "#E3E2DF"
    on-surface: "#1B1C1A"
    surface-variant: "#DBE4E5"
    on-surface-variant: "#404849"
    outline: "#707979"
    outline-variant: "#BFC8C9"
  dark:
    primary: "#96D0D6"
    on-primary: "#00363A"
    primary-container: "#0F5257"
    on-primary-container: "#89C4C9"
    secondary: "#FFB4A4"
    on-secondary: "#640D00"
    secondary-container: "#86220E"
    on-secondary-container: "#FF9A85"
    tertiary: "#F8B991"
    on-tertiary: "#4D2609"
    error: "#FFB4AB"
    on-error: "#690005"
    error-container: "#93000A"
    on-error-container: "#FFDAD6"
    background: "#121412"
    on-background: "#E3E2DF"
    surface: "#121412"
    surface-dim: "#121412"
    surface-container-lowest: "#0D0F0D"
    surface-container-low: "#1B1C1A"
    surface-container: "#1F201E"
    surface-container-high: "#292A29"
    surface-container-highest: "#343533"
    on-surface: "#E3E2DF"
    surface-variant: "#404849"
    on-surface-variant: "#BFC8C9"
    outline: "#899293"
    outline-variant: "#404849"
```

## Typography

Typography establishes the entire visual hierarchy. **Merriweather Sans** provides crisp, legible humanist structure for headings, navigation, and UI labels; **Newsreader** delivers comfortable, high-craft editorial serif readability for long-form body copy and project narratives; **Source Code Pro** handles technical stack tags, metadata, and tabular figures.

```yaml
typography:
  display-lg:
    fontFamily: "Merriweather Sans"
    fontSize: 42px
    fontWeight: 700
    lineHeight: 50px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Merriweather Sans"
    fontSize: 30px
    fontWeight: 700
    lineHeight: 38px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Merriweather Sans"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Merriweather Sans"
    fontSize: 22px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: 0px
  title-lg:
    fontFamily: "Merriweather Sans"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 26px
    letterSpacing: 0px
  title-md:
    fontFamily: "Merriweather Sans"
    fontSize: 15px
    fontWeight: 600
    lineHeight: 22px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Newsreader"
    fontSize: 19px
    fontWeight: 400
    lineHeight: 30px
    letterSpacing: 0px
  body-md:
    fontFamily: "Newsreader"
    fontSize: 17px
    fontWeight: 400
    lineHeight: 28px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Merriweather Sans"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Merriweather Sans"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "Merriweather Sans"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.2px
  label-sm:
    fontFamily: "Source Code Pro"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.2px
```

## Layout & Spacing

The layout uses a **centered single-column reading container** (`max-w-3xl` / `720px` default, toggleable between comfortable `640px` and wide `820px`) on desktop, with generous horizontal whitespace and clear vertical separation between sections. On tablet (`768px`) and mobile (`390px`), horizontal margins contract cleanly and navigation simplifies without horizontal overflow. A strict `4px`/`8px` base grid governs all spacing.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 48px
  page-margin: 24px
```

## Elevation & Depth

Hierarchy is conveyed through **tonal surface shifts and crisp hairline borders (`1px`)** rather than drop shadows or glassmorphism. Primary content sits directly on the page surface; secondary callouts, project cards, and newsletter blocks step subtly to `surface-container-low` with a `1px` `outline-variant` border. No heavy shadows, no backdrop blurs, and no decorative gradients.

## Shapes

Crisp editorial geometry: small `4px` corners for tags and inputs, `6px` default for buttons and controls, `8px` for project and related-reading cards, and `9999px` reserved strictly for the reading progress bar and subtle status pills.

```yaml
rounded:
  sm: 4px
  DEFAULT: 6px
  md: 8px
  lg: 12px
  full: 9999px
```

## Motion & Micro-interaction

Motion is understated and functional. Hover, focus, and theme-switch transitions resolve within `120ms` to feel immediate without distracting from reading. Reading progress bar updates smoothly as the user scrolls. Honours `prefers-reduced-motion` and animates only `opacity`, `color`, and `transform`.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 220ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tone of voice:** Direct, thoughtful, and technically grounded. Avoids marketing hype ("revolutionizing", "seamlessly", "cutting-edge").
- **Capitalisation:** Sentence case for headings, buttons, and navigation links; uppercase reserved only for tiny monospaced category labels if needed.
- **Button and action labels:** Clear verb phrases (`Copy profile link`, `Subscribe to updates`, `Read case study`), never generic `Submit` or `OK`.
- **Feedback states:** Newsletter subscription and copy-link actions provide immediate, inline confirmation and accessible status announcements.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Chip** → `@components/chip.html` — `chip-action`, `chip-input`, `chip-with-icon`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Typography** → `@components/typography.html` — `typography-display`, `typography-body`, `typography-label`
