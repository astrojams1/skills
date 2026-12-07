# Component Reference

## Icons

Set the size on every Lucide icon:

```tsx
// CORRECT — explicit size
<Wand2 className="w-5 h-5" />
<RotateCcw className="w-5 h-5" />
<Minimize2 className="w-5 h-5" />

// WRONG — defaults to 24px, icons are too large
<Wand2 />
<RotateCcw />
<Minimize2 />
```

```html
<!-- Sidebar header icon button: p-2.5 creates the touch target -->
<button class="p-2.5 rounded-full ...">
  <svg class="w-5 h-5"><!-- Lucide icon --></svg>
</button>

<!-- Floating action button: w-12 h-12 creates the large touch target -->
<button class="w-12 h-12 !p-0 rounded-full ...">
  <svg class="w-5 h-5"><!-- Lucide icon --></svg>
</button>
```

The auto-adjust `Wand2` button is primary-tinted (`text-primary bg-primary/10`).

## Sidebar Header

The app name and a row of icon buttons. It has no bottom border: the first accordion section separates it.

```html
<div class="flex-col items-stretch gap-4 p-8 border-none pb-0">
  <div class="flex justify-between items-start">
    <div>
      <h1 class="text-[26px] font-header font-medium text-text-main leading-tight mb-2">
        App Name
      </h1>
    </div>
    <div class="flex gap-1">
      <!-- Action icon button (e.g., Wand2 for auto-adjust) -->
      <button class="p-2.5 rounded-full text-text-muted hover:text-primary hover:bg-secondaryHover
        bg-transparent transition-all duration-200 focus:outline-none"
        title="Auto-adjust settings">
        <Wand2 class="w-5 h-5" />
      </button>
      <!-- Reset button (RotateCcw — disabled when nothing to reset) -->
      <button class="p-2.5 rounded-full text-text-muted hover:text-primary hover:bg-secondaryHover
        bg-transparent transition-all duration-200 focus:outline-none disabled:opacity-30 disabled:cursor-not-allowed"
        title="Reset to defaults">
        <RotateCcw class="w-5 h-5" />
      </button>
      <!-- Collapse sidebar button (Minimize2) -->
      <button class="p-2.5 rounded-full text-text-muted hover:text-primary hover:bg-secondaryHover
        bg-transparent transition-all duration-200 focus:outline-none"
        title="Collapse sidebar">
        <Minimize2 class="w-5 h-5" />
      </button>
    </div>
  </div>
</div>
```

**Optical alignment.** These three values line the icons up with the app name's cap-height (the top of the capital letters). Changing any one breaks it:

| Property | Required value | Why |
|----------|---------------|-----|
| Icon size | `w-5 h-5` (20px) | Lucide defaults to 24px — oversized icons sit too high |
| Button padding | `p-2.5` (10px) | Centers the 20px icon in a 40px button; icon midpoint aligns with the title's cap-height |
| Flex alignment | `items-start` | Top-aligns the button box with the title box so the padding offset produces the correct optical position |

Don't use `items-center`: the title's `leading-tight` line is taller than the button, so centering pushes the icons too low. With `p-1` or `p-2` the icons sit too high; with no padding the buttons are tiny.

## Buttons

Every button shares the Primary Button's first three lines of classes; `...` stands for them below.

**Primary Button:**
```html
<button class="inline-flex items-center justify-center font-medium transition-all duration-200
  focus:outline-none focus:ring-2 focus:ring-offset-1 focus:ring-primary/50
  disabled:opacity-50 disabled:cursor-not-allowed
  bg-primary text-white hover:bg-primaryHover shadow-sm px-6 py-2.5 text-base rounded-none">
  Save Changes
</button>
```

**Secondary Button:**
```html
<button class="... bg-surface border border-border text-text-main hover:bg-secondaryHover shadow-sm px-6 py-2.5 text-base rounded-none">
  Cancel
</button>
```

**Accent Button (Call-to-Action):**
```html
<button class="... bg-accent text-white hover:bg-accentHover shadow-sm px-6 py-2.5 text-base rounded-none">
  Get Started
</button>
```

**Ghost Button:**
```html
<button class="... bg-transparent text-text-muted hover:text-primary hover:bg-primary/5 px-4 py-2 text-base rounded-none">
  More Options
</button>
```

**Icon Button (Exception — uses rounded-full):**
```html
<button class="p-2.5 rounded-full text-text-muted hover:text-primary hover:bg-secondaryHover bg-transparent
  transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-offset-1 focus:ring-primary/50
  disabled:opacity-50 disabled:cursor-not-allowed"
  title="Describe the action">
  <svg class="w-5 h-5">...</svg>
</button>
```

## Floating Action Buttons

Circular buttons for global toggles (day/night mode, feature switches), grouped in the main content's top-right corner.

```html
<!-- Container: top-right of main content -->
<div class="absolute top-4 right-4 z-10 flex gap-2">
  <!-- Feature toggle (e.g., lights on/off) -->
  <button class="inline-flex items-center justify-center font-medium transition-all duration-200
    focus:outline-none focus:ring-2 focus:ring-offset-1 focus:ring-primary/50
    bg-surface border border-border text-text-main hover:bg-secondaryHover
    shadow-lg w-12 h-12 !p-0 rounded-full hover:scale-105 transition-transform"
    title="Turn on lamp">
    <svg class="w-5 h-5 text-text-muted"><!-- feature icon --></svg>
  </button>
  <!-- Active state: tinted background to indicate "on" -->
  <button class="... shadow-lg w-12 h-12 !p-0 rounded-full
    bg-amber-100 dark:bg-amber-900/30 border-amber-500/50"
    title="Turn off lamp">
    <svg class="w-5 h-5 text-amber-500 fill-amber-500"><!-- feature icon --></svg>
  </button>
  <!-- Day/Night toggle -->
  <button class="... shadow-lg w-12 h-12 !p-0 rounded-full hover:scale-105 transition-transform"
    title="Switch to Night">
    <svg class="w-5 h-5 text-amber-500 fill-current"><!-- Sun icon (day) --></svg>
    <!-- or: <svg class="w-5 h-5 text-indigo-400 fill-current">Moon icon (night)</svg> -->
  </button>
</div>
```

An active toggle takes a background tint that matches its icon color. Amber for the sun and indigo for the moon are the only non-design-system colors allowed: they are universal signs for day and night.

## Sidebar Expand Button

Shown top-left in the main content only while the sidebar is collapsed:

```html
<!-- Only visible when sidebar is collapsed -->
<button class="absolute top-4 left-4 z-10
  inline-flex items-center justify-center font-medium transition-all duration-200
  focus:outline-none focus:ring-2 focus:ring-offset-1 focus:ring-primary/50
  bg-surface border border-border text-text-main hover:bg-secondaryHover
  shadow-lg !p-3 rounded-full"
  title="Expand sidebar">
  <Maximize2 class="w-5 h-5" />
</button>
```

## Inputs

For text inputs, number inputs, selects and textareas:

```html
<input class="w-full px-3 py-2 bg-surface border border-border rounded-none text-base text-text-main shadow-sm
  placeholder-text-light
  focus:outline-none focus:ring-1 focus:ring-inset focus:ring-primary focus:border-primary
  transition-all duration-200" />
```

**Number input with unit suffix.** The input's `pr-8` leaves room for the suffix.

```html
<div class="relative">
  <input type="number" class="w-full font-mono text-base py-2 pr-8 px-3 bg-surface border border-border rounded-none text-text-main shadow-sm
    focus:outline-none focus:ring-1 focus:ring-inset focus:ring-primary focus:border-primary transition-all duration-200" />
  <span class="absolute right-3 top-1/2 -translate-y-1/2 text-text-light text-sm pointer-events-none select-none">
    in
  </span>
</div>
```

**When to show the suffix:** only on a measurement with a real unit, never on a count or an identifier:

| Show suffix | No suffix |
|-------------|-----------|
| Width → `in` | Panel Count |
| Height → `in` | Zip Code |
| Elevation → `in` | Quantity |
| Opacity → `%` | Number of Items |
| Angle → `°` | ID / Code |

Number inputs use `font-mono` for tabular alignment of digits.

## Toggle Groups (Segmented Controls)

A segmented control where the active item is elevated on a surface background:

```html
<div class="flex bg-secondary/50 rounded-none p-1 gap-1 border border-border">
  <!-- Active option -->
  <button class="flex-1 py-2 px-3 text-[14px] font-medium transition-all duration-200
    focus:outline-none focus:ring-1 focus:ring-primary/20
    bg-surface text-text-main shadow-sm border border-black/5">
    Active
  </button>
  <!-- Inactive option -->
  <button class="flex-1 py-2 px-3 text-[14px] font-medium transition-all duration-200
    focus:outline-none focus:ring-1 focus:ring-primary/20
    text-text-muted hover:text-text-main hover:bg-surface/50 border border-transparent">
    Inactive
  </button>
</div>
```

## Sliders (Range Inputs)

Include both the WebKit and the Mozilla rules.

```css
input[type=range] {
  -webkit-appearance: none;
  appearance: none;
  background: transparent;
  cursor: pointer;
  width: 100%;
}

/* --- Track --- */
input[type=range]::-webkit-slider-runnable-track {
  height: 2px;
  background: var(--c-border);
  border-radius: 1px;
}

input[type=range]::-moz-range-track {
  height: 2px;
  background: var(--c-border);
  border-radius: 1px;
}

/* --- Thumb --- */
input[type=range]::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  height: 16px;
  width: 16px;
  background-color: var(--c-accent);
  border-radius: 50%;
  margin-top: -7px;
  border: 2px solid var(--c-surface);
  box-shadow: 0 1px 3px rgba(0,0,0,0.2);
  transition: transform 0.1s ease, background-color 0.2s, border-color 0.3s;
}

input[type=range]::-moz-range-thumb {
  border: 2px solid var(--c-surface);
  height: 16px;
  width: 16px;
  background-color: var(--c-accent);
  border-radius: 50%;
  box-shadow: 0 1px 3px rgba(0,0,0,0.2);
  transition: transform 0.1s ease, background-color 0.2s, border-color 0.3s;
}

/* --- Hover --- */
input[type=range]::-webkit-slider-thumb:hover {
  transform: scale(1.1);
  background-color: var(--c-accent-hover);
}

input[type=range]::-moz-range-thumb:hover {
  transform: scale(1.1);
  background-color: var(--c-accent-hover);
}

/* --- Focus --- */
input[type=range]:focus {
  outline: none;
}

input[type=range]:focus::-webkit-slider-thumb {
  box-shadow: 0 0 0 2px rgba(198, 125, 99, 0.3);
}

input[type=range]:focus::-moz-range-thumb {
  box-shadow: 0 0 0 2px rgba(198, 125, 99, 0.3);
}
```

## Cards and Containers

```html
<div class="bg-surface border border-border rounded-none p-4">
  <!-- Card content -->
</div>
```

**Anti-pattern — never do this:**
```html
<!-- WRONG: rounded corners and shadow-based structure -->
<div class="bg-white rounded-lg shadow-md p-4">
<!-- WRONG: colored card background -->
<div class="bg-primary/10 rounded-xl shadow-sm p-4">
```

## Computed Value Display

For read-only calculated values or summary stats:

```html
<div class="p-3 bg-secondary/30 rounded border border-border">
  <div class="flex justify-between items-center">
    <span class="text-xs font-bold text-text-muted uppercase tracking-wider">Label</span>
    <span class="font-mono font-medium text-text-main">42.5"</span>
  </div>
</div>
```

## Control Input (Combined Input + Slider)

A labeled number input with a synced range slider, an optional unit suffix, tip text and an action button.

```html
<div class="mb-5 group">
  <!-- Label row with optional action -->
  <div class="flex justify-between items-baseline mb-1">
    <label class="text-[11px] font-bold text-text-muted uppercase tracking-[0.15em] group-hover:text-primary transition-colors cursor-help">
      Field Label
    </label>
    <!-- Optional action button -->
    <button class="text-accent hover:text-accentHover text-[10px] font-bold uppercase tracking-widest px-1.5 py-1 rounded-sm hover:bg-accent/5 transition-colors">
      Action
    </button>
  </div>

  <!-- Number input with suffix -->
  <div class="mb-3 relative">
    <input type="number" class="w-full font-mono text-base py-2 pr-8 px-3 bg-surface border border-border rounded-none text-text-main shadow-sm
      focus:outline-none focus:ring-1 focus:ring-inset focus:ring-primary focus:border-primary transition-all duration-200" />
    <span class="absolute right-3 top-1/2 -translate-y-1/2 text-text-light text-sm pointer-events-none select-none">in</span>
  </div>

  <!-- Synchronized slider -->
  <div class="mb-2">
    <input type="range" class="w-full cursor-pointer accent-accent h-6" />
  </div>

  <!-- Optional tip text -->
  <p class="text-sm text-text-light leading-snug mt-2 min-h-[48px]">
    Helpful tip or guidance text here.
  </p>
</div>
```

The tip text's `min-h-[48px]` prevents layout shift. For two inputs side by side, wrap them in `grid grid-cols-2 gap-4`.

## SVG / Canvas Measurement Annotations

**Dimension line with capped ends and value label:**

```html
<svg>
  <!-- Dimension line: terracotta stroke, 2px -->
  <line x1="100" y1="50" x2="300" y2="50" stroke="#C67D63" stroke-width="2" />

  <!-- End caps: perpendicular serif lines at each endpoint -->
  <line x1="100" y1="42" x2="100" y2="58" stroke="#C67D63" stroke-width="2" />
  <line x1="300" y1="42" x2="300" y2="58" stroke="#C67D63" stroke-width="2" />

  <!-- Value label: terracotta pill with white text -->
  <rect x="180" y="38" width="40" height="24" fill="#C67D63" rx="4" />
  <text x="200" y="54" text-anchor="middle" font-size="12" fill="white" font-weight="bold">
    71
  </text>
</svg>
```

**Key rules:**
- **Cap size:** Short perpendicular lines (~8px total) at each measurement endpoint, same terracotta color
- **Pointer events:** Add `pointer-events="none"` to the measurement group so annotations don't interfere with canvas interaction
- **Scaling:** When the canvas has a dynamic scale factor, divide stroke widths, font sizes and cap sizes by the scale. Annotations then keep the same screen size at any zoom.
- **Short measurements:** When the dimension line is very short (< ~40px rendered), offset the label above or beside the line instead of overlapping it

**React helper pattern (from reference implementation):**

```tsx
const renderMeasurement = (
  x1: number, y1: number, x2: number, y2: number,
  label: string | number
) => {
  const capSize = 4;    // perpendicular cap half-length
  const strokeW = 2;
  const fontSize = 12;

  // Calculate perpendicular direction for caps
  const dx = x2 - x1;
  const dy = y2 - y1;
  const angle = Math.atan2(dy, dx);
  const perp = angle + Math.PI / 2;
  const capDx = Math.cos(perp) * capSize;
  const capDy = Math.sin(perp) * capSize;

  const labelX = (x1 + x2) / 2;
  const labelY = (y1 + y2) / 2;

  return (
    <g pointerEvents="none">
      {/* Main dimension line */}
      <line x1={x1} y1={y1} x2={x2} y2={y2}
        stroke="#C67D63" strokeWidth={strokeW} />
      {/* Start cap */}
      <line x1={x1 - capDx} y1={y1 - capDy}
        x2={x1 + capDx} y2={y1 + capDy}
        stroke="#C67D63" strokeWidth={strokeW} />
      {/* End cap */}
      <line x1={x2 - capDx} y1={y2 - capDy}
        x2={x2 + capDx} y2={y2 + capDy}
        stroke="#C67D63" strokeWidth={strokeW} />
      {/* Value label */}
      <rect x={labelX - 15} y={labelY - 10}
        width={30} height={20} fill="#C67D63" rx={4} />
      <text x={labelX} y={labelY + 4}
        textAnchor="middle" fontSize={fontSize}
        fill="white" fontWeight="bold">{label}</text>
    </g>
  );
};
```

## Dropdown (Select Menu)

### Basic Dropdown

```html
<!-- Dropdown container — needs relative positioning for the options panel -->
<div class="relative">
  <!-- Trigger button — styled like an input -->
  <button class="w-full flex items-center justify-between px-3 py-2 bg-surface border border-border rounded-none text-base text-text-main shadow-sm
    hover:border-primary/50 focus:outline-none focus:ring-1 focus:ring-inset focus:ring-primary focus:border-primary
    transition-all duration-200"
    aria-haspopup="listbox" aria-expanded="false">
    <span class="truncate">Selected option</span>
    <ChevronDown class="w-4 h-4 text-text-muted ml-2 flex-shrink-0 transition-transform duration-200" />
    <!-- When open, add: rotate-180 -->
  </button>

  <!-- Options panel — overlay, only visible when open -->
  <div class="absolute z-50 mt-1 w-full bg-surface border border-border rounded-none shadow-lg
    max-h-60 overflow-y-auto scrollbar-thin scrollbar-thumb-border scrollbar-track-transparent"
    role="listbox">
    <!-- Option: default state -->
    <button class="w-full text-left px-3 py-2 text-sm text-text-main
      hover:bg-secondary hover:text-primary transition-colors duration-150"
      role="option">
      Option label
    </button>
    <!-- Option: selected state -->
    <button class="w-full text-left px-3 py-2 text-sm text-primary bg-primary/5 font-medium
      hover:bg-secondary transition-colors duration-150"
      role="option" aria-selected="true">
      Selected option
    </button>
    <!-- Option: disabled state -->
    <button class="w-full text-left px-3 py-2 text-sm text-text-light cursor-not-allowed"
      role="option" disabled>
      Disabled option
    </button>
  </div>
</div>
```

### Dropdown with Micro-label

Inside sidebar controls, put a micro-label above the Basic Dropdown:

```html
<div class="mb-5 group">
  <label class="text-[11px] font-bold text-text-muted uppercase tracking-[0.15em] mb-1.5 block
    group-hover:text-primary transition-colors cursor-default">
    Category
  </label>
  <!-- Basic Dropdown -->
</div>
```

### Grouped Options

Inside the Basic Dropdown's options panel, head each group and divide the groups:

```html
<!-- Group heading -->
<div class="px-3 py-1.5 text-[11px] font-bold uppercase tracking-[0.15em] text-text-light select-none">
  Fabrics
</div>
<!-- Options as in Basic Dropdown -->
<!-- Divider between groups -->
<div class="border-t border-border my-1"></div>
```

Close the options panel on an outside click and on Escape.

## Tip and Helper Text

Tip text goes below Control Input sliders (see Control Input). Helper text goes below toggle groups and computed values, with the Helper text classes from the SKILL.md Typography table.

**Inline value display** (next to a label, showing current value):
```html
<div class="flex justify-between items-baseline mb-1">
  <label class="text-[11px] font-bold text-text-muted uppercase tracking-[0.15em]">Light Blocking</label>
  <span class="text-xs text-text-muted font-medium">40%</span>
</div>
```
