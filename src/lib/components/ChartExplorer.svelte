<script lang="ts">
	import metadataRaw from '$lib/assets/figures/metadata.csv?raw';
	import * as Dialog from '$lib/components/ui/dialog/index.js';
	import * as Drawer from '$lib/components/ui/drawer/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Input } from '$lib/components/ui/input/index.js';
	import { Slider } from 'bits-ui';
	import { Search, X, SlidersHorizontal } from '@lucide/svelte';
	import { SvelteSet } from 'svelte/reactivity';
	import Fuse from 'fuse.js';

	interface Props {
		excludeCategories?: string[];
		excludeTags?: string[];
	}
	let { excludeCategories = [], excludeTags = [] }: Props = $props();

	const figureImages = import.meta.glob('/src/lib/assets/figures/*/images/*.png', {
		query: '?url',
		import: 'default',
		eager: true
	}) as Record<string, string>;

	const catIconFiles = import.meta.glob('/src/lib/assets/category-icons/*.png', {
		query: '?url',
		import: 'default',
		eager: true
	}) as Record<string, string>;

	type Figure = {
		id: string;
		folder_id: string;
		filename: string;
		title: string;
		category: string;
		description: string;
		tags: string;
		remove: string;
	};

	function parseCSVLine(line: string): string[] {
		const result: string[] = [];
		let cur = '';
		let inQ = false;
		for (let i = 0; i < line.length; i++) {
			const ch = line[i];
			if (ch === '"') {
				if (inQ && line[i + 1] === '"') {
					cur += '"';
					i++;
				} else {
					inQ = !inQ;
				}
			} else if (ch === ',' && !inQ) {
				result.push(cur.trim());
				cur = '';
			} else {
				cur += ch;
			}
		}
		result.push(cur.trim());
		return result;
	}

	function parseCSV(text: string): Figure[] {
		const lines = text.trim().split('\n');
		const headers = parseCSVLine(lines[0]);
		return lines.slice(1).map((line) => {
			const vals = parseCSVLine(line);
			const obj: Record<string, string> = {};
			headers.forEach((h, i) => {
				obj[h.trim()] = vals[i] ?? '';
			});
			return obj as unknown as Figure;
		});
	}

	const VALID_CATEGORIES = new Set([
		'Illustration',
		'Bar Chart',
		'Pie Chart',
		'Choropleth Map',
		'Line Chart',
		'Pyramid Chart',
		'Pictogram',
		'Dot Map',
		'Stacked Bar Chart',
		'Organogram',
		'Dot Density Map',
		'Donut Chart',
		'Radial Chart',
		'Line Map',
		'Unit Chart',
		'Network Graph',
		'Cartogram',
		'Bubble Chart',
		'Area Chart',
		'Step Chart'
	]);

	const parsedFigures = parseCSV(metadataRaw).sort(() => Math.random() - 0.5);

	const allFigures = $derived(
		(() => {
			const excCats = new Set(excludeCategories);
			const excTags = new Set(excludeTags.map((t) => t.toLowerCase()));
			return parsedFigures.filter((f) => {
				if (f.remove === 'true') return false;
				if (!VALID_CATEGORIES.has(f.category)) return false;
				if (excCats.has(f.category)) return false;
				if (excTags.size > 0) {
					const figTags = f.tags.split(';').map((t) => t.trim().toLowerCase());
					if (figTags.some((t) => excTags.has(t))) return false;
				}
				return true;
			});
		})()
	);

	const categories = $derived(
		(() => {
			const counts: Record<string, number> = {};
			for (const f of allFigures) counts[f.category] = (counts[f.category] || 0) + 1;
			return Object.entries(counts).sort((a, b) => b[1] - a[1]);
		})()
	);

	const fuse = $derived(
		new Fuse(allFigures, {
			keys: [
				{ name: 'title', weight: 2.5 },
				{ name: 'tags', weight: 1.5 },
				{ name: 'description', weight: 1 }
			],
			threshold: 0.35,
			ignoreLocation: true,
			minMatchCharLength: 2
		})
	);

	function getCatIcon(cat: string): string {
		const slug = cat.toLowerCase().replace(/\s+/g, '_');
		return catIconFiles[`/src/lib/assets/category-icons/${slug}.png`] ?? '';
	}

	function getImgUrl(folder_id: string, filename: string): string {
		return figureImages[`/src/lib/assets/figures/${folder_id}/images/${filename}`] ?? '';
	}

	function getYear(folder_id: string): string {
		return folder_id.match(/_(\d{4})_/)?.[1] ?? '';
	}

	function getTags(raw: string): string[] {
		return raw
			.split(';')
			.map((t) => t.trim())
			.filter(Boolean);
	}

	let searchQuery = $state('');
	const selectedCats = new SvelteSet<string>();
	let colCount = $state(6);
	let activeItem = $state<Figure | null>(null);
	let dialogOpen = $state(false);
	let drawerOpen = $state(false);

	const filtered = $derived(
		(() => {
			let pool: Figure[];
			if (searchQuery.trim().length >= 2) {
				pool = fuse.search(searchQuery.trim()).map((r) => r.item);
			} else {
				pool = allFigures;
			}
			if (selectedCats.size > 0) {
				pool = pool.filter((f) => selectedCats.has(f.category));
			}
			return pool;
		})()
	);

	const hasActiveFilters = $derived(selectedCats.size > 0 || searchQuery.trim().length > 0);

	function toggleCat(cat: string) {
		selectedCats.has(cat) ? selectedCats.delete(cat) : selectedCats.add(cat);
	}

	const hoverLabel = $derived({
		fontSize:
			colCount === 3 ? '1.6rem' : colCount === 4 ? '1rem' : colCount === 5 ? '0.97rem' : '0.91rem',
		lines: colCount <= 4 ? 3 : 2
	});

	function openDetail(fig: Figure) {
		activeItem = fig;
		dialogOpen = true;
	}
	function clearAll() {
		selectedCats.clear();
		searchQuery = '';
	}
</script>

<!-- ── Category list snippet (shared sidebar/drawer) ──────────────────────── -->
{#snippet categoryList()}
	<div class="flex flex-col gap-1.5" role="group" aria-label="Filter by category">
		{#each categories as [cat, count] (cat)}
			<Button
				variant="ghost"
				class="flex h-auto w-full justify-start {selectedCats.has(cat)
					? 'border-foreground/80! bg-white hover:border-transparent hover:bg-white'
					: ''} gap-3 border border-transparent px-3 py-2 text-left font-heading text-sm hover:border hover:border-foreground"
				onclick={() => toggleCat(cat)}
				aria-pressed={selectedCats.has(cat)}
			>
				{#if getCatIcon(cat)}
					<img
						src={getCatIcon(cat)}
						alt=""
						class="size-7 shrink-0 object-contain {selectedCats.has(cat)
							? 'opacity-85'
							: 'opacity-60'}"
						aria-hidden="true"
					/>
				{/if}
				<span class="flex min-w-0 flex-1 items-baseline overflow-hidden">
					<span class="shrink-0 whitespace-nowrap text-foreground">{cat}</span>
					<span
						class="mx-1.5 mb-[0.18rem] min-w-0 flex-1 border-b-2 border-dotted border-foreground"
					></span>
					<span class="shrink-0 font-heading text-xs text-muted-foreground opacity-90">{count}</span
					>
				</span>
			</Button>
		{/each}
	</div>
{/snippet}

<!-- ── Column slider snippet ──────────────────────────────────────────────── -->
{#snippet columnSlider()}
	<div class="mx-3 my-4 flex flex-col gap-2.5">
		<Slider.Root
			type="single"
			bind:value={colCount}
			step={[3, 4, 5, 6]}
			class="relative flex w-full touch-none items-center  select-none"
		>
			{#snippet children({ tickItems })}
				<span class="relative h-1 w-full grow overflow-visible bg-foreground/16">
					<Slider.Range class="absolute h-full bg-foreground" />
				</span>
				<Slider.Thumb
					index={0}
					class="block size-3 shrink-0 cursor-ew-resize rounded-full bg-foreground transition-all hover:bg-primary focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary data-[active]:scale-125"
				/>
				{#each tickItems as { index, value } (index)}
					<Slider.Tick {index} class="h-4 w-px bg-foreground data-[selected]:opacity-0" />
					<Slider.TickLabel
						{index}
						position="bottom"
						class="my-2 font-sans text-xs tracking-tight text-muted-foreground data-[selected]:font-semibold data-[selected]:text-foreground"
					>
						{value}
					</Slider.TickLabel>
				{/each}
			{/snippet}
		</Slider.Root>
	</div>
{/snippet}

<!-- ── Layout ─────────────────────────────────────────────────────────────── -->
<div class="grid items-start pt-6 max-[860px]:grid-cols-1 min-[860px]:grid-cols-[240px_1fr]">
	<!-- ── Desktop Sidebar ─────────────────────────────────────────────────── -->
	<aside
		class="sticky top-0 hidden h-[80svh] flex-col gap-0 overflow-x-hidden overflow-y-auto pt-4 pr-6 pb-8 min-[860px]:flex"
		aria-label="Filter controls"
	>
		<!-- Search -->
		<div class="relative mx-2 mb-3.5 flex items-center">
			<Search
				size={14}
				strokeWidth={1.5}
				class="pointer-events-none absolute left-3 z-10 opacity-40"
			/>
			<Input
				type="search"
				bind:value={searchQuery}
				placeholder="Search figures…"
				class="h-10 rounded-none border-foreground bg-white/60 pr-8 pl-9 text-sm focus-visible:outline-offset-0 [&::-webkit-search-cancel-button]:hidden"
				aria-label="Search figures"
			/>
		</div>

		<!-- Count + clear -->
		<div class=" flex items-center justify-between">
			<div class="mb-5.5 flex-1">
				{@render columnSlider()}
			</div>
		</div>

		<!-- Column slider -->

		<!-- Categories -->
		<div class="mb-5.5 flex-1">
			{@render categoryList()}
		</div>
	</aside>

	<!-- ── Grid area ───────────────────────────────────────────────────────── -->
	<div class="min-w-0">
		<!-- Mobile sticky top bar -->
		<div
			class="sticky top-0 z-20 hidden border-b border-foreground/14 bg-background px-3 pt-3 pb-2 max-[860px]:block"
		>
			<div class="flex items-center gap-2">
				<div class="relative flex min-w-0 flex-1 items-center">
					<Search
						size={13}
						strokeWidth={1.5}
						class="pointer-events-none absolute left-2.5 z-10 opacity-40"
					/>
					<Input
						type="search"
						bind:value={searchQuery}
						placeholder="Search…"
						class="h-10 rounded-none border-foreground pr-7 pl-8 text-sm focus-visible:outline-offset-0 [&::-webkit-search-cancel-button]:hidden"
						aria-label="Search figures"
					/>
					{#if searchQuery}
						<Button
							variant="ghost"
							onclick={() => (searchQuery = '')}
							aria-label="Clear"
							class="absolute right-2 size-auto rounded-none p-[2px] text-muted-foreground hover:bg-transparent hover:text-foreground"
						>
							<X size={11} />
						</Button>
					{/if}
				</div>
				<Button
					variant="outline"
					size="default"
					onclick={() => (drawerOpen = true)}
					class="h-10 shrink-0 gap-1.5 rounded-none border-foreground text-[0.8125rem] {selectedCats.size >
					0
						? 'bg-foreground text-background hover:bg-foreground hover:text-background'
						: ''}"
				>
					<SlidersHorizontal size={14} strokeWidth={1.5} />
					Filters
					{#if selectedCats.size > 0}
						<span
							class="min-w-[1.2em] rounded-full bg-chart-1 px-1.5 py-0.5 text-center font-sans text-[0.55rem] leading-none text-white"
							>{selectedCats.size}</span
						>
					{/if}
				</Button>
			</div>
			<div class="mt-1.5 font-sans text-[0.6rem] text-muted-foreground opacity-55">
				{filtered.length} of {allFigures.length}
			</div>
		</div>

		<!-- Figure grid -->
		{#if filtered.length === 0}
			<div
				class="flex flex-col items-center gap-5 py-20 text-center font-sans text-[0.9rem] text-muted-foreground italic"
			>
				<p class="m-0">No figures match your filters.</p>
				{#if hasActiveFilters}
					<Button variant="outline" size="lg" onclick={clearAll}>Clear filters</Button>
				{/if}
			</div>
		{:else}
			<div
				class="grid gap-[3px] pt-3 pl-3 max-[860px]:pl-2"
				style="grid-template-columns: repeat({colCount}, 1fr)"
			>
				{#each filtered as fig (`${fig.folder_id}/${fig.filename}`)}
					<Button
						variant="ghost"
						onclick={() => openDetail(fig)}
						aria-label={fig.title}
						class="group relative aspect-4/3 h-auto w-full overflow-hidden rounded-none bg-[oklch(0.975_0.004_80)] p-0 hover:bg-[oklch(0.975_0.004_80)]"
					>
						{#if getImgUrl(fig.folder_id, fig.filename)}
							<img
								src={getImgUrl(fig.folder_id, fig.filename)}
								alt={fig.title}
								loading="lazy"
								decoding="async"
								class="h-full w-full object-cover transition-transform duration-250 ease-in-out"
							/>
						{:else}
							<div class="h-full w-full bg-muted/50" aria-hidden="true"></div>
						{/if}
						<div
							class="pointer-events-none absolute inset-0 flex items-end bg-[linear-gradient(to_top,color-mix(in_oklch,var(--foreground)_88%,transparent)_0%,color-mix(in_oklch,var(--foreground)_30%,transparent)_50%,transparent_100%)] p-2 text-left opacity-0 transition-opacity duration-[180ms] ease-in-out group-hover:opacity-100 group-focus-visible:opacity-100"
						>
							<span
								class="overflow-hidden font-sans leading-[1.35] text-wrap text-[oklch(0.97_0.005_85)]"
								style="font-size: {hoverLabel.fontSize}; display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: {hoverLabel.lines};"
								>{fig.title}</span
							>
						</div>
					</Button>
				{/each}
			</div>
		{/if}
	</div>
</div>

<!-- ── Mobile Filters Drawer ──────────────────────────────────────────────── -->
<Drawer.Root bind:open={drawerOpen} direction="bottom">
	<Drawer.Content class="max-h-[82vh] rounded-none border-t border-foreground p-0 outline-none">
		<Drawer.Header class="px-5 pt-4 pb-3">
			<div class="flex items-baseline justify-between">
				<Drawer.Title class="font-heading text-[1.15rem] font-normal text-foreground"
					>Filters</Drawer.Title
				>
				<span class="font-sans text-[0.65rem] text-muted-foreground"
					>{filtered.length} / {allFigures.length}</span
				>
			</div>
		</Drawer.Header>
		<div
			class="scrollbar-thin scrollbar-track-transparent scrollbar-thumb-foreground/20 flex-1 overflow-y-auto px-5"
		>
			<div class="py-4">
				{@render columnSlider()}
			</div>
			<div class="h-px bg-foreground/10"></div>
			<div class="py-4">
				<span
					class="mb-3 block font-sans text-[0.6rem] tracking-widest text-muted-foreground uppercase opacity-55"
					>Categories</span
				>
				{@render categoryList()}
			</div>
		</div>
		<Drawer.Footer class="flex gap-2.5 border-t border-foreground/10 px-5 py-3">
			{#if hasActiveFilters}
				<Button
					variant="outline"
					size="lg"
					onclick={() => {
						clearAll();
						drawerOpen = false;
					}}
					class="flex-1 rounded-none border-foreground"
				>
					Clear all
				</Button>
			{/if}
			<Drawer.Close class="flex-1">
				{#snippet children()}
					<Button variant="default" size="lg" class="w-full rounded-none">Done</Button>
				{/snippet}
			</Drawer.Close>
		</Drawer.Footer>
	</Drawer.Content>
</Drawer.Root>

<!-- ── Detail Dialog ──────────────────────────────────────────────────────── -->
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
						<div class="flex items-center gap-2">
							{#if getCatIcon(activeItem.category)}
								<img
									src={getCatIcon(activeItem.category)}
									alt=""
									class="size-5 object-contain opacity-85 mix-blend-multiply grayscale"
									aria-hidden="true"
								/>
							{/if}
							<span class="font-sans text-[10px] font-bold tracking-widest uppercase">
								{activeItem.category}
							</span>
						</div>
						<span class="font-sans text-[10px] font-bold tracking-widest">
							VOL. {getYear(activeItem.folder_id)}
						</span>
					</div>

					<h2
						class="mb-4 text-center font-heading text-lg leading-tight font-medium tracking-tight text-balance uppercase sm:text-2xl"
					>
						{activeItem.title}
					</h2>

					{#if activeItem.description}
						<div
							class="doc-content mb-6 text-justify text-[11px] leading-snug opacity-90 sm:text-xs"
						>
							<p class="m-0 indent-0!">{activeItem.description}</p>
						</div>
					{/if}

					{#if activeItem.tags}
						<div class="mb-8 flex flex-wrap gap-1.5">
							{#each getTags(activeItem.tags) as tag (tag)}
								<span
									class="border border-foreground/40 bg-foreground/5 px-1.5 py-0.5 font-sans text-[8.5px] font-bold tracking-widest uppercase"
								>
									{tag}
								</span>
							{/each}
						</div>
					{/if}

					<div class="mt-auto border-t border-foreground pt-3 opacity-90">
						<div class="mb-1 text-[9px] font-bold tracking-wider text-foreground/70 uppercase">
							Source:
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
