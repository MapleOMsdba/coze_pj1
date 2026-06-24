# Simple Harmonic Motion - Design Specification

> Human-readable design narrative for the Simple Harmonic Motion university physics presentation.

## I. Project Information

| Item | Value |
| ---- | ----- |
| **Project Name** | Simple Harmonic Motion (简谐运动) |
| **Canvas Format** | PPT 16:9 (1280×720) |
| **Page Count** | 10 pages |
| **Design Style** | General Consulting (学术教学风格) |
| **Target Audience** | University physics students |
| **Use Case** | Physics course lecture presentation |
| **Created Date** | 2026-06-18 |

---

## II. Canvas Specification

| Property | Value |
| -------- | ----- |
| **Format** | PPT 16:9 |
| **Dimensions** | 1280×720 |
| **viewBox** | `0 0 1280 720` |
| **Margins** | Left/Right: 60px, Top/Bottom: 50px |
| **Content Area** | 1160×620px |

---

## III. Visual Theme

### Theme Style

- **Style**: General Consulting - Academic/Educational
- **Theme**: Light theme (white background + blue accents)
- **Tone**: Professional, scientific, structured, formula-focused

### Color Scheme

| Role | HEX | Purpose |
| ---- | --- | ------- |
| **Background** | `#FFFFFF` | Page background |
| **Primary** | `#1565C0` | Title, key formulas, section headers |
| **Secondary** | `#42A5F5` | Chart elements, decorative lines |
| **Accent** | `#0D47A1` | Important formulas, conclusions |
| **Body text** | `#212121` | Main content text |
| **Secondary text** | `#757575` | Annotations, captions |
| **Tertiary** | `#9E9E9E` | Page numbers, footnotes |
| **Border/divider** | `#E0E0E0` | Card borders, dividers |

### Gradient Scheme

```xml
<!-- Title gradient for visual emphasis -->
<linearGradient id="titleGradient" x1="0%" y1="0%" x2="100%" y2="0%">
  <stop offset="0%" stop-color="#1565C0"/>
  <stop offset="100%" stop-color="#42A5F5"/>
</linearGradient>
```

---

## IV. Typography System

### Font Plan

**Recommended preset**: P1 (Modern business/tech) - clean, professional for academic content

| Role | Chinese | English | Fallback |
| ---- | ------- | ------- | -------- |
| **Title** | Source Han Sans CN | Arial | sans-serif |
| **Body** | Source Han Sans CN | Arial | sans-serif |
| **Formula** | Cambria Math | Times New Roman | serif |
| **Emphasis** | Source Han Sans CN Bold | Arial Bold | sans-serif |

**Font stack**: `"Source Han Sans CN", "Microsoft YaHei", Arial, sans-serif`

### Font Size Hierarchy

**Baseline**: Body font size = 20px (academic content with formulas needs slightly larger base)

| Purpose | Ratio | Size | Weight |
| ------- | ----- | ---- | ------ |
| Cover title | 2.5x | 50px | Bold |
| Chapter title | 2x | 40px | Bold |
| Section title | 1.5x | 30px | Bold |
| Body content | 1x | 20px | Regular |
| Formula | 1x | 20px | Regular |
| Annotation | 0.75x | 15px | Regular |
| Page number | 0.6x | 12px | Regular |

---

## V. Layout Principles

### Page Structure

- **Header area**: 80px height (page title left-aligned, page number right-aligned)
- **Content area**: 540px height (main formulas, text, diagrams)
- **Footer area**: 60px height (chapter indicator, decorative line)

### Layout Modes Used

| Page Type | Layout Mode | Description |
| --------- | ----------- | ----------- |
| Cover | Centered, full-width title | Large title centered vertically |
| TOC | Two-column list | Chapter numbers + titles |
| Content (theory) | Single column + formula box | Text + highlighted formula cards |
| Content (formulas) | Grid layout | Formula cards in 2x2 or 3x2 grid |
| Ending | Centered summary | Key formula table + thank you |

### Spacing Specification

| Element | Value |
| ------- | ----- |
| Card gap | 24px |
| Content block gap | 32px |
| Card padding | 20px |
| Card border radius | 8px |
| Icon-text gap | 12px |

---

## VI. Icon Usage Specification

### Source

- **Built-in icon library**: `chunk`
- **Usage**: Minimal icons for physics concepts

### Recommended Icon List

| Purpose | Icon Path | Page |
| ------- | --------- | ---- |
| Physics/运动 | `{{icon:science/physics}}` or shapes | 03-10 |
| Formula/公式 | Shape-based SVG diagrams | 04-07 |
| Energy/能量 | Shape-based energy diagram | 07 |
| Application/应用 | `{{icon:device/broadcast}}` | 09 |

---

## VII. Visualization Reference List

Physics presentations rely on **SVG shape-based diagrams** rather than chart templates.

| Visualization Type | Implementation | Used In |
| ------------------ | -------------- | ------- |
| Spring-mass system diagram | SVG shapes (line, circle, spring coil) | 03, 08 |
| Sinusoidal wave curve | SVG path with bezier curves | 04, 06 |
| Energy bar chart | SVG rectangles | 07 |
| Pendulum diagram | SVG shapes (line, arc) | 08 |

---

## VIII. Image Resource List

| Filename | Dimensions | Ratio | Purpose | Type | Status |
| -------- | --------- | ----- | ------- | ---- | ------ |
| - | - | - | No external images required | - | - |

**Note**: Physics diagrams will be drawn using pure SVG shapes (circles, lines, paths) to represent:
- Spring-mass oscillator
- Pendulum
- Wave functions
- Energy diagrams

---

## IX. Content Outline

### Page Structure (10 Pages)

| Page | Title | Content Summary |
| ---- | ----- | --------------- |
| 01 | 简谐运动 | Cover: SHM - University Physics |
| 02 | 目录 | Chapter overview: 8 sections |
| 03 | 基本概念 | Definition, restoring force F=-kx |
| 04 | 动力学分析 | Equation of motion, angular frequency |
| 05 | 核心物理量 | Amplitude, period, frequency, phase |
| 06 | 速度与加速度 | Velocity & acceleration formulas |
| 07 | 能量特征 | Kinetic, potential, total energy |
| 08 | 典型实例 | Spring-mass, simple pendulum |
| 09 | 应用场景 | Sensors, clocks, sound waves |
| 10 | 章节小结 | Summary formula table |

---

## X. Speaker Notes Requirements

- Each page includes detailed teaching notes
- Mathematical derivations explained step-by-step
- Real-world applications and examples provided
- Key teaching points highlighted

---

## XI. Technical Constraints Reminder

- **Forbidden**: `<style>`, `class`, `<foreignObject>`, `textPath`, `@font-face`, `<animate*>`, `<script>`, `<iframe>`, `<symbol>`+`<use>`, `rgba()`
- **Allowed**: `<clipPath>` on `<image>` only, `<marker>` with triangle/diamond/circle in `<defs>`
- **Opacity**: Use `fill-opacity` / `stroke-opacity` instead of `<g opacity>`
- **Font rendering**: Use system fonts available in SVG renderers
