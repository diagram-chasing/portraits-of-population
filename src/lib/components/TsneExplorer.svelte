<script lang="ts">
	import layoutData from '$lib/data/layout.json';
	import indiaOutline from '$lib/data/india-outline.json';
	import * as Dialog from '$lib/components/ui/dialog/index.js';
	import * as Drawer from '$lib/components/ui/drawer/index.js';
	import { Input } from '$lib/components/ui/input/index.js';
	import { Badge } from '$lib/components/ui/badge/index.js';
	import { untrack } from 'svelte';
	import { TsneRenderer, type FigureEntry, type Mode } from './tsne-renderer.js';
	import { Plus, Minus, Maximize, SlidersHorizontal, X, Search } from '@lucide/svelte';
	import IndiaTileMap from './IndiaTileMap.svelte';
	import Button from './ui/button/button.svelte';

	// ── Image imports ───────────────────────────────────────────────────────
	const figureImages = import.meta.glob('/src/lib/assets/figures/*/images/*.png', {
		query: '?url',
		import: 'default',
		eager: true
	}) as Record<string, string>;

	function getImgUrl(folder_id: string, filename: string) {
		return figureImages[`/src/lib/assets/figures/${folder_id}/images/${filename}`] ?? '';
	}

	// ── Category colours ────────────────────────────────────────────────────
	const CAT_COLORS: Record<string, string> = {
		'Bar Chart': '#e07b54',
		'Pie Chart': '#6c9bd1',
		'Choropleth Map': '#5aad6f',
		'Line Chart': '#c97dc4',
		'Pyramid Chart': '#d4a843',
		'Stacked Bar Chart': '#e0845a',
		'Symbol Map': '#7ab5a0',
		'Dot Map': '#8fa8d0',
		'Line Map': '#a0c4a0',
		Illustration: '#c89060',
		Pictogram: '#b07ac0',
		'Donut Chart': '#7db0d8',
		'Radial Chart': '#c0a0d0',
		'Bubble Chart': '#8fbcb0',
		Organogram: '#c8b060',
		'Waffle Chart': '#d0905c',
		Table: '#a0a0a0',
		Other: '#909090'
	};
	const catColor = (cat: string) => CAT_COLORS[cat] ?? '#888';

	// ── Canvas dimensions (fixed pixel space) ──────────────────────────────
	const CELL = layoutData.cell_size;
	const COLS = layoutData.grid_cols;
	const ROWS = layoutData.grid_rows;
	const W = COLS * CELL;
	const H = ROWS * CELL;

	// ── Figures cast ────────────────────────────────────────────────────────
	const figures = layoutData.figures as FigureEntry[];

	// ── Mode ────────────────────────────────────────────────────────────────
	let mode = $state<Mode>('grid');

	const MODES: { key: Mode; label: string }[] = [
		{ key: 'grid', label: 'Similarity' },
		{ key: 'map', label: 'States' }
	];

	function switchMode(next: Mode) {
		if (next === mode) return;
		mode = next;
	}

	// ── Filtering ───────────────────────────────────────────────────────────
	let searchQuery = $state('');
	let selectedState = $state<string | null>(null);
	let selectedTheme = $state<string | null>(null);

	// Top themes (tags that appear >= 30 times)
	const THEMES = [
		'population',
		'demographics',
		'literacy',
		'sex ratio',
		'census',
		'religion',
		'districts',
		'gender',
		'rural',
		'employment',
		'urban',
		'age distribution'
	];

	function toggleTheme(tag: string) {
		selectedTheme = selectedTheme === tag ? null : tag;
	}

	// Compute match set from filters
	const matchSet = $derived.by(() => {
		const q = searchQuery.trim().toLowerCase();
		const hasFilter = q.length > 0 || selectedState !== null || selectedTheme !== null;
		if (!hasFilter) return null;

		const set = new Set<string>();
		for (const fig of figures) {
			const key = `${fig.folder_id}/${fig.filename}`;
			// Search: match title or tags
			if (q.length > 0) {
				const inTitle = fig.title.toLowerCase().includes(q);
				const inTags = fig.tags.toLowerCase().includes(q);
				if (!inTitle && !inTags) continue;
			}
			// State filter
			if (selectedState !== null && fig.state !== selectedState) continue;
			// Theme filter
			if (selectedTheme !== null) {
				const tags = fig.tags
					.toLowerCase()
					.split(';')
					.map((t) => t.trim());
				if (!tags.includes(selectedTheme.toLowerCase())) continue;
			}
			set.add(key);
		}
		return set;
	});

	const matchCount = $derived(matchSet ? matchSet.size : figures.length);

	// ── Legend ──────────────────────────────────────────────────────────────
	const catCounts = $derived(
		figures.reduce(
			(acc, f) => {
				acc[f.category] = (acc[f.category] ?? 0) + 1;
				return acc;
			},
			{} as Record<string, number>
		)
	);

	// ── Detail lightbox ──────────────────────────────────────────────────────
	let activeItem = $state<FigureEntry | null>(null);
	let dialogOpen = $state(false);

	function openDetail(fig: FigureEntry) {
		activeItem = fig;
		dialogOpen = true;
		lbReset();
	}
	function getYear(id: string) {
		return id.match(/(\d{4})_/)?.[1] ?? '';
	}
	function getTags(raw: string) {
		return raw
			.split(';')
			.map((t) => t.trim())
			.filter(Boolean);
	}

	// ── Lightbox pan / zoom ───────────────────────────────────────────────────
	const LB_MIN = 0.5;
	const LB_MAX = 10;
	const LB_STEP = 0.25;

	let lbScale = $state(1);
	let lbTranslateX = $state(0);
	let lbTranslateY = $state(0);
	let lbDragging = $state(false);
	let lbLastX = 0;
	let lbLastY = 0;

	// pinch state
	let lbPinching = false;
	let lbPinchDist = 0;

	function lbReset() {
		lbScale = 1;
		lbTranslateX = 0;
		lbTranslateY = 0;
	}
	function lbZoomIn() {
		lbScale = Math.min(LB_MAX, lbScale + LB_STEP);
	}
	function lbZoomOut() {
		lbScale = Math.max(LB_MIN, lbScale - LB_STEP);
	}

	function lbOnWheel(e: WheelEvent) {
		e.preventDefault();
		const delta = -e.deltaY * 0.001;
		lbScale = Math.min(LB_MAX, Math.max(LB_MIN, lbScale * (1 + delta * 3)));
	}
	function lbOnMouseDown(e: MouseEvent) {
		lbDragging = true;
		lbLastX = e.clientX;
		lbLastY = e.clientY;
	}
	function lbOnMouseMove(e: MouseEvent) {
		if (!lbDragging) return;
		lbTranslateX += e.clientX - lbLastX;
		lbTranslateY += e.clientY - lbLastY;
		lbLastX = e.clientX;
		lbLastY = e.clientY;
	}
	function lbOnMouseUp() {
		lbDragging = false;
	}

	function pinchDist(t: TouchList) {
		const dx = t[0].clientX - t[1].clientX;
		const dy = t[0].clientY - t[1].clientY;
		return Math.hypot(dx, dy);
	}
	function lbOnTouchStart(e: TouchEvent) {
		if (e.touches.length === 2) {
			lbPinching = true;
			lbPinchDist = pinchDist(e.touches);
		} else if (e.touches.length === 1) {
			lbDragging = true;
			lbLastX = e.touches[0].clientX;
			lbLastY = e.touches[0].clientY;
		}
	}
	function lbOnTouchMove(e: TouchEvent) {
		e.preventDefault();
		if (lbPinching && e.touches.length === 2) {
			const d = pinchDist(e.touches);
			lbScale = Math.min(LB_MAX, Math.max(LB_MIN, lbScale * (d / lbPinchDist)));
			lbPinchDist = d;
		} else if (lbDragging && e.touches.length === 1) {
			lbTranslateX += e.touches[0].clientX - lbLastX;
			lbTranslateY += e.touches[0].clientY - lbLastY;
			lbLastX = e.touches[0].clientX;
			lbLastY = e.touches[0].clientY;
		}
	}
	function lbOnTouchEnd() {
		lbDragging = false;
		lbPinching = false;
	}

	// ── PixiJS renderer ────────────────────────────────────────────────────
	let canvasEl = $state<HTMLCanvasElement | null>(null);
	let renderer: TsneRenderer | null = null;
	let loading = $state(true);
	let containerW = $state(0);
	let containerH = $state(0);

	// Hover tooltip state
	let hoveredFig = $state<FigureEntry | null>(null);
	let tooltipX = $state(0);
	let tooltipY = $state(0);

	// Mount/destroy renderer — only depends on canvasEl binding
	$effect(() => {
		const canvas = canvasEl;
		if (!canvas) return;

		const r = new TsneRenderer();
		renderer = r;

		const initW = untrack(() => containerW) || W;
		const initH = untrack(() => containerH) || H;
		const initMode = untrack(() => mode);

		r.init({
			canvas,
			figures,
			atlasUrl: '/atlas/thumbnails.json',
			fullResUrls: figureImages,
			catColor,
			cellSize: CELL,
			gridCols: COLS,
			gridRows: ROWS,
			mapCols: layoutData.map_cols,
			mapRows: layoutData.map_rows,
			stateLabels: layoutData.state_labels,
			indiaOutline: indiaOutline as { polygons: [number, number][][][] },
			width: initW,
			height: initH,
			initialMode: initMode,
			onSpriteClick: openDetail,
			onSpriteHover: (fig, sx, sy) => {
				hoveredFig = fig;
				tooltipX = sx;
				tooltipY = sy;
			}
		}).then(() => {
			loading = false;
		});

		return () => {
			r.destroy();
			renderer = null;
		};
	});

	// React to mode changes
	$effect(() => {
		const m = mode;
		untrack(() => renderer?.setMode(m));
	});

	// React to filter changes — highlight matching figures and zoom to fit
	$effect(() => {
		const ms = matchSet;
		const m = mode;
		untrack(() => {
			renderer?.highlightFigures(ms);
			if (m === 'map') renderer?.zoomToFigures(ms);
		});
	});

	// React to container resize
	$effect(() => {
		const w = containerW;
		const h = containerH;
		if (w > 0 && h > 0) {
			untrack(() => renderer?.resize(w, h));
		}
	});

	function clearFilters() {
		searchQuery = '';
		selectedState = null;
		selectedTheme = null;
	}

	const hasFilters = $derived(
		searchQuery.trim().length > 0 || selectedState !== null || selectedTheme !== null
	);

	// ── Mobile drawer state ────────────────────────────────────────────────
	let filterDrawerOpen = $state(false);

	// ── Book-style title snippet ───────────────────────────────────────────
</script>

{#snippet bookTitle()}
	<header class="mx-auto max-w-80 text-center">
		<p class="m-0 mb-0.5 font-heading text-[0.7rem] tracking-[0.15em] text-foreground/90 uppercase">
			An Archive of
		</p>
		<p
			class="m-0 font-heading-rough text-[2.3rem] leading-none tracking-tight text-foreground uppercase"
		>
			Portraits
		</p>
		<div class="title-rule mx-6 -my-0.5 flex items-center gap-2.5">
			<span class="font-sans text-[0.85rem] tracking-[0.15em] text-foreground/90 italic"> of </span>
		</div>
		<p
			class="m-0 font-heading-rough text-[2.3rem] leading-none tracking-tight text-foreground uppercase"
		>
			Population
		</p>
	</header>
{/snippet}

<div class="mb-6 md:hidden">
	{@render bookTitle()}
</div>
<!-- ── Unified layout: flex-col on mobile, flex-row on desktop ────────────── -->
<div class="flex h-[calc(100svh-3rem)] flex-col md:h-auto md:flex-row md:gap-6">
	<!-- ═══ MOBILE: top bar (mode toggle + search) ═══════════════════════════ -->
	<div
		class="flex items-center gap-2 border-b border-foreground/15 py-2 backdrop-blur-sm md:hidden"
	>
		<span class="w-12 shrink-0 text-right font-sans text-[10px] text-muted-foreground">
			{matchCount}/{figures.length}
		</span>
		<div class="relative flex-1">
			<Input
				type="search"
				placeholder="Search…"
				bind:value={searchQuery}
				class="h-10 rounded-none border-foreground/30 bg-transparent  font-sans text-[11px]"
			/>
		</div>

		<div class="flex shrink-0 items-stretch border border-foreground">
			{#each MODES as { key, label } (key)}
				<Button
					onclick={() => switchMode(key)}
					class="px-3 py-1 font-sans text-xs tracking-widest uppercase transition-colors
						{mode === key
						? 'bg-foreground text-background hover:bg-foreground'
						: 'bg-transparent text-foreground hover:bg-foreground/8'}"
				>
					{label}
				</Button>
			{/each}
		</div>
	</div>

	<!-- ═══ DESKTOP: sidebar ═════════════════════════════════════════════════ -->
	<aside class="hidden w-100 shrink-0 flex-col items-center justify-center gap-5 md:flex">
		<div class="mb-6">
			{@render bookTitle()}
		</div>
		<div class="flex items-stretch border border-foreground">
			{#each MODES as { key, label } (key)}
				<Button
					onclick={() => switchMode(key)}
					class="flex-1 px-4 py-1.5 font-sans text-xs tracking-widest uppercase transition-colors
						{mode === key
						? 'bg-foreground text-background hover:bg-foreground'
						: 'bg-transparent text-foreground hover:bg-foreground/8'}"
				>
					{label}
				</Button>
			{/each}
		</div>
		<div>
			<Input
				type="search"
				placeholder="Search titles, tags…"
				bind:value={searchQuery}
				class="h-10 rounded-none border-foreground/30 bg-transparent font-sans text-xs"
			/>
		</div>
		<p class="mt-0.5 text-center font-sans text-[11px] text-muted-foreground">
			{matchCount} of {figures.length} figures
		</p>
		<div>
			<p
				class="mb-8 text-center font-sans text-[9px] font-bold tracking-wider text-foreground/60 uppercase"
			>
				State
			</p>
			<IndiaTileMap selected={selectedState} onselect={(s) => (selectedState = s)} />
		</div>
		<div>
			<p class="mb-2 font-sans text-[9px] font-bold tracking-wider text-foreground/60 uppercase">
				Themes
			</p>
			<div class="flex flex-wrap gap-1.5">
				{#each THEMES as tag (tag)}
					<button onclick={() => toggleTheme(tag)}>
						<Badge
							variant={selectedTheme === tag ? 'default' : 'outline'}
							class="rounded-none border-foreground/30 font-sans text-[9px] font-medium tracking-wider uppercase
								{selectedTheme === tag ? 'bg-foreground text-background' : ''}"
						>
							{tag}
						</Badge>
					</button>
				{/each}
			</div>
		</div>
		<button
			onclick={clearFilters}
			class="block font-sans text-[10px] tracking-wider text-foreground/50 underline underline-offset-2 hover:text-foreground/80 md:hidden"
		>
			Clear all filters
		</button>
	</aside>

	<!-- ═══ CANVAS (single shared instance) ══════════════════════════════════ -->
	<div class="flex min-h-0 min-w-0 flex-1 flex-col">
		<div
			bind:clientWidth={containerW}
			bind:clientHeight={containerH}
			class="tsne-canvas relative w-full overflow-hidden md:border md:border-foreground/20"
			style="--canvas-h: {H}px"
		>
			<canvas bind:this={canvasEl} class="block h-full w-full"></canvas>

			{#if loading}
				<div class="absolute inset-0 flex items-center justify-center">
					<p class="font-sans text-xs text-muted-foreground">Loading figures…</p>
				</div>
			{/if}

			<!-- Reset zoom -->
			<Button
				size="icon-sm"
				variant="outline"
				onclick={() => renderer?.resetZoom()}
				class="absolute top-2 right-2 z-10 rounded-sm border-foreground/30 bg-background/80 backdrop-blur-sm md:size-12"
				aria-label="Reset zoom"
			>
				<Maximize class="size-3.5 md:size-6" />
			</Button>

			<!-- Zoom in / out -->
			<div class="absolute right-2 bottom-2 z-10 flex flex-col gap-px">
				<Button
					size="icon-sm"
					variant="outline"
					onclick={() => renderer?.zoomIn()}
					class="rounded-none rounded-t-sm border-foreground/30 bg-background/80 backdrop-blur-sm md:size-12"
					aria-label="Zoom in"
				>
					<Plus class="size-3.5 md:size-6" />
				</Button>
				<Button
					size="icon-sm"
					variant="outline"
					onclick={() => renderer?.zoomOut()}
					class="rounded-none rounded-b-sm border-foreground/30 bg-background/80 backdrop-blur-sm md:size-12"
					aria-label="Zoom out"
				>
					<Minus class="size-3.5 md:size-6" />
				</Button>
			</div>

			<!-- Hover tooltip -->
			{#if hoveredFig}
				<div
					class="pointer-events-none absolute z-10 max-w-[200px] rounded bg-black/85 px-2 py-1 font-sans text-[10px] leading-tight text-white shadow-md"
					style="left:{tooltipX + 12}px; top:{tooltipY - 8}px;"
				>
					{hoveredFig.title}
				</div>
			{/if}
		</div>
	</div>

	<!-- ═══ MOBILE: bottom bar (filter trigger + active badges) ══════════════ -->
	<div
		class="mobile-bottom-bar flex flex-row-reverse items-center gap-2 overflow-x-scroll border-t border-foreground/15 py-2 backdrop-blur-sm md:hidden"
	>
		<Button
			variant="outline"
			onclick={() => (filterDrawerOpen = true)}
			class=" gap-1.5 rounded-none border-foreground/30 px-3 font-sans text-xs tracking-widest uppercase"
		>
			<SlidersHorizontal class="size-4" />
			Filters
		</Button>
		{#if selectedState}
			<Button
				variant="link"
				onclick={() => (selectedState = null)}
				class="flex items-center gap-1 border border-foreground/30 px-2  py-1 font-sans text-xs font-medium tracking-wider text-black uppercase"
			>
				{selectedState}
				<X class="size-2.5" />
			</Button>
		{/if}
		{#if selectedTheme}
			<Button
				variant="link"
				onclick={() => (selectedTheme = null)}
				class="flex items-center gap-1 border border-foreground/30 px-2  py-1 font-sans text-xs font-medium tracking-wider text-black uppercase"
			>
				{selectedTheme}
				<X class="size-2.5" />
			</Button>
		{/if}
	</div>
</div>

<!-- ── Mobile filter drawer (outside main flex) ───────────────────────────── -->
<Drawer.Root bind:open={filterDrawerOpen} direction="bottom">
	<Drawer.Content class="rounded-none border-foreground/20">
		<div class="mx-auto max-h-[70vh] w-full max-w-md overflow-y-auto px-5 pt-2 pb-6">
			<div class="mb-5">
				<p
					class="mb-4 text-center font-sans text-[9px] font-bold tracking-wider text-foreground/60 uppercase"
				>
					State
				</p>
				<div class="flex justify-center">
					<IndiaTileMap selected={selectedState} onselect={(s) => (selectedState = s)} />
				</div>
			</div>
			<div class="mb-4">
				<p class="mb-2 font-sans text-[9px] font-bold tracking-wider text-foreground/60 uppercase">
					Themes
				</p>
				<div class="flex flex-wrap gap-1.5">
					{#each THEMES as tag (tag)}
						<button onclick={() => toggleTheme(tag)}>
							<Badge
								variant={selectedTheme === tag ? 'default' : 'outline'}
								class="rounded-none border-foreground/30 font-sans text-[9px] font-medium tracking-wider uppercase
									{selectedTheme === tag ? 'bg-foreground text-background' : ''}"
							>
								{tag}
							</Badge>
						</button>
					{/each}
				</div>
			</div>
		</div>
	</Drawer.Content>
</Drawer.Root>
{#if hasFilters}
	<button
		onclick={clearFilters}
		class="mt-2 w-full text-center font-sans text-[10px] tracking-wider text-foreground/50 underline underline-offset-2 hover:text-foreground/80"
	>
		Clear all filters
	</button>
{/if}
<!-- ── Detail Lightbox ────────────────────────────────────────────────────────── -->
<Dialog.Root bind:open={dialogOpen}>
	<Dialog.Content
		class="paper-texture w-full! max-w-[min(880px,calc(100vw-2rem))]! overflow-hidden rounded-none border-2 border-foreground bg-[#1E1E1E] p-0 shadow-[0_8px_40px_rgba(0,0,0,0.25)]"
		showCloseButton={true}
	>
		{#if activeItem}
			<div class="lightbox-wrap">
				<!-- ── Image area ── -->
				<!-- svelte-ignore a11y_no_noninteractive_element_interactions a11y_no_static_element_interactions -->
				<div
					class="lightbox-stage"
					role="presentation"
					tabindex="-1"
					onwheel={lbOnWheel}
					onmousedown={lbOnMouseDown}
					onmousemove={lbOnMouseMove}
					onmouseup={lbOnMouseUp}
					onmouseleave={lbOnMouseUp}
					ontouchstart={lbOnTouchStart}
					ontouchmove={lbOnTouchMove}
					ontouchend={lbOnTouchEnd}
				>
					<img
						src={getImgUrl(activeItem.folder_id, activeItem.filename)}
						alt={activeItem.title}
						class="lightbox-img"
						style="transform: translate({lbTranslateX}px, {lbTranslateY}px) scale({lbScale}); cursor: {lbDragging
							? 'grabbing'
							: 'grab'};"
						draggable="false"
					/>

					<!-- Zoom controls — top-left inside image area -->
					<div class="lb-zoom">
						<button onclick={lbZoomIn} aria-label="Zoom in"><Plus class="size-3" /></button>
						<button onclick={lbZoomOut} aria-label="Zoom out"><Minus class="size-3" /></button>
						<button onclick={lbReset} aria-label="Reset zoom"><Maximize class="size-3" /></button>
					</div>
				</div>

				<!-- ── Footer strip ── -->
				<div
					class="flex flex-col items-center justify-between gap-4 bg-background px-4 py-4 md:flex-row"
				>
					<div class="lightbox-footer-meta">
						<h2 class="lb-title text-center md:text-left">{activeItem.title}</h2>
					</div>
					<Button
						href="#view-document"
						variant="default"
						size="lg"
						class="bg-foreground text-background"
						onclick={(e) => e.preventDefault()}
						aria-label="View source document (coming soon)"
					>
						View Document
					</Button>
				</div>
			</div>
		{/if}
	</Dialog.Content>
</Dialog.Root>

<style>
	/* Decorative flanking lines around "of" — pseudo-elements need vanilla CSS */
	.title-rule::before,
	.title-rule::after {
		content: '';
		flex: 1;
		height: 1px;
		background: var(--foreground);
		opacity: 0.95;
	}
	/* Mobile: canvas fills remaining flex space */
	.tsne-canvas {
		flex: 1;
		min-height: 0;
	}
	/* Desktop: fixed height from layout data */
	@media (min-width: 768px) {
		.tsne-canvas {
			flex: none;
			height: min(80vh, var(--canvas-h));
		}
	}

	/* Fade-out gradient on the overflow edge of the bottom bar */
	.mobile-bottom-bar {
		-webkit-mask-image: linear-gradient(to right, transparent, black 24px, black);
		mask-image: linear-gradient(to right, transparent, black 24px, black);
	}

	/* ── Detail Lightbox ── */
	.lightbox-wrap {
		display: flex;
		flex-direction: column;
		width: 100%;
		height: 80vh; /* Fixed height for the dialog content */
		max-height: 800px;
	}

	.lightbox-stage {
		position: relative;
		flex: 1;
		min-height: 0;
		overflow: hidden;
		background: rgba(0, 0, 0, 0.03); /* slight contrast against paper */
		border-bottom: 1px solid var(--foreground, #000);
		touch-action: none;
		user-select: none;
		-webkit-user-select: none;
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.lightbox-img {
		max-width: 100%;
		max-height: 100%;
		object-fit: contain;
		pointer-events: none;
		transform-origin: center center;
		will-change: transform;
		transition: transform 0.05s linear;
	}

	.lb-zoom {
		position: absolute;
		top: 0.75rem;
		left: 0.75rem;
		z-index: 10;
		display: flex;
		flex-direction: column;
		gap: 1px;
	}
	.lb-zoom button {
		display: flex;
		align-items: center;
		justify-content: center;
		width: 1.75rem;
		height: 1.75rem;
		border: 1px solid var(--foreground, #000);
		background: rgba(255, 255, 255, 1);
		backdrop-filter: blur(4px);
		cursor: pointer;
		transition: background 0.15s;
		color: var(--foreground, #000);
	}
	.lb-zoom button:hover {
		background: #fff;
	}

	.lightbox-footer-meta {
		display: flex;
		flex-direction: column;
		gap: 0.25rem;
	}

	.lb-title {
		font-family: var(--font-heading, serif);
		font-size: clamp(1rem, 2.5vw, 1.5rem);
		font-weight: 500;
		letter-spacing: -0.01em;
		text-transform: uppercase;
		line-height: 1.1;
		margin: 0;
		color: var(--foreground, #000);
	}
</style>
