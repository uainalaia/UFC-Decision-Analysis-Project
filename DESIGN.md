---
name: MMA Decision Lab
description: Design system for the English guided web edition
colors:
  action: "#fac37d"
  action-hover: "#ffd59e"
  action-text: "#23180d"
  accent: "#894412"
  accent-deep: "#71380e"
  wash: "#f5e6d7"
  opponent: "#a9c8ec"
  grappling: "#2d617f"
  balanced: "#306b5a"
  paper: "#eef1f5"
  sheet: "#fbfcfe"
  white: "#ffffff"
  ink: "#161a21"
  muted: "#495361"
  line: "#d7dde5"
  dark: "#111316"
  dark-soft: "#caccd3"
typography:
  display:
    fontFamily: "Plex Condensed, Plex, sans-serif"
    fontSize: "clamp(2.8rem, 5.5vw, 4.7rem)"
    fontWeight: 700
    lineHeight: 0.99
    letterSpacing: "-0.026em"
  headline:
    fontFamily: "Plex Condensed, Plex, sans-serif"
    fontSize: "clamp(1.65rem, 3vw, 2.45rem)"
    fontWeight: 700
    lineHeight: 1.09
    letterSpacing: "-0.026em"
  title:
    fontFamily: "Plex, Arial, sans-serif"
    fontSize: "1.15rem"
    lineHeight: 1.28
  body:
    fontFamily: "Plex, Arial, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Plex, Arial, sans-serif"
    fontSize: "0.87rem"
    fontWeight: 600
rounded:
  control: "7px"
  photo-pair: "12px"
  surface: "14px"
spacing:
  compact: "8px"
  regular: "16px"
  panel: "22px"
  section: "28px"
components:
  button-primary:
    backgroundColor: "{colors.action}"
    textColor: "{colors.action-text}"
    rounded: "{rounded.control}"
    height: "44px"
    padding: "8px 15px"
  button-primary-hover:
    backgroundColor: "{colors.action-hover}"
  button-secondary:
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    height: "44px"
    padding: "8px 15px"
  sheet:
    backgroundColor: "{colors.sheet}"
    rounded: "{rounded.surface}"
    padding: "{spacing.panel}"
  portrait-pair:
    rounded: "{rounded.photo-pair}"
  branch-selected:
    backgroundColor: "{colors.wash}"
    textColor: "{colors.accent-deep}"
    rounded: "{rounded.control}"
    height: "42px"
    padding: "6px 8px"
  baseline:
    backgroundColor: "{colors.dark}"
    textColor: "{colors.sheet}"
    rounded: "{rounded.surface}"
---

# Design System: MMA Decision Lab

## Overview

**Creative North Star: "The sports wire contact sheet"**

A dark masthead and paired fighter portraits put the matchup in view. Desaturated photographs, compact labels, and amber and blue corner markers keep the fighter identities clear. The places where users choose settings, inspect evidence, and compare results sit on a cool near-white canvas.

Condensed IBM Plex gives the match and chapter titles a clear hierarchy. Regular-width IBM Plex supports controls, short explanations, and data. The analysis opens with the conclusion and interval comparison, followed by the operations that explain them.

**Key Characteristics:**

- Paired subject photography with text identities and a text-led fallback.
- Cool analysis surfaces with thin rules and compact controls.
- Data visuals with labeled numerical readings.

## Colors

### Primary

- **Action amber** (`action`, `action-hover`, `action-text`) identifies primary buttons. Amber also marks the focal fighter and emphasizes the baseline value.
- **Deep amber** (`accent`, `accent-deep`, `wash`) marks current stages, selected branches, light-surface focus and links. The main striking series uses deep amber.

### Secondary

- **Opponent blue** (`opponent`) identifies the opponent in the portrait pair. **Grappling blue** (`grappling`) carries the grappling series.

### Tertiary

- **Balanced green** (`balanced`) carries the balanced series.

### Neutral

- **Cool paper and sheet** (`paper`, `sheet`) distinguish the workspace from controls and analysis panels.
- **Ink, muted ink and rule** (`ink`, `muted`, `line`) support reading, supporting text and boundaries.
- **Near black and soft gray** (`dark`, `dark-soft`) ground the masthead, baseline and selected plan.

**The Labeled Series Rule.** Pair each chart color with a plan or category name and provide the selected value as text.

## Typography

IBM Plex Sans Condensed Bold (700) is self-hosted and used for the matchup title, fighter names, chapter headings, and the verdict. The matchup title scales from 2.8rem to 4.7rem on the main layout. Fighter names use uppercase, with a smaller first name above the surname when present.

Self-hosted IBM Plex Sans Regular (400) and SemiBold (600) support body text, controls and data. Keep most long prose within 68 characters per line. Tables, numeric outputs and calculation rows use tabular numerals.

## Layout

The main frame is capped at 1200px with up to 32px side gutters. On large screens the portrait pair and matchup controls occupy the same width. The comparison and decision tree chapters use the full content column. Other chapters place a shorter introduction beside a wider analysis column.

- At 960px, the side gutters become 22px, all chapter introductions stack above the analysis, and the matchup fields wrap.
- At 700px, the side gutters become 14px. Journey labels sit below their numbers. Portraits stay side by side with smaller type. Fighter selectors fill the form width while weight class and rounds remain paired. The comparison and its detail disclosures become single-column.
- At 465px, the tree and sensitivity internals stack, and the sensitivity plot uses a wider aspect ratio.

## Elevation & Depth

Cool tonal surfaces and one-pixel rules separate areas in the analysis. A dark gradient over each photo keeps the names readable across crops. Keyboard focus uses a 3px outline with a 4px offset. The outline is deep amber on light surfaces and action amber on the masthead and swap control.

Button, preset and swap hover transitions use 150ms with the same easing. The press feedback scales to 0.98 over 120ms on fine pointers with hover support. The transform is absent with keyboard-visible focus and disabled along with the transitions under reduced motion.

## Shapes

Use 14px corners for analysis panels, 12px corners for the outer portrait pair, and 7px corners for standard controls. The swap control and numbered markers are circular. The heatmap uses square cells with an outlined selection.

## Components

### Portrait pair

Give each fighter a name and labeled role. Use a per-photo crop and bottom scrim. The swap control straddles the portrait seam. When no photo is available, show initials on the same dark panel with **Photo unavailable** and preserve the name and role. Keep source and license links in **Photo credits**. The asset list and credits live in the [web design brief](docs/WEB_DESIGN_BRIEF.md).

### Buttons, fields and presets

Use amber fill and dark text for the primary action. Give secondary buttons a thin outline. Standard buttons and fields use a 44px minimum target height. Featured bout presets use a pressed state with a cool fill and border. Preserve native selects, range inputs and disclosures.

### Journey and analysis chapters

The current journey step has a deep amber underline and filled number. Steps requiring information remain disabled until their prerequisites are satisfied. In Analysis, short links jump to the comparison, baseline, decision tree, Monte Carlo, and sensitivity sections.

### Comparison and status

Show the modeled mean and central 95% interval per strategy, with the numerical values below each interval track. Pair the verdict with its robustness status. Use labeled **Pass** and **Fail** marks and keep the check details available.

### Calculation tree, distributions and sensitivity

Show the selected plan above its weighted response buttons. Use a warm wash and deep amber border on the selected branch. Its panel exposes the numerical operations and expected utility. The histogram uses a single plan color and has a frequency table. The sensitivity heatmap pairs the selected cell outline with two labeled range controls and a text summary.

## Do's and Don'ts

- Do keep the fighter names visible above the matchup controls.
- Do give every portrait a source and license or use the initials fallback.
- Do pair a modeled mean with its uncertainty and robustness status.
- Do keep a labeled numerical reading available for visual comparisons.
- Don't use color as the only indication of a series, state or conclusion.
- Don't present the largest average as a robust recommendation without the displayed checks.
