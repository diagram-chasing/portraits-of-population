<script lang="ts">
	import layoutData from '$lib/assets/images/tsne_layout.json';
	import * as Dialog from '$lib/components/ui/dialog/index.js';

	type FigureEntry = (typeof layoutData.figures)[number];
	type Mode = 'grid' | 'visual';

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
	const CELL = layoutData.cell_size; // 60
	const COLS = layoutData.grid_cols; // 28
	const ROWS = layoutData.grid_rows; // 25
	const IMG = CELL - 4;
	const W = COLS * CELL; // 1680
	const H = ROWS * CELL; // 1500

	// ── Responsive scale ────────────────────────────────────────────────────
	// Bind to outer wrapper width; scale the canvas down to fit, never up.
	let containerW = $state(0);
	const scale = $derived(containerW > 0 ? Math.min(1, containerW / W) : 1);

	// ── Mode ────────────────────────────────────────────────────────────────
	let mode = $state<Mode>('grid');
	let animating = $state(false);

	const MODES: { key: Mode; label: string; hint: string }[] = [
		{ key: 'grid', label: 'Grid', hint: 'RasterFairy — grid order preserves visual similarity' },
		{
			key: 'visual',
			label: 'Scatter',
			hint: 't-SNE on pixel structure & colour — chart families cluster together'
		}
	];

	function switchMode(next: Mode) {
		if (next === mode) return;
		animating = true;
		mode = next;
		setTimeout(() => (animating = false), 700);
	}

	// ── Per-figure position ─────────────────────────────────────────────────
	function pos(fig: FigureEntry) {
		if (mode === 'grid') return { x: fig.grid_col * CELL, y: fig.grid_row * CELL };
		return { x: fig.vx * CELL, y: fig.vy * CELL };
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

<!-- ── Responsive canvas wrapper ─────────────────────────────────────────────── -->
<!--
  The canvas lives in fixed pixel space (W × H).
  We bind the outer div's width and scale the canvas to fit,
  then set the outer div's height to the scaled canvas height
  so the document flow is correct.
-->
<div
	bind:clientWidth={containerW}
	class="w-full overflow-hidden border border-foreground/20 bg-[oklch(0.975_0.004_80)]"
	style="height:{H * scale}px;"
>
	<div
		class="relative"
		style="
			width:{W}px;
			height:{H}px;
			transform:scale({scale});
			transform-origin:top left;
			position:absolute;
		"
	>
		{#each layoutData.figures as fig (`${fig.folder_id}/${fig.filename}`)}
			{@const { x, y } = pos(fig)}
			{@const url = getImgUrl(fig.folder_id, fig.filename)}
			<button
				onclick={() => openDetail(fig)}
				aria-label={fig.title}
				class="group absolute overflow-hidden p-0 focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-foreground"
				style="
					width:{IMG}px;
					height:{IMG}px;
					transform:translate({x}px,{y}px);
					transition:{animating ? 'transform 0.65s cubic-bezier(0.4,0,0.2,1)' : 'none'};
					will-change:transform;
				"
			>
				{#if url}
					<img
						src={url}
						alt={fig.title}
						loading="lazy"
						decoding="async"
						class="h-full w-full object-cover"
					/>
				{:else}
					<div class="h-full w-full bg-muted/40"></div>
				{/if}

				<!-- Category dot -->
				<span
					class="absolute top-[3px] right-[3px] size-[6px] rounded-full opacity-80 ring-[0.5px] ring-black/10"
					style="background:{catColor(fig.category)}"
					aria-hidden="true"
				></span>

				<!-- Hover title -->
				<div
					class="pointer-events-none absolute inset-0 flex items-end bg-linear-to-t from-black/85 via-black/20 to-transparent p-1 opacity-0 transition-opacity duration-150 group-hover:opacity-100 group-focus-visible:opacity-100"
				>
					<span class="line-clamp-2 font-sans text-[7px] leading-tight text-white">{fig.title}</span
					>
				</div>
			</button>
		{/each}
	</div>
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
