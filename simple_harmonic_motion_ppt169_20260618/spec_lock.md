# Execution Lock - Simple Harmonic Motion

> Machine-readable execution contract. Executor MUST read_file this before every SVG page.

## canvas
- viewBox: 0 0 1280 720
- format: PPT 16:9

## colors
- bg: #FFFFFF
- primary: #1565C0
- secondary: #42A5F5
- accent: #0D47A1
- text: #212121
- text_secondary: #757575
- text_tertiary: #9E9E9E
- border: #E0E0E0

## typography
- font_family: "Source Han Sans CN", "Microsoft YaHei", Arial, sans-serif
- title: 50
- chapter_title: 40
- section_title: 30
- body: 20
- formula: 20
- annotation: 15
- page_number: 12

## icons
- library: chunk
- inventory: [none - using SVG shapes for physics diagrams]

## images
# No external images - all physics diagrams drawn with SVG shapes

## forbidden
- Mixing icon libraries
- rgba()
- <style>, class, <foreignObject>, textPath, @font-face, <animate*>, <script>, <iframe>, <symbol>+<use>
- <g opacity> (set opacity on each child element individually)

## layout_constants
- margin_left: 60
- margin_right: 60
- margin_top: 50
- margin_bottom: 50
- header_height: 80
- footer_height: 60
- card_padding: 20
- card_border_radius: 8
- card_gap: 24
