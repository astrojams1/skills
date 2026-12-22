# Layout Reference

## Sidebar Application Layout

```html
<!-- App Shell: full-screen flex container -->
<div class="flex h-screen w-screen overflow-hidden bg-background text-text-main font-sans selection:bg-accent/20 transition-colors duration-300">

  <!-- ===== SIDEBAR ===== -->
  <!-- Open and closed classes: see Sidebar Collapse/Expand Interaction -->
  <aside class="w-[400px] translate-x-0 bg-background border-r border-border
    transition-all duration-300 ease-in-out flex flex-col h-full overflow-hidden
    shadow-2xl z-20 relative">

    <!-- Sidebar Header (components.md) -->

    <!-- Scrollable body with accordion sections -->
    <div class="flex-1 overflow-y-auto p-8 pt-4 scrollbar-thin scrollbar-thumb-border scrollbar-track-transparent">
      <!-- Accordion sections go here (see Collapsible Sections below) -->
    </div>
  </aside>

  <!-- ===== MAIN CONTENT ===== -->
  <div class="flex-1 flex flex-col h-full relative">

    <!-- Sidebar Expand Button and Floating Action Buttons (components.md) -->

    <!-- Content area: takes ALL available space (full width/height) -->
    <!-- Uses bg-secondary, NOT bg-background — provides contrast with sidebar -->
    <div class="flex-1 bg-secondary relative overflow-hidden transition-colors duration-300">
      <!-- Main application content fills this entire region -->
      <!-- Canvas, simulator, map, or other primary content goes here -->
    </div>

    <!-- Optional Floating Controls (Bottom Bar), below -->
  </div>
</div>
```

## Top Navigation (Header-Based Layout)

For apps that use a top navigation bar instead of a sidebar:

```html
<div class="min-h-screen bg-background">
  <!-- Header: always neutral background, border-based separation -->
  <header class="bg-background border-b border-border px-8 py-4">
    <div class="flex items-center justify-between max-w-7xl mx-auto">
      <h1 class="text-[26px] font-header font-medium text-text-main leading-tight">
        App Title
      </h1>
      <nav class="flex items-center gap-2">
        <!-- Ghost buttons for nav -->
        <button class="bg-transparent text-text-muted hover:text-primary hover:bg-primary/5 px-4 py-2 text-sm rounded-none font-medium transition-all duration-200">
          Section
        </button>
      </nav>
    </div>
  </header>

  <!-- Main content area -->
  <main class="max-w-7xl mx-auto p-8">
    <!-- Content sections use micro-label headings -->
    <div class="mb-8">
      <h2 class="font-header text-[15px] uppercase tracking-[0.1em] text-text-main mb-4">Section Title</h2>
      <!-- Cards in a grid -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <div class="bg-surface border border-border rounded-none p-4">
          <!-- Card content -->
        </div>
      </div>
    </div>
  </main>
</div>
```

**Anti-pattern — never do this:**
```html
<!-- WRONG: colored header backgrounds -->
<header class="bg-primary text-white ...">
<header class="bg-accent text-white ...">
<header class="bg-green-600 text-white p-6 ...">
<!-- WRONG: hero sections with colored fills -->
<section class="bg-primary/20 py-16 ...">
```

## Sidebar Collapse/Expand Interaction

The sidebar's one `transition-all duration-300 ease-in-out` animates the width, slide and fade together.

**Open state:**
```
w-[400px] translate-x-0 opacity-100
```

**Closed state:**
```
w-0 -translate-x-full opacity-0
```

Never remove the app shell's `overflow-hidden`: without it a horizontal scrollbar flashes during the animation.

**Canvas re-zoom.** Content with fixed pixel sizes (canvas scale, SVG `viewBox`, a map) must re-measure when the sidebar opens or closes:

```tsx
// Approach 1: ResizeObserver (recommended — fires during and after transition)
useEffect(() => {
  const observer = new ResizeObserver(() => recalculateScale());
  if (containerRef.current) observer.observe(containerRef.current);
  return () => observer.disconnect();
}, []);

// Approach 2: window resize event (simpler but only fires after transition)
useEffect(() => {
  const handler = () => recalculateScale();
  window.addEventListener('resize', handler);
  return () => window.removeEventListener('resize', handler);
}, []);
```

The collapse button is in the Sidebar Header and the expand button is the Sidebar Expand Button, both in [components.md](components.md).

## Collapsible Sections (Accordions)

Track the open section's name in state, so opening one closes the others.

An open section's title and chevron are already `text-primary`, so hover adds nothing.

The body animates its height with a grid row; the inner div's `overflow-hidden min-h-0` lets the row shrink to zero.

```html
<!-- Each section is a border-separated block. Only one should have isOpen=true at a time. -->
<div class="border-b border-border last:border-0">
  <!-- group enables group-hover on children -->
  <button class="w-full flex items-center justify-between py-5 px-1 group focus:outline-none select-none">
    <!-- Title: transitions to text-primary on hover AND when open -->
    <span class="font-header text-[15px] uppercase tracking-[0.1em] text-text-main transition-colors
      group-hover:text-primary"
    >
      Section Title
    </span>
    <!-- Chevron: transitions to text-primary on hover; rotates 180deg + text-primary when open -->
    <ChevronDown class="w-5 h-5 text-text-muted transition-all duration-200
      group-hover:text-primary" />
    <!-- When open, add: rotate-180 text-primary -->
  </button>

  <!-- Content: grid-row animation for smooth expand/collapse -->
  <!-- Open: grid-rows-[1fr] opacity-100 pb-6 -->
  <!-- Closed: grid-rows-[0fr] opacity-0 -->
  <div class="grid transition-all duration-300 ease-in-out grid-rows-[1fr] opacity-100 pb-6">
    <div class="overflow-hidden min-h-0">
      <!-- Section content: all controls are full width -->
    </div>
  </div>
</div>
```

**Implementation pattern (React):**
```tsx
const [activeSection, setActiveSection] = useState<string>('Room');

<Section
  title="Room"
  isOpen={activeSection === 'Room'}
  onToggle={() => setActiveSection(activeSection === 'Room' ? '' : 'Room')}
>
  {/* controls */}
</Section>
<Section
  title="Settings"
  isOpen={activeSection === 'Settings'}
  onToggle={() => setActiveSection(activeSection === 'Settings' ? '' : 'Settings')}
>
  {/* controls */}
</Section>
```

## Floating Controls (Bottom Bar)

```html
<div class="bg-surface/95 backdrop-blur border-t border-border p-6 shadow-[0_-4px_30px_-5px_rgba(0,0,0,0.1)] z-10">
  <div class="max-w-2xl mx-auto">
    <!-- Controls, sliders, etc. -->
  </div>
</div>
```
