<script lang="ts">
	import layoutData from '$lib/assets/images/tsne_layout.json';
	import * as Dialog from '$lib/components/ui/dialog/index.js';
	import { untrack } from 'svelte';
	import { TsneRenderer, type FigureEntry, type Mode } from './tsne-renderer.js';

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

	// ── Mode ────────────────────────────────────────────────────────────────
	let mode = $state<Mode>('grid');

	const MODES: { key: Mode; label: string; hint: string }[] = [
		{ key: 'grid', label: 'Grid', hint: 'RasterFairy — grid order preserves visual similarity' },
		{
			key: 'map',
			label: 'States',
			hint: 'Cartogram — figures placed within their state of origin'
		}
	];

	function switchMode(next: Mode) {
		if (next === mode) return;
		mode = next;
	}

	// ── Legend ──────────────────────────────────────────────────────────────
	const catCounts = $derived(
		layoutData.figures.reduce(
			(acc, f) => {
				acc[f.category] = (acc[f.category] ?? 0) + 1;
				return acc;
			},
			{} as Record<string, number>
		)
	);
	const legend = $derived(Object.entries(catCounts).sort((a, b) => b[1] - a[1]));

	// ── Detail dialog ───────────────────────────────────────────────────────
	let activeItem = $state<FigureEntry | null>(null);
	let dialogOpen = $state(false);

	function openDetail(fig: FigureEntry) {
		activeItem = fig;
		dialogOpen = true;
	}
	function getYear(id: string) {
		return id.match(/_(\d{4})_/)?.[1] ?? '';
	}
	function getTags(raw: string) {
		return raw
			.split(';')
			.map((t) => t.trim())
			.filter(Boolean);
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

		// Read current values without creating reactive dependencies
		const initW = untrack(() => containerW) || W;
		const initH = untrack(() => containerH) || H;
		const initMode = untrack(() => mode);

		r.init({
			canvas,
			figures: layoutData.figures as FigureEntry[],
			atlasUrl: '/atlas/thumbnails.json',
			fullResUrls: figureImages,
			catColor,
			cellSize: CELL,
			gridCols: COLS,
			gridRows: ROWS,
			mapCols: layoutData.map_cols,
			mapRows: layoutData.map_rows,
			stateLabels: layoutData.state_labels,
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

	// React to container resize
	$effect(() => {
		const w = containerW;
		const h = containerH;
		if (w > 0 && h > 0) {
			untrack(() => renderer?.resize(w, h));
		}
	});
</script>

<!-- ── Header ───────────────────────────────────────────────────────────────── -->
<div class="mb-5 flex flex-wrap items-end justify-between gap-4">
	<div>
		<p class="mt-0.5 font-sans text-xs text-muted-foreground">
			{layoutData.figures.length} figures · clustered by appearance
		</p>
	</div>

	<div class="flex items-stretch border border-foreground">
		{#each MODES as { key, label } (key)}
			<button
				onclick={() => switchMode(key)}
				class="px-4 py-1.5 font-sans text-xs tracking-widest uppercase transition-colors
					{mode === key
					? 'bg-foreground text-background'
					: 'bg-transparent text-foreground hover:bg-foreground/8'}"
			>
				{label}
			</button>
		{/each}
	</div>
</div>

<!-- ── Legend ───────────────────────────────────────────────────────────────── -->
<div class="mb-4 flex flex-wrap gap-x-4 gap-y-1.5">
	{#each legend as [cat, count] (cat)}
		<span class="flex items-center gap-1.5 font-sans text-[10px] text-muted-foreground">
			<span class="inline-block size-2 shrink-0 rounded-full" style="background:{catColor(cat)}"
			></span>
			{cat}
			<span class="opacity-50">({count})</span>
		</span>
	{/each}
</div>

<!-- ── PixiJS Canvas ───────────────────────────────────────────────────────── -->
<div
	bind:clientWidth={containerW}
	bind:clientHeight={containerH}
	class="relative w-full max-w-5xl overflow-hidden border border-foreground/20 bg-[oklch(0.975_0.004_80)]"
	style="height: min(80vh, {H}px);"
>
	<canvas bind:this={canvasEl} class="block h-full w-full"></canvas>

	{#if loading}
		<div class="absolute inset-0 flex items-center justify-center bg-[oklch(0.975_0.004_80)]">
			<p class="font-sans text-xs text-muted-foreground">Loading figures…</p>
		</div>
	{/if}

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

<!-- ── Detail Dialog ─────────────────────────────────────────────────────────── -->
<Dialog.Root bind:open={dialogOpen}>
	<Dialog.Content
		class="paper-texture w-full! max-w-[min(960px,calc(100vw-2rem))]! overflow-hidden rounded-none border-2 border-foreground p-0 shadow-[0_8px_30px_rgba(0,0,0,0.3)]"
		showCloseButton={true}
	>
		{#if activeItem}
			<div
				class="grid w-full overflow-hidden max-sm:grid-cols-1 max-sm:overflow-y-auto sm:h-[min(650px,85vh)] sm:grid-cols-[1.2fr_1fr]"
			>
				<div
					class="flex min-h-0 items-center justify-center border-foreground bg-foreground/5 p-6 max-sm:min-h-[250px] max-sm:border-b sm:border-r sm:p-8"
				>
					<img
						src={getImgUrl(activeItem.folder_id, activeItem.filename)}
						alt={activeItem.title}
						class="block max-h-full max-w-full object-contain shadow-sm max-sm:max-h-[280px]"
					/>
				</div>

				<div
					class="flex flex-col overflow-y-auto bg-white/40 p-6 font-serif text-foreground sm:p-8"
				>
					<div class="mb-5 flex items-end justify-between border-b border-foreground pb-2">
						<span class="flex items-center gap-2">
							<span
								class="inline-block size-2.5 rounded-full"
								style="background:{catColor(activeItem.category)}"
							></span>
							<span class="font-sans text-[10px] font-bold tracking-widest uppercase"
								>{activeItem.category}</span
							>
						</span>
						<span class="font-sans text-[10px] font-bold tracking-widest"
							>VOL. {getYear(activeItem.folder_id)}</span
						>
					</div>

					<h2
						class="mb-4 text-center font-heading text-lg leading-tight font-medium tracking-tight text-balance uppercase sm:text-2xl"
					>
						{activeItem.title}
					</h2>

					{#if activeItem.tags}
						<div class="mb-6 flex flex-wrap gap-1.5">
							{#each getTags(activeItem.tags) as tag (tag)}
								<span
									class="border border-foreground/40 bg-foreground/5 px-1.5 py-0.5 font-sans text-[8.5px] font-bold tracking-widest uppercase"
									>{tag}</span
								>
							{/each}
						</div>
					{/if}

					<div class="mt-auto border-t border-foreground pt-3 opacity-90">
						<div
							class="mb-1 font-sans text-[9px] font-bold tracking-wider text-foreground/70 uppercase"
						>
							Source
						</div>
						<div class="font-sans text-[10px] leading-snug font-medium uppercase">
							{activeItem.folder_id} / {activeItem.filename}
						</div>
					</div>
				</div>
			</div>
		{/if}
	</Dialog.Content>
</Dialog.Root>
