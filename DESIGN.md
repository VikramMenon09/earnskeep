---
name: Earnskeep
description: A clear test report for people who use Claude Code skills.
colors:
  ground: "#f6f8f8"
  panel: "#ffffff"
  ink: "#1a1f24"
  muted: "#515c63"
  line: "#d9dfe0"
  control: "#7b878d"
  disabled: "#a9b2b6"
  green: "#1e6b4f"
  green-dark: "#16533d"
  red: "#a63a2b"
typography:
  display:
    fontFamily: "Source Sans 3, system-ui, sans-serif"
    fontSize: "clamp(2rem, 4.2vw, 3.1rem)"
    fontWeight: 600
    lineHeight: 1.1
    letterSpacing: "-0.018em"
  headline:
    fontFamily: "Source Sans 3, system-ui, sans-serif"
    fontSize: "clamp(1.55rem, 2.6vw, 2rem)"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Source Sans 3, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 600
    lineHeight: 1.2
  body:
    fontFamily: "Source Sans 3, system-ui, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 400
    lineHeight: 1.55
  code:
    fontFamily: "Source Code Pro, ui-monospace, monospace"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.55
rounded:
  control: "4px"
  panel: "6px"
spacing:
  section: "3.5rem"
  row: "2rem"
components:
  command-button:
    textColor: "{colors.green}"
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.control}"
  command-button-hover:
    textColor: "{colors.panel}"
    backgroundColor: "{colors.green}"
  tab-selected:
    textColor: "{colors.panel}"
    backgroundColor: "{colors.green}"
---

# Design System: Earnskeep

## 1. Overview

The page is a test report. Real output from the tool is the main visual, and everything else explains it. It should look like testing software a company would buy.

## 2. Colors

- **Ground** and **panel:** the page is cool light grey. White panels hold results, code and controls.
- **Ink** for text, **muted** for secondary text. Both pass 4.5:1 on ground and panel.
- **Line** separates sections and rows. **Control** outlines things you can press.
- **Green** means an action, or a pass or "helps". Never decoration.
- **Red** is for "hurts" only. A failed run is neutral grey, because failing without the skill isn't an error.
- **"Can't tell"** is neutral grey.

## 3. Typography

Source Sans 3 in two weights, 400 and 600. Source Code Pro for commands, files and terminal output only. Sizes stay moderate; the headline stops at 3.1rem. Numbers in tables use tabular figures. Phones step body to 1.0625rem and code to 0.84rem. The video uses the same faces and colors at larger sizes.

## 4. Elevation

None. Panels are separated by one-pixel lines, not shadows.

## 5. Components

- **Results table:** skill, task, runs passed on each side, result and reason. The sample size is stated in the same panel. On phones each skill becomes a labelled list.
- **Command:** code on white with a Copy button behind a divider. Long addresses break only after a slash.
- **Setup rows:** a short label at left, steps at right. One column at 56rem and below.
- **Run list:** each row opens to the recorded reply.
- **Size check:** two steppers and one plain sentence.

## 6. Do's and Don'ts

- Do show real recorded output, and generate it with `site/build-runs.py`.
- Do state the small sample beside every result.
- Do write plain, factual sentences.
- Don't add illustrations, mascots, puns, gradients, glass, shadows, icon cards or labels above headings.
- Don't use green or red for anything but the meanings above.
