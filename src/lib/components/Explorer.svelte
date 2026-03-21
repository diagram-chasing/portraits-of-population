<script lang="ts">
	import layoutData from '$lib/data/layout.json';
	import * as Dialog from '$lib/components/ui/dialog/index.js';
	import * as Sheet from '$lib/components/ui/sheet/index.js';
	import { untrack } from 'svelte';
	import { on } from 'svelte/events';
	import { fade, fly } from 'svelte/transition';
	import { cubicOut, cubicIn } from 'svelte/easing';
	import {
		TsneRenderer,
		type FigureEntry,
		type Mode,
		type StateLabel
	} from './utils/tsne-renderer.js';
	import Plus from '@lucide/svelte/icons/plus';
	import Minus from '@lucide/svelte/icons/minus';
	import Maximize from '@lucide/svelte/icons/maximize';
	import X from '@lucide/svelte/icons/x';
	import List from '@lucide/svelte/icons/list';
	import Link from '@lucide/svelte/icons/link';
	import Check from '@lucide/svelte/icons/check';
	import * as ButtonGroup from '$lib/components/ui/button-group/index.js';
	import IndiaTileMap from './MapSelector.svelte';
	import Button from './ui/button/button.svelte';
	import SearchCombobox from './SearchCombobox.svelte';
	import TagIndex from './TagIndex.svelte';
	import ExplorerGuide from './ExplorerGuide.svelte';
	import { ScrollArea } from '$lib/components/ui/scroll-area/index.js';
	import { Skeleton } from '$lib/components/ui/skeleton/index.js';
	import { panzoom } from '$lib/components/utils/panzoom';
	import { MediaQuery } from 'svelte/reactivity';

	import { page } from '$app/state';
	import { replaceState } from '$app/navigation';
	import { base } from '$app/paths';
	import atlasData from '$lib/assets/atlas/thumbnails.json';

	let { standalone = false } = $props<{ standalone?: boolean }>();

	const STATE_GEO_TAGS = new Set([
		'geo:andhra_pradesh',
		'geo:arunachal_pradesh',
		'geo:assam',
		'geo:bihar',
		'geo:chandigarh',
		'geo:delhi',
		'geo:goa',
		'geo:gujarat',
		'geo:haryana',
		'geo:himachal_pradesh',
		'geo:jammu_and_kashmir',
		'geo:karnataka',
		'geo:kerala',
		'geo:lakshadweep',
		'geo:madhya_pradesh',
		'geo:maharashtra',
		'geo:manipur',
		'geo:meghalaya',
		'geo:mizoram',
		'geo:nagaland',
		'geo:orissa',
		'geo:rajasthan',
		'geo:sikkim',
		'geo:tamil_nadu',
		'geo:tripura',
		'geo:uttar_pradesh',
		'geo:west_bengal',
		'geo:andaman_and_nicobar',
		'geo:daman_and_diu',
		'geo:pondicherry',
		'geo:mysore'
	]);

	const figureImages = import.meta.glob('/src/lib/assets/figures/*/images/*.png', {
		query: '?url',
		import: 'default',
		eager: true
	}) as Record<string, string>;

	function getImgUrl(folder_id: string, filename: string) {
		return figureImages[`/src/lib/assets/figures/${folder_id}/images/${filename}`] ?? '';
	}

	const CELL = layoutData.cell_size;
	const COLS = layoutData.grid_cols;
	const ROWS = layoutData.grid_rows;
	const W = COLS * CELL;
	const H = ROWS * CELL;
	const figures = layoutData.figures as FigureEntry[];

	let mode = $state<Mode>('grid');

	const MODES: { key: Mode; label: string }[] = [
		{ key: 'grid', label: 'Similarity' },
		{ key: 'map', label: 'States' }
	];

	function switchMode(next: Mode) {
		if (next === mode) return;
		mode = next;
	}

	let searchQuery = $state('');
	let selectedState = $state<string | null>(null);
	let selectedTheme = $state<string | null>(null);

	const matchSet = $derived.by(() => {
		const q = searchQuery.trim().toLowerCase();
		const hasFilter = q.length > 0 || selectedState !== null || selectedTheme !== null;
		if (!hasFilter) return null;

		const set = new Set<string>();
		for (const fig of figures) {
			const key = `${fig.folder_id}/${fig.filename}`;
			if (q.length > 0) {
				const inTitle = fig.title.toLowerCase().includes(q);
				const inTags = fig.tags.toLowerCase().includes(q);
				const inCategory = fig.category.toLowerCase().includes(q);
				if (!inTitle && !inTags && !inCategory) continue;
			}
			if (selectedState !== null && fig.state !== selectedState) continue;
			if (selectedTheme !== null) {
				if (selectedTheme.startsWith('category:')) {
					if (fig.category?.trim() !== selectedTheme.slice(9)) continue;
				} else {
					const tags = fig.tags
						.toLowerCase()
						.split(';')
						.map((t) => t.trim());
					if (!tags.includes(selectedTheme.toLowerCase())) continue;
				}
			}
			set.add(key);
		}
		return set;
	});

	const reducedMotion = new MediaQuery('(prefers-reduced-motion: reduce)');

	const visibleFigures = $derived.by(() => {
		if (matchSet === null) return figures;
		return figures.filter((f) => matchSet.has(`${f.folder_id}/${f.filename}`));
	});

	let activeItem = $state<FigureEntry | null>(null);
	let dialogOpen = $state(false);
	let imageLoading = $state(false);

	const lightboxApi = { zoomIn: () => {}, zoomOut: () => {}, reset: () => {} };

	function openDetail(fig: FigureEntry) {
		activeItem = fig;
		imageLoading = true;
		dialogOpen = true;
		lightboxApi.reset();
	}

	let canvasEl = $state<HTMLCanvasElement | null>(null);
	let renderer: TsneRenderer | null = null;
	let loading = $state(true);
	let containerW = $state(0);
	let containerH = $state(0);
	let atlasImageUrl = $state('');

	let hoveredFig = $state<FigureEntry | null>(null);
	let tooltipX = $state(0);
	let tooltipY = $state(0);

	let copied = $state(false);
	let guideOpen = $state(false);

	$effect(() => {
		const canvas = canvasEl;
		if (!canvas) return;

		const r = new TsneRenderer();
		renderer = r;

		const initW = untrack(() => containerW) || W;
		const initH = untrack(() => containerH) || H;
		const initMode = untrack(() => mode);

		let cancelled = false;

		import('$lib/assets/atlas/thumbnails.webp?url').then((m) => {
			if (cancelled) return;
			atlasImageUrl = m.default;

			r.init({
				canvas,
				figures,
				atlasData,
				atlasImageUrl: m.default,
				fullResUrls: figureImages,
				cellSize: CELL,
				gridCols: COLS,
				gridRows: ROWS,
				mapCols: layoutData.map_cols,
				mapRows: layoutData.map_rows,
				stateLabels: layoutData.state_labels as StateLabel[],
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
				if (cancelled) return;
				loading = false;

				const ms = untrack(() => matchSet);
				const hasNonStateFilter = untrack(() => !!(searchQuery || selectedTheme));
				if (ms && ms.size > 0) {
					r.highlightFigures(ms);
					r.setLabelsDimmed(mode === 'map' && hasNonStateFilter);
					r.zoomToFigures(ms);
				} else {
					r.resetZoom();
				}
			});
		});

		return () => {
			cancelled = true;
			r.destroy();
			renderer = null;
		};
	});

	$effect(() => {
		const m = mode;
		untrack(() => renderer?.setMode(m));
	});

	$effect(() => {
		const ms = matchSet;
		const m = mode;
		const hasNonStateFilter = !!(searchQuery || selectedTheme);

		untrack(() => {
			renderer?.highlightFigures(ms);
			renderer?.setLabelsDimmed(m === 'map' && hasNonStateFilter && !!ms && ms.size > 0);

			if (ms && ms.size > 0) {
				renderer?.zoomToFigures(ms);
			} else if (ms === null) {
				renderer?.resetZoom();
			}
		});
	});

	$effect(() => {
		const w = containerW;
		const h = containerH;
		if (w > 0 && h > 0) untrack(() => renderer?.resize(w, h));
	});

	$effect(() => {
		if (!dialogOpen) {
			activeItem = null;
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

	function handleSearchTitle(query: string) {
		selectedState = null;
		selectedTheme = null;
		searchQuery = query;
	}

	function handleSelectState(state: string | null) {
		if (!state) {
			selectedState = null;
			return;
		}
		searchQuery = '';
		selectedTheme = null;
		selectedState = state;
	}

	function handleSelectTheme(tag: string) {
		searchQuery = '';
		selectedState = null;
		selectedTheme = tag;
	}

	function readableTag(tag: string): string {
		const colon = tag.indexOf(':');
		const value = colon === -1 ? tag : tag.slice(colon + 1);
		return value.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
	}

	const activeFilterLabel = $derived.by(() => {
		if (searchQuery.trim()) return `"${searchQuery.trim()}"`;
		if (selectedState) return selectedState;
		if (selectedTheme) return readableTag(selectedTheme);
		return '';
	});

	let sheetOpen = $state(false);

	$effect(() => on(document, 'portrait:open-guide', () => (guideOpen = true)));

	function handleIndexSelectTheme(tag: string) {
		handleSelectTheme(tag);
		sheetOpen = false;
	}

	$effect.pre(() => {
		if (!standalone) return;

		const params = page.url.searchParams;
		if (params.has('q')) searchQuery = params.get('q')!;
		if (params.has('state')) selectedState = params.get('state');
		if (params.has('theme')) selectedTheme = params.get('theme');
		if (params.has('mode')) mode = params.get('mode') as Mode;
		if (params.has('fig')) {
			const figParam = params.get('fig');
			const found = figures.find(
				(f) => `${f.folder_id}/${f.filename.replace(/\.png$/i, '')}` === figParam
			);
			if (found) openDetail(found);
		}
	});

	function generatePermalink(includeFig = false) {
		const p = new URLSearchParams();
		if (searchQuery) p.set('q', searchQuery);
		if (selectedState) p.set('state', selectedState);
		if (selectedTheme) p.set('theme', selectedTheme);

		if (includeFig && activeItem) {
			p.set('fig', `${activeItem.folder_id}/${activeItem.filename.replace(/\.png$/i, '')}`);
		}

		if (
			(searchQuery || selectedState || selectedTheme || (includeFig && activeItem)) &&
			mode !== 'grid'
		) {
			p.set('mode', mode);
		}

		const exploreUrl =
			window.location.origin + base + '/explore' + (p.size > 0 ? '?' + p.toString() : '');

		if (standalone) {
			replaceState(exploreUrl, {});
		}

		navigator.clipboard.writeText(exploreUrl);
		copied = true;
		setTimeout(() => {
			copied = false;
		}, 2000);
	}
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

{#snippet sidebarLabel(text: string)}
	<p class="mb-1.5 font-heading text-xs font-bold tracking-wide text-foreground/80 uppercase">
		{text}
	</p>
{/snippet}

{#snippet modeTabs(containerClass: string = '')}
	<div
		class="flex items-stretch border border-foreground {containerClass}"
		role="group"
		aria-label="View layout"
	>
		{#each MODES as { key, label } (key)}
			<Button
				onclick={() => switchMode(key)}
				aria-pressed={mode === key}
				class="flex-1 px-4 py-1.5 font-sans text-xs tracking-widest uppercase transition-colors
          {mode === key
					? 'bg-foreground text-background hover:bg-foreground'
					: 'bg-transparent text-foreground/50 hover:bg-foreground/8'}"
			>
				{label}
			</Button>
		{/each}
	</div>
{/snippet}

{#snippet zoomGroup(
	onIn: () => void,
	onOut: () => void,
	onReset: () => void,
	containerClass: string
)}
	<div class="flex flex-col gap-px {containerClass}">
		<Button
			size="icon-sm"
			variant="outline"
			onclick={onReset}
			class="rounded-none rounded-t-sm border-foreground/30 bg-background/80 backdrop-blur-sm md:size-10"
			aria-label="Reset zoom"
		>
			<Maximize class="size-3.5 md:size-5" />
		</Button>
		<Button
			size="icon-sm"
			variant="outline"
			onclick={onIn}
			class="rounded-none border-t-0 border-b-0 border-foreground/30 bg-background/80 backdrop-blur-sm md:size-10"
			aria-label="Zoom in"
		>
			<Plus class="size-3.5 md:size-5" />
		</Button>
		<Button
			size="icon-sm"
			variant="outline"
			onclick={onOut}
			class="rounded-none rounded-b-sm border-foreground/30 bg-background/80 backdrop-blur-sm md:size-10"
			aria-label="Zoom out"
		>
			<Minus class="size-3.5 md:size-5" />
		</Button>
	</div>
{/snippet}

<div class="mb-4">
	{@render bookTitle()}
</div>

<div class="mb-4 text-center">
	<Button
		variant="default"
		class="border border-foreground bg-foreground text-background"
		onclick={() => (guideOpen = true)}>How to use this archive</Button
	>
</div>

<div class="flex flex-col md:h-auto md:flex-row md:gap-6">
	<div class="flex flex-col md:hidden">
		<div class="flex items-center gap-2 pt-2">
			<SearchCombobox
				{figures}
				{searchQuery}
				{selectedState}
				{selectedTheme}
				onClearSearch={clearFilters}
				onSearchTitle={handleSearchTitle}
				onSelectState={handleSelectState}
				onSelectTheme={handleSelectTheme}
				class="min-w-0 flex-1"
			/>

			<Button
				variant="outline"
				onclick={() => (sheetOpen = true)}
				class="h-10 shrink-0 gap-1.5 rounded-none border-foreground/30 px-3 font-sans text-xs tracking-widest uppercase"
			>
				<List class="size-3.5" />
				Browse
			</Button>
		</div>
		<div class="py-2">
			{@render modeTabs('w-full')}
		</div>
	</div>

	<aside class="hidden w-120 shrink-0 flex-col items-center justify-center gap-5 px-4 md:flex">
		<div class="w-full">
			<div class="flex items-center gap-2">
				<SearchCombobox
					{figures}
					{searchQuery}
					{selectedState}
					{selectedTheme}
					onClearSearch={clearFilters}
					onSearchTitle={handleSearchTitle}
					onSelectState={handleSelectState}
					onSelectTheme={handleSelectTheme}
					class="min-w-0 flex-1"
				/>
				<Button
					variant="outline"
					disabled={!hasFilters}
					onclick={clearFilters}
					class="h-10 shrink-0 gap-1 rounded-none border-foreground/30 px-3 font-sans text-xs tracking-widest uppercase"
				>
					<X class="size-3" />
					Clear
				</Button>
			</div>

			<div class="mt-6">
				{@render sidebarLabel('Layout')}
				{@render modeTabs()}
			</div>
		</div>

		<div class="w-full">
			{@render sidebarLabel('Filter by State')}
			<IndiaTileMap selected={selectedState} onselect={handleSelectState} />
		</div>
		<div class="mr-auto hidden w-full max-w-[280px] md:block">
			<TagIndex {figures} {selectedTheme} onSelectTheme={handleSelectTheme} />
		</div>
	</aside>

	<div class="relative flex min-h-0 min-w-0 flex-1 flex-col">
		<div aria-live="polite" aria-atomic="true" class="sr-only" role="status">
			{#if matchSet !== null}
				{matchSet.size} figure{matchSet.size === 1 ? '' : 's'} match the current filter
			{/if}
		</div>
		<div
			bind:clientWidth={containerW}
			bind:clientHeight={containerH}
			class="tsne-canvas relative w-full flex-none overflow-hidden md:border md:border-foreground/20"
			class:tsne-canvas--standalone={standalone}
			style="--canvas-h: {H}px"
		>
			<canvas bind:this={canvasEl} class="block h-full w-full" aria-hidden="true"></canvas>
			<div
				class="sr-only"
				role="region"
				aria-label="Figure list"
				aria-live="polite"
				aria-atomic="false"
			>
				<p>{visibleFigures.length} figure{visibleFigures.length === 1 ? '' : 's'} shown</p>
				<ul>
					{#each visibleFigures as fig (`${fig.folder_id}/${fig.filename}`)}
						<li>
							<button onclick={() => openDetail(fig)}>
								{fig.title} — {fig.state} ({fig.category})
							</button>
						</li>
					{/each}
				</ul>
			</div>
			{#if loading}
				<div
					class="absolute inset-0 flex items-center justify-center"
					role="status"
					aria-live="polite"
				>
					<p class="font-sans text-xs text-muted-foreground">Loading figures…</p>
				</div>
			{/if}
			<!-- Desktop: unified button cluster, bottom-left -->
			<ButtonGroup.Root
				orientation="vertical"
				aria-label="Canvas controls"
				class="absolute bottom-3 left-3 z-10 hidden md:flex"
			>
				<ButtonGroup.Root orientation="vertical">
					<Button
						size="icon"
						variant="outline"
						onclick={() => renderer?.resetZoom()}
						class="border-foreground/30 bg-background/80 backdrop-blur-sm"
						aria-label="Reset zoom"
					>
						<Maximize class="size-4" />
					</Button>
					<Button
						size="icon"
						variant="outline"
						onclick={() => renderer?.zoomIn()}
						class="border-foreground/30 bg-background/80 backdrop-blur-sm"
						aria-label="Zoom in"
					>
						<Plus class="size-4" />
					</Button>
					<Button
						size="icon"
						variant="outline"
						onclick={() => renderer?.zoomOut()}
						class="border-foreground/30 bg-background/80 backdrop-blur-sm"
						aria-label="Zoom out"
					>
						<Minus class="size-4" />
					</Button>
				</ButtonGroup.Root>
				<ButtonGroup.Root orientation="vertical">
					<Button
						variant="outline"
						onclick={() => generatePermalink(false)}
						class="h-10 gap-2 border-foreground/30 bg-background/80 px-3 font-sans text-xs backdrop-blur-sm"
						aria-label="Copy share link"
					>
						{#if copied}
							<Check class="size-4 shrink-0" />
							<span>Copied!</span>
						{:else}
							<Link class="size-4 shrink-0" />
							<span>Share</span>
						{/if}
					</Button>
				</ButtonGroup.Root>
			</ButtonGroup.Root>

			<!-- Mobile: zoom only, bottom-right -->
			{@render zoomGroup(
				() => renderer?.zoomIn(),
				() => renderer?.zoomOut(),
				() => renderer?.resetZoom(),
				'absolute right-3 bottom-3 z-10 md:hidden'
			)}

			{#if hoveredFig}
				<div
					transition:fade={{ duration: 100 }}
					role="tooltip"
					aria-hidden="true"
					class="pointer-events-none absolute z-10 max-w-[220px] rounded bg-black/85 px-2.5 py-1.5 font-sans text-xs leading-snug text-white shadow-md"
					style="left:{tooltipX + 12}px; top:{tooltipY - 8}px;"
				>
					{hoveredFig.title}
				</div>
			{/if}

			<!-- Active filter pill — desktop overlay only -->
			{#if hasFilters && activeFilterLabel && !(mode === 'map' && selectedState)}
				<div
					in:fly={reducedMotion.current
						? { duration: 0 }
						: { y: -6, duration: 200, easing: cubicOut }}
					out:fly={reducedMotion.current
						? { duration: 0 }
						: { y: -6, duration: 150, easing: cubicIn }}
					class="pointer-events-none absolute top-3 left-1/2 z-20 hidden -translate-x-1/2 md:block"
				>
					<div
						class="filter-pill inline-flex items-center gap-1.5 py-1 pr-2 pl-2.5 whitespace-nowrap backdrop-blur-sm"
					>
						<span class="filter-pill__label overflow-hidden font-sans text-ellipsis text-foreground"
							>{activeFilterLabel}</span
						>
						<button
							class="filter-pill__clear pointer-events-auto flex items-center justify-center"
							onclick={clearFilters}
							aria-label="Clear filter"
						>
							<X class="size-4" />
						</button>
					</div>
				</div>
			{/if}
		</div>
		<div class="mt-2 flex justify-between md:hidden">
			<div class="order-1">
				{#if hasFilters && activeFilterLabel && !(mode === 'map' && selectedState)}
					<div
						in:fly={reducedMotion.current
							? { duration: 0 }
							: { y: 4, duration: 200, easing: cubicOut }}
						out:fly={reducedMotion.current
							? { duration: 0 }
							: { y: 4, duration: 150, easing: cubicIn }}
					>
						<div
							class="filter-pill inline-flex items-center gap-1.5 py-1 pr-2 pl-2.5 whitespace-nowrap backdrop-blur-sm"
						>
							<span
								class="filter-pill__label overflow-hidden font-sans text-ellipsis text-foreground"
								>{activeFilterLabel}</span
							>
							<button
								class="filter-pill__clear flex items-center justify-center"
								onclick={clearFilters}
								aria-label="Clear filter"
							>
								<X class="size-4" />
							</button>
						</div>
					</div>
				{/if}
			</div>
			<Button
				variant="outline"
				onclick={() => generatePermalink(false)}
				class="h-9 w-fit shrink-0 gap-1.5 rounded-none border-foreground/30 px-3 font-sans text-xs"
				aria-label="Copy share link"
			>
				{#if copied}
					<Check class="size-3.5 shrink-0" />
					<span>Copied</span>
				{:else}
					<Link class="size-3.5 shrink-0" />
					<span>Share</span>
				{/if}
			</Button>
		</div>
	</div>
</div>

<Sheet.Root bind:open={sheetOpen}>
	<Sheet.Content
		side="right"
		preventScroll={false}
		class="flex h-full max-w-sm flex-col border-l border-foreground/20 bg-background p-0"
	>
		<Sheet.Header class="shrink-0 px-5 pt-5 pb-3">
			<div class="flex items-center justify-between">
				<Sheet.Title class="font-heading text-sm tracking-widest uppercase">Browse</Sheet.Title>
			</div>
		</Sheet.Header>
		<ScrollArea class="min-h-0 flex-1 px-4 pb-4">
			<div class="w-full pb-4">
				{@render sidebarLabel('Filter by State')}
				<IndiaTileMap
					selected={selectedState}
					onselect={(s) => {
						handleSelectState(s);
					}}
				/>
			</div>
			<div class="w-full">
				<TagIndex {figures} {selectedTheme} onSelectTheme={handleIndexSelectTheme} mobile={true} />
			</div>
		</ScrollArea>
	</Sheet.Content>
</Sheet.Root>

<Dialog.Root bind:open={dialogOpen}>
	<Dialog.Content
		class="paper-texture w-full! max-w-[min(880px,calc(100vw-2rem))]! overflow-hidden rounded-none border-2 border-foreground bg-[#1E1E1E] p-0 shadow-[0_8px_40px_rgba(0,0,0,0.25)]"
		showCloseButton={false}
	>
		{#if activeItem}
			{@const tagList = activeItem.tags
				? activeItem.tags
						.split(';')
						.map((t) => t.trim())
						.filter(Boolean)
				: []}
			<div class="lightbox-wrap flex w-full flex-col">
				<div
					class="lightbox-stage relative flex min-h-0 flex-1 touch-none items-center justify-center overflow-hidden border-b border-foreground select-none"
					role="presentation"
					tabindex="-1"
				>
					{#key activeItem.folder_id + activeItem.filename}
						<img
							src={getImgUrl(activeItem.folder_id, activeItem.filename)}
							alt={activeItem.title}
							class="pointer-events-auto mx-auto block max-h-full max-w-full object-contain transition-opacity duration-200 ease-out"
							class:opacity-0={imageLoading}
							draggable="false"
							onload={() => (imageLoading = false)}
							use:panzoom={lightboxApi}
						/>
					{/key}
					{#if imageLoading}
						<div class="absolute inset-0 flex items-center justify-center">
							<Skeleton class="h-full w-full" />
						</div>
					{/if}

					{@render zoomGroup(
						() => lightboxApi.zoomIn(),
						() => lightboxApi.zoomOut(),
						() => lightboxApi.reset(),
						'absolute top-3 left-3 z-10'
					)}
					<Dialog.Close class="absolute top-3 right-3 z-10">
						<Button
							size="icon"
							variant="outline"
							class="border-foreground/30 bg-background/80 backdrop-blur-sm"
							aria-label="Close"
						>
							<X class="size-4" />
						</Button>
					</Dialog.Close>
				</div>

				<div class="bg-background px-4 pt-3 pb-4 sm:px-5 sm:pt-4 sm:pb-5">
					{#snippet dialogButtons(extraClass: string)}
						<div class="flex shrink-0 gap-2 {extraClass}">
							<Button
								variant="outline"
								size="sm"
								class="flex-1 rounded-none border-foreground/30 bg-background font-sans text-xs tracking-widest text-foreground uppercase sm:flex-none"
								onclick={() => generatePermalink(true)}
							>
								{copied ? 'Copied!' : 'Copy URL'}
							</Button>
							<Button
								href={(() => {
									const iaId = activeItem.folder_id.replace(/_/g, '-').toLowerCase();
									const base = `https://archive.org/details/${iaId}`;
									return activeItem.page != null
										? `${base}/page/n${activeItem.page - 1}/mode/1up`
										: base;
								})()}
								target="_blank"
								rel="noopener noreferrer"
								variant="default"
								size="sm"
								class="flex-1 rounded-none bg-foreground font-sans text-xs tracking-widest text-background uppercase hover:border-border hover:text-foreground sm:flex-none"
							>
								View Document
							</Button>
						</div>
					{/snippet}

					<!-- Title row: on desktop, buttons sit to the right -->
					<div class="flex items-start justify-between gap-4">
						<h2 class="lb-title m-0 font-heading font-medium text-foreground uppercase">
							{activeItem.title}
						</h2>
						{@render dialogButtons('hidden sm:flex')}
					</div>

					<div
						class="mt-2.5 flex flex-wrap items-baseline gap-x-0.5 gap-y-0.5 font-sans text-xs tracking-wide uppercase"
					>
						{#if activeItem.state}
							<button
								class="text-foreground/60 transition-colors hover:text-foreground"
								onclick={() => {
									handleSelectState(activeItem!.state);
									dialogOpen = false;
								}}>{activeItem.state}</button
							>
						{/if}
						{#if activeItem.state && activeItem.category}
							<span class="px-1.5 text-foreground/25">·</span>
						{/if}
						{#if activeItem.category}
							<button
								class="text-foreground/60 transition-colors hover:text-foreground"
								onclick={() => {
									handleSearchTitle(activeItem!.category);
									dialogOpen = false;
								}}>{activeItem.category}</button
							>
						{/if}
						{#if tagList.length > 0}
							<span class="px-1.5 text-foreground/20">—</span>
							{#each tagList as tag, i}
								<button
									class="text-foreground/45 transition-colors hover:text-foreground"
									onclick={() => {
										if (STATE_GEO_TAGS.has(tag)) {
											handleSelectState(readableTag(tag));
										} else {
											handleSelectTheme(tag);
										}
										dialogOpen = false;
									}}>{readableTag(tag)}</button
								>{#if i < tagList.length - 1}<span class="pr-1.5 text-foreground/20">,</span>{/if}
							{/each}
						{/if}
					</div>

					<!-- Mobile-only: buttons below tags -->
					{@render dialogButtons('mt-4 sm:hidden')}
				</div>
			</div>
		{/if}
	</Dialog.Content>
</Dialog.Root>

<Dialog.Root bind:open={guideOpen}>
	<Dialog.Content
		class="rounded-none border border-foreground/20 bg-background shadow-lg md:max-w-3xl"
		showCloseButton={false}
	>
		<div class="flex items-center justify-between border-b border-foreground/10 px-5 py-3">
			<Dialog.Title class="font-heading font-bold ">How to use the archive</Dialog.Title>
			<Dialog.Close>
				<Button size="icon" variant="ghost" aria-label="Close" class="rounded-none">
					<X class="size-4" />
				</Button>
			</Dialog.Close>
		</div>
		<ScrollArea class="max-h-[min(80dvh,720px)]">
			<ExplorerGuide />
		</ScrollArea>
	</Dialog.Content>
</Dialog.Root>

<style>
	.title-rule::before,
	.title-rule::after {
		content: '';
		flex: 1;
		height: 1px;
		background: var(--foreground);
		opacity: 0.95;
	}

	.filter-pill {
		background: color-mix(in oklch, var(--background) 88%, transparent);
		border: 1px solid color-mix(in oklch, var(--foreground) 25%, transparent);
		box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
	}
	.filter-pill__label {
		font-size: 12px;
		max-width: 180px;
	}
	.filter-pill__clear {
		width: 18px;
		height: 18px;
		color: color-mix(in oklch, var(--foreground) 60%, transparent);
		transition: color 120ms ease;
	}
	.filter-pill__clear:hover {
		color: var(--foreground);
	}

	.tsne-canvas {
		height: 50svh;
	}
	.tsne-canvas--standalone {
		height: 56svh;
	}
	@media (min-width: 768px) {
		.tsne-canvas {
			height: min(80vh, var(--canvas-h));
			margin: 0;
		}
		.filter-pill__label {
			font-size: 14px;
			max-width: 180px;
		}
		.tsne-canvas--standalone {
			height: min(88vh, var(--canvas-h));
		}
	}

	.mobile-bottom-bar {
		mask-image: linear-gradient(to right, transparent, black 24px, black);
	}

	.lightbox-wrap {
		height: min(85dvh, 800px);
	}
	@media (min-width: 640px) {
		.lightbox-wrap {
			height: min(90dvh, 800px);
		}
	}
	.lightbox-stage {
		background: rgba(0, 0, 0, 0.03);
	}

	.lb-title {
		font-size: clamp(1rem, 2.5vw, 1.5rem);
		letter-spacing: -0.01em;
		line-height: 1.1;
	}
</style>
