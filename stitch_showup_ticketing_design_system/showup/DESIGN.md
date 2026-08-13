---
name: ShowUp
colors:
  surface: '#0f131d'
  surface-dim: '#0f131d'
  surface-bright: '#353944'
  surface-container-lowest: '#0a0e18'
  surface-container-low: '#171b26'
  surface-container: '#1c1f2a'
  surface-container-high: '#262a35'
  surface-container-highest: '#313540'
  on-surface: '#dfe2f1'
  on-surface-variant: '#e8bcbb'
  inverse-surface: '#dfe2f1'
  inverse-on-surface: '#2c303b'
  outline: '#ae8787'
  outline-variant: '#5e3f3e'
  surface-tint: '#ffb3b3'
  primary: '#ffb3b3'
  on-primary: '#680014'
  primary-container: '#ff525f'
  on-primary-container: '#5b0011'
  inverse-primary: '#bf002e'
  secondary: '#bdc2ff'
  on-secondary: '#131e8c'
  secondary-container: '#2f3aa3'
  on-secondary-container: '#a8afff'
  tertiary: '#6ad9c8'
  on-tertiary: '#003731'
  tertiary-container: '#27a192'
  on-tertiary-container: '#00302a'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#ffdad9'
  primary-fixed-dim: '#ffb3b3'
  on-primary-fixed: '#400009'
  on-primary-fixed-variant: '#920021'
  secondary-fixed: '#e0e0ff'
  secondary-fixed-dim: '#bdc2ff'
  on-secondary-fixed: '#000767'
  on-secondary-fixed-variant: '#2f3aa3'
  tertiary-fixed: '#88f5e3'
  tertiary-fixed-dim: '#6ad9c8'
  on-tertiary-fixed: '#00201c'
  on-tertiary-fixed-variant: '#005047'
  background: '#0f131d'
  on-background: '#dfe2f1'
  surface-variant: '#313540'
  surface-glass: '#1E293B'
  text-primary: '#F8FAFC'
  text-secondary: '#94A3B8'
  success-glow: '#22C55E'
  warning-glow: '#F59E0B'
typography:
  display-hero:
    fontFamily: Montserrat
    fontSize: 84px
    fontWeight: '800'
    lineHeight: 90px
    letterSpacing: 0.08em
  display-hero-mobile:
    fontFamily: Montserrat
    fontSize: 48px
    fontWeight: '800'
    lineHeight: 52px
    letterSpacing: 0.05em
  headline-section:
    fontFamily: Montserrat
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: 28px
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  label-numeric:
    fontFamily: JetBrains Mono
    fontSize: 24px
    fontWeight: '700'
    lineHeight: 32px
  label-micro:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '600'
    lineHeight: 16px
    letterSpacing: 0.1em
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  container-max: 1280px
  gutter: 24px
  margin-mobile: 16px
  section-gap: 80px
  element-gap: 16px
---

## Brand & Style
The design system embodies the high-octane energy of live concerts, blending the grit of a rock-and-roll aesthetic with the precision of a modern fintech platform. The target audience includes both fervent event-goers and professional organizers who require urgency, security, and clarity.

The visual style is a hybrid of **Glassmorphism** and **High-Contrast Bold**. It utilizes deep, pitch-black voids contrasted against neon "hot spots" of color. The primary emotional driver is *anticipation*, reinforced by high-urgency motifs like countdowns and glowing radial "spotlights" that mimic stage lighting. The aesthetic is intentionally "concert-grade"—sophisticated enough for a tech summit but raw enough for a stadium tour.

## Colors
The palette is rooted in **Pitch Black (#0B0F19)** to provide maximum depth and contrast for neon elements. **Neon Crimson (#FF1744)** serves as the primary action and urgency color, used for critical CTAs, badges, and the signature "spotlight" gradients. **Electric Violet (#818CF8)** provides a cooling secondary accent, used for interactive gradients and secondary navigational elements.

**Surface Treatment:**
All cards use a "Deep Slate" glass foundation (#1E293B) at 60-70% opacity. This must be paired with a 16px backdrop blur and a 1px hairline border at `rgba(255, 255, 255, 0.08)` to maintain legibility against the dark background.

## Typography
This design system uses a triple-font strategy to balance impact, readability, and technical precision:

- **Display Headlines:** Utilize Montserrat with an **Outline/Stroke** effect (transparent fill, 2px stroke in white or primary red). This creates a massive, airy presence without overwhelming the UI.
- **Body & UI:** Inter provides a neutral, highly readable canvas for descriptions and functional text.
- **Numbers & Data:** JetBrains Mono (or a similar tabular sans) is used for countdowns, prices, and capacity meters to ensure vertical alignment and a technical "ticket stub" feel.

**Signature Styling:** Section headers must always be paired with a thin arrow icon (→) to indicate forward momentum.

## Layout & Spacing
The layout follows a **Fluid Grid** model with high-density components on a low-density background. 

- **Desktop:** 12-column grid with 24px gutters. Use wide margins to create a "cinematic" focus on center content.
- **Mobile:** 4-column grid with 16px margins.
- **Rhythm:** Vertical spacing between sections should be aggressive (80px+) to allow the glowing spotlights and diagonal ribbons space to breathe without cluttering the functional UI. 
- **Signature Layout Motif:** The **Diagonal Ribbon** should cross the primary hero section at a -15° angle, fixed or scrolling, creating a visual break in the rigid grid.

## Elevation & Depth
Depth is not communicated through traditional drop shadows but through **Luminance and Blur**.

- **Z-Axis Hierarchy:** The background is the lowest layer (#0B0F19). Above that sit the **Radial Spotlight Gradients** (Soft red glows). The third layer consists of **Glassmorphism Cards** with backdrop blurs.
- **State Indicators:** Use "Glow Badges" instead of flat icons. For example, a successful payment is marked by a green glow checkmark, which should appear as if the light is bleeding onto the surrounding glass surface.
- **Interaction:** On hover, glass cards should increase their border opacity from 8% to 20% rather than lifting via shadows.

## Shapes
The shape language is "Stadium Modern." 
- **Cards & Containers:** Use a consistent 16-20px corner radius (`rounded-xl` / `rounded-2xl`). This softens the aggressive typography and makes the "glass" feel like a premium manufactured object.
- **Badges & Pills:** Use fully rounded (pill) shapes for status indicators like "LIVE" or "SOLD OUT."
- **Input Fields:** Pill-shaped (rounded-full) to distinguish them from the structural glass cards.

## Components

### Buttons
- **Primary:** Full-width gradient (Neon Crimson to Electric Violet), bold uppercase text, 0.05em tracking.
- **Secondary:** Outline-style with a 1px Crimson border and transparent/glass fill.
- **Urgency CTA:** Include a small 10m timer icon within the button text for reserved seats.

### Cards (Glassmorphism)
- **Event Cards:** Poster image with a bottom-to-top black gradient overlay. Date badges sit in the top-left; "Sold Out" ribbons sit diagonally in the top-right.
- **Ticket Passes:** Dual-sided aesthetic. Left side for info, right side for QR code, separated by a dashed "tear-off" line.

### Capacity Progress Meters
- Thin horizontal tracks (4px height). The background is dark slate; the fill is Neon Crimson. If capacity is >90%, the fill should have an outer glow.

### Countdown Digits
- Large, monospace-leaning numerals housed in individual glass blocks. Separated by glowing colons. Sub-labels (MIN / SEC) must be in micro-label style (Inter, 12px, bold uppercase).

### Diagonal Ribbon
- Red background (#FF1744), white micro-text (Inter Bold, 10px). Repeating text strings with a middle-dot separator (•).