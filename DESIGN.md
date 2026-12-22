---
name: Earnskeep
description: A crop trial seen from above, where every real run is a plant and the verdict stands between two plots.
colors:
  sun: "#ffc21f"
  soil: "#3a1d10"
  leaf: "#1d5b34"
  grass: "#2f7a45"
  sky: "#cfe8f3"
  white: "#ffffff"
  furrow: "#522b19"
  pale-leaf: "#d9efc9"
  straw: "#f3dcc4"
  code-cream: "#fff3e2"
  mound: "#6d3d24"
  helps-green: "#1d7a3d"
  hurts-red: "#b3341a"
typography:
  display:
    fontFamily: "Hepta Slab, Georgia, serif"
    fontSize: "clamp(2.45rem, 6.1vw, 5.6rem)"
    fontWeight: 800
    lineHeight: 0.98
    letterSpacing: "-0.025em"
  headline:
    fontFamily: "Hepta Slab, Georgia, serif"
    fontSize: "clamp(1.9rem, 4.2vw, 3.4rem)"
    fontWeight: 700
    lineHeight: 1.08
    letterSpacing: "-0.025em"
  verdict:
    fontFamily: "Hepta Slab, Georgia, serif"
    fontSize: "clamp(2.2rem, 3.7vw, 3.4rem)"
    fontWeight: 800
    lineHeight: 0.98
    letterSpacing: "-0.035em"
  title:
    fontFamily: "Hepta Slab, Georgia, serif"
    fontSize: "1.45rem"
    fontWeight: 650
    lineHeight: 1.2
    letterSpacing: "-0.015em"
  reply:
    fontFamily: "Hepta Slab, Georgia, serif"
    fontSize: "1.3rem"
    fontWeight: 550
    lineHeight: 1.4
    letterSpacing: "-0.01em"
  plot-label:
    fontFamily: "Hepta Slab, Georgia, serif"
    fontSize: "1.2rem"
    fontWeight: 650
    lineHeight: 1.2
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Atkinson Next, system-ui, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 400
    lineHeight: 1.55
  body-large:
    fontFamily: "Atkinson Next, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 400
    lineHeight: 1.55
  small:
    fontFamily: "Atkinson Next, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.55
  code:
    fontFamily: "Atkinson Mono, ui-monospace, monospace"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  stake: "0.3rem"
  inset: "0.35rem"
  block: "0.5rem"
  round: "50%"
spacing:
  edge: "clamp(1.25rem, 4.5vw, 4.5rem)"
  field-gap: "clamp(4.5rem, 9vw, 8rem)"
  column-gap: "clamp(2rem, 5vw, 5rem)"
components:
  copy-command:
    backgroundColor: "{colors.soil}"
    textColor: "{colors.white}"
    rounded: "{rounded.block}"
  copy-command-button:
    backgroundColor: "{colors.sun}"
    textColor: "{colors.soil}"
    rounded: "{rounded.inset}"
    padding: "0.5rem 1rem"
  copy-command-button-hover:
    backgroundColor: "{colors.white}"
  switch-button:
    backgroundColor: "{colors.leaf}"
    textColor: "{colors.white}"
    rounded: "{rounded.block}"
    padding: "0.5rem 1.1rem"
  switch-button-selected:
    backgroundColor: "{colors.sun}"
    textColor: "{colors.soil}"
  plot-stake:
    backgroundColor: "{colors.pale-leaf}"
    textColor: "{colors.soil}"
    typography: "{typography.plot-label}"
    rounded: "{rounded.stake}"
    padding: "0.35rem 0.7rem"
  step-button:
    textColor: "{colors.soil}"
    rounded: "{rounded.round}"
    size: "3.25rem"
  step-button-hover:
    backgroundColor: "{colors.soil}"
    textColor: "{colors.sky}"
  outcome-block:
    backgroundColor: "{colors.soil}"
    textColor: "{colors.white}"
    rounded: "{rounded.block}"
    padding: "1.3rem 1.5rem"
  code-block:
    backgroundColor: "{colors.soil}"
    textColor: "{colors.code-cream}"
    typography: "{typography.code}"
    rounded: "{rounded.block}"
    padding: "1.4rem 1.5rem"
---

# Design System: Earnskeep

## Overview

**Creative North Star: "The Crop Trial"**

Earnskeep looks like a planted field seen from above. Two strips of the same soil differ in one thing, and the reader counts what grew. Color comes in whole flat regions that run edge to edge: sunflower yellow, turned soil, two greens, pale leaf and pale sky. Regions meet at hard horizontal seams.

Heavy slab headings speak loudly and plainly. A highly legible sans carries the explanation. The evidence is drawn, not decorated: a sunflower in bloom is a run that passed, a dead stalk is a run that failed, and choosing either opens the actual reply.

Motion belongs to the plants. They grow in run order when a trial is planted, the verdict wipes in just after, and everything else stays almost still.

**Key Characteristics:**
- Full-bleed fields of flat color, one per section
- Strictly mirrored plots around a central path
- Plants as data, one plant for one real run
- Heavy slab headings with tight tracking
- No shadows; soil-brown blocks carry commands, code and results

## Colors

A sunlit farm palette used at full strength, with soil brown doing the work that black would do elsewhere.

### Primary
- **Sunflower** (`sun`): the page ground, the opening and the closing. On dark fields it marks the selected or active thing: the chosen switch, the copy button, the picked plant's mound, a lead phrase.
- **Turned Soil** (`soil`): all text on light fields, rules and outlines, the plots, and every solid block that holds a command, code or result.

### Secondary
- **Deep Leaf** (`leaf`): the reply panel, unselected switches and the limits field.
- **Path Grass** (`grass`): the trial's surround and the strip the verdict stands on.

### Tertiary
- **Pale Sky** (`sky`): the field for planning a test.
- **Helps Green** (`helps-green`) and **Hurts Red** (`hurts-red`): the words "Helps" and "Hurts" where the answers are defined, on pale leaf only. "Can't tell" stays soil brown.

### Neutral
- **White** (`white`): text on soil, leaf and grass.
- **Furrow** (`furrow`) and **Mound** (`mound`): plowed lines across a plot, and the earth under each plant.
- **Pale Leaf** (`pale-leaf`): plot stakes, quieter text on deep leaf, and the switch's hover outline.
- **Straw** (`straw`) and **Code Cream** (`code-cream`): secondary text on soil, and code on soil.

### Named Rules
**The Whole Field Rule.** A section owns one flat color from edge to edge. Color is never a tint behind a card.

**The Soil Not Black Rule.** Text and dark blocks use turned soil. The only black in the build is the video's own letterbox.

**The Bloom And Stalk Rule.** Pass and fail differ in shape and height first, color second, and each plant's result is in its accessible name.

## Typography

**Display Font:** Hepta Slab (with Georgia, serif)
**Body Font:** Atkinson Hyperlegible Next, loaded as "Atkinson Next" (with system-ui, sans-serif)
**Label/Mono Font:** Atkinson Hyperlegible Mono, loaded as "Atkinson Mono" (with ui-monospace, monospace)

**Character:** Blocky, sun-baked slab against an open, unusually readable sans. All three are self-hosted variable fonts.

### Hierarchy
- **Display** (800, fluid to 5.6rem, 0.98): the one page headline.
- **Headline** (700, fluid to 3.4rem, 1.08): one per field. Balanced wrapping.
- **Verdict** (800, fluid to 3.4rem, 0.98): the answer on the path. The answer definitions use a close relative at weight 750.
- **Title** (650, 1.45rem, 1.2): a step or an install route.
- **Reply** (550, 1.3rem, 1.4): Claude's real words, up to 42em. Drops to 1.1rem on narrow screens.
- **Plot label** (650, 1.2rem, 1.2): the stake naming a plot.
- **Body** (400, 1.125rem, 1.55): explanation, usually held to 32–36em. Lists and definitions step up to the large size, up to 44em.
- **Small** (400, 1rem, 1.55): run labels, method notes and the reason under a verdict.
- **Code** (400, 1rem, 1.6): commands, task files and terminal output. Inline code is 0.93em.

### Named Rules
**The Slab Speaks Rule.** Hepta Slab carries headings, verdicts, counts, quoted replies and lead phrases. Atkinson carries everything that explains them.

**The Tighter When Bigger Rule.** Slab tracking runs from -0.01em at label size to -0.035em on verdicts. The page headline stops at -0.025em so its serifs don't fuse.

## Layout

Fields stack vertically and bleed to both edges; their content shares one fluid side margin (`edge`) and has no fixed maximum width. Standard fields use the generous `field-gap` above and below. The trial is denser, so all twelve plants read as one picture.

Inside a field, content sits in two columns, equal or weighted toward the evidence at 1:1.35 to 1:1.6. The opening reverses that and gives the headline 1.5fr to 1fr. The trial is a mirror: plot, path, plot, with the path at `clamp(13rem, 20vw, 18rem)`. Labels on the right-hand plot align right to complete the reflection.

At 64rem and below, code samples stack under their text. At 52rem and below, text columns stack, but the two plots stay side by side and the verdict path moves above them. At 30rem and below, the switch buttons share the row equally, copy commands fill the width, code wraps and the first navigation link is hidden.

### Named Rules
**The Mirror Rule.** The two sides of a comparison keep equal width, equal plant size and mirrored labels at every screen size.

## Elevation & Depth

Flat. There are no shadows. Depth comes from color regions meeting, from furrow lines in the soil, and from solid soil blocks set on lighter fields. The plants stand on small elliptical mounds, which are drawn earth and not cast shadow.

## Shapes

Fields are square-cornered and full width. Objects placed on them have gently rounded corners: 0.5rem for blocks and switches, 0.35rem for the button set inside a command block, 0.3rem for plot stakes. Round step buttons are the only circular controls.

Lines are few and solid: 2px soil rules above each answer, 2px outlines on step buttons. Furrows repeat every 1.85rem, with a 0.25rem line. Plants are flat vector shapes with rounded stroke ends.

## Components

### Buttons
- **Copy:** sunflower on soil, bold, set 0.3rem inside its command block. Turns white on hover and drops 1px when pressed. Its label changes to "Copied", or to "Selected" when the clipboard is unavailable, for 1.8 seconds.
- **Step:** a 3.25rem circle with a 2px soil outline and a drawn plus or minus. Fills with soil on hover. At a limit it is disabled at 35% opacity.
- **Focus:** links and controls share a 3px outline in the current text color, offset 3px.

### Trial Switch
- **Style:** deep leaf blocks centered on grass, at least 2.75rem tall.
- **State:** the selected one is sunflower with bold soil text. Hover adds a pale leaf outline.

### Cards / Containers
- **Soil block:** solid soil, 0.5rem corners, no border or shadow. It holds commands, code and the test-size result. In the result, a sunflower slab line gives the answer and white text gives the reason.

### Navigation
- **Style:** the sunflower mark and slab name on the left, plain body-size links on the right, on the sunflower ground. Links underline on hover. The bar scrolls away with the page.

### Mirrored Plots
Two soil plots with furrows, each named by a pale leaf stake and holding rows of three plants. The verdict, the score and the plain-language chance stand on the grass path between them.

### Plant
A button showing one real run. Bloom means passed, stalk means failed. Hover scales it to 1.06 from the base over 0.25s. The selected plant's mound turns sunflower and its reply appears in the leaf panel below. When a trial is planted, plants grow over 0.75s, 45ms apart in run order, and the verdict wipes in after 0.45s. With reduced motion, both animations and the hover transition are removed.

### Answer List
Large slab terms beside plain definitions, separated by 2px soil rules on pale leaf.

## Do's and Don'ts

### Do:
- **Do** give each new section one full-width flat field from the palette.
- **Do** use one plant for one real run, and let the reader open it.
- **Do** keep both sides of a comparison equal and mirrored, including on phones.
- **Do** use sunflower on dark fields for the active or most important thing.
- **Do** put commands, code and computed results in solid soil blocks.
- **Do** keep plant motion tied to planting a trial, and remove it for reduced motion.

### Don't:
- **Don't** add shadows, gradients that fade between colors, or translucent panels. Furrow lines are the one patterned surface.
- **Don't** use bloom or stalk drawings as decoration; they always report a result.
- **Don't** use helps green or hurts red for anything but those two answers.
- **Don't** present "can't tell" as an error; it has the same size and weight as the other two answers.
- **Don't** replace soil with pure black for text or blocks.
