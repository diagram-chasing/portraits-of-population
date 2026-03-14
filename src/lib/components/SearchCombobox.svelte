<script lang="ts">
	import Fuse from 'fuse.js';
	import { tick } from 'svelte';
	import * as Command from '$lib/components/ui/command/index.js';
	import * as Popover from '$lib/components/ui/popover/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Search, FileText, Tag, BarChart3, MapPin, X } from '@lucide/svelte';
	import type { FigureEntry } from './tsne-renderer.js';

	function readableTag(tag: string): string {
		const colon = tag.indexOf(':');
		const value = colon === -1 ? tag : tag.slice(colon + 1);
		return value.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
	}

	interface Props {
		figures: FigureEntry[];
		searchQuery: string;
		selectedState: string | null;
		selectedTheme: string | null;
		onSearchTitle: (query: string) => void;
		onSelectState: (state: string) => void;
		onSelectTheme: (tag: string) => void;
		onClearSearch: () => void;
		class?: string;
	}

	let {
		figures,
		searchQuery,
		selectedState,
		selectedTheme,
		onSearchTitle,
		onSelectState,
		onSelectTheme,
		onClearSearch,
		class: className = ''
	}: Props = $props();

	let open = $state(false);
	let triggerRef = $state<HTMLButtonElement>(null!);
	let inputValue = $state('');

	function closeAndFocusTrigger() {
		open = false;
		tick().then(() => triggerRef?.focus());
	}

	type SearchItem = { text: string; display: string; type: 'title' | 'tag' | 'category' | 'state' };

	// Geo tags that map to Indian states — already in the States category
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
		'geo:india',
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
		'geo:states',
		'geo:indian_states',
		'geo:union_territories',
		'geo:mysore'
	]);

	const searchItems = $derived.by(() => {
		const titleSet = new Set<string>();
		const tagSet = new Set<string>();
		const catSet = new Set<string>();
		const stateSet = new Set<string>();

		for (const fig of figures) {
			titleSet.add(fig.title);
			if (fig.category) catSet.add(fig.category);
			if (fig.state) stateSet.add(fig.state);
			if (fig.tags) {
				for (const t of fig.tags.split(';')) {
					const trimmed = t.trim();
					if (trimmed && !STATE_GEO_TAGS.has(trimmed)) tagSet.add(trimmed);
				}
			}
		}

		const items: SearchItem[] = [];
		for (const t of titleSet) items.push({ text: t, display: t, type: 'title' });
		for (const t of tagSet) items.push({ text: readableTag(t), display: t, type: 'tag' });
		for (const c of catSet) items.push({ text: c, display: c, type: 'category' });
		for (const s of stateSet) items.push({ text: s, display: s, type: 'state' });
		return items;
	});

	const fuse = $derived(
		new Fuse(searchItems, {
			keys: ['text'],
			threshold: 0.35,
			includeScore: true
		})
	);

	const MAX_PER_GROUP = 5;

	// Priority order: state > tag > category > title (lower = more specific)
	const TYPE_PRIORITY: Record<string, number> = { state: 0, tag: 1, category: 2, title: 3 };

	const results = $derived.by(() => {
		const q = inputValue.trim();
		if (!q)
			return {
				titles: [] as SearchItem[],
				tags: [] as SearchItem[],
				categories: [] as SearchItem[],
				states: [] as SearchItem[]
			};

		const raw = fuse.search(q, { limit: 30 });

		// Deduplicate: when the same text matches multiple types, keep the most specific
		const seen = new Map<string, SearchItem>();
		for (const r of raw) {
			const key = r.item.text.toLowerCase();
			const existing = seen.get(key);
			if (!existing || TYPE_PRIORITY[r.item.type] < TYPE_PRIORITY[existing.type]) {
				seen.set(key, r.item);
			}
		}

		const titles: SearchItem[] = [];
		const tags: SearchItem[] = [];
		const categories: SearchItem[] = [];
		const states: SearchItem[] = [];

		for (const item of seen.values()) {
			if (item.type === 'title' && titles.length < MAX_PER_GROUP) titles.push(item);
			else if (item.type === 'tag' && tags.length < MAX_PER_GROUP) tags.push(item);
			else if (item.type === 'category' && categories.length < MAX_PER_GROUP) categories.push(item);
			else if (item.type === 'state' && states.length < MAX_PER_GROUP) states.push(item);
		}

		return { titles, tags, categories, states };
	});

	const hasResults = $derived(
		results.titles.length > 0 ||
			results.tags.length > 0 ||
			results.categories.length > 0 ||
			results.states.length > 0
	);

	const displayLabel = $derived.by(() => {
		if (searchQuery) return searchQuery;
		if (selectedState) return selectedState;
		if (selectedTheme) return readableTag(selectedTheme);
		return '';
	});

	function handleSelectTitle(title: string) {
		onSearchTitle(title);
		inputValue = '';
		closeAndFocusTrigger();
	}

	function handleSelectTag(rawTag: string) {
		onSelectTheme(rawTag);
		inputValue = '';
		closeAndFocusTrigger();
	}

	function handleSelectCategory(cat: string) {
		onSearchTitle(cat);
		inputValue = '';
		closeAndFocusTrigger();
	}

	function handleSelectState(state: string) {
		onSelectState(state);
		inputValue = '';
		closeAndFocusTrigger();
	}

	function clearFilters(e: MouseEvent) {
		e.preventDefault();
		e.stopPropagation();
		onSearchTitle('');
		onSelectState('');
		onSelectTheme('');
		onClearSearch();
		inputValue = '';
	}

	// Pick a stable random subset of suggestions to show when dropdown opens
	const suggestions = $derived.by(() => {
		const picks = {
			titles: [] as SearchItem[],
			tags: [] as SearchItem[],
			categories: [] as SearchItem[],
			states: [] as SearchItem[]
		};
		const MAX = 3;

		for (const item of searchItems) {
			if (item.type === 'title' && picks.titles.length < MAX) picks.titles.push(item);
			else if (item.type === 'tag' && picks.tags.length < MAX) picks.tags.push(item);
			else if (item.type === 'category' && picks.categories.length < MAX)
				picks.categories.push(item);
			else if (item.type === 'state' && picks.states.length < MAX) picks.states.push(item);
		}
		return picks;
	});
</script>

<Popover.Root bind:open>
	<Popover.Trigger bind:ref={triggerRef}>
		{#snippet child({ props })}
			<Button
				{...props}
				variant="outline"
				class="flex h-10 w-full items-center justify-between rounded-none border border-foreground/30 bg-transparent px-3 py-2 font-sans text-[11px] font-normal text-muted-foreground hover:bg-transparent hover:text-foreground md:text-xs {className}"
				role="combobox"
				aria-expanded={open}
			>
				{#if displayLabel}
					<span class="truncate text-foreground">{displayLabel}</span>

					<div
						role="button"
						tabindex="0"
						class="-mr-2 flex size-10 items-center justify-center rounded-full text-muted-foreground hover:text-foreground"
						onclick={clearFilters}
						onkeydown={(e) => e.key === 'Enter' && clearFilters(e as any)}
					>
						<X class="size-6" />
						<span class="sr-only">Clear filters</span>
					</div>
				{:else}
					<span class="truncate">Search figures, topics, states…</span>
					<Search class="ml-2 size-6 shrink-0 opacity-50" />
				{/if}
			</Button>
		{/snippet}
	</Popover.Trigger>
	<Popover.Content
		class="rounded-none border border-foreground/30 bg-background p-0 shadow-md"
		align="start"
		style="width: {triggerRef?.offsetWidth}px"
	>
		<Command.Root shouldFilter={false} class="rounded-none bg-transparent">
			<Command.Input
				placeholder="Type to search…"
				bind:value={inputValue}
				class="rounded-none   px-3 font-sans text-xs"
			></Command.Input>
			<Command.List class="max-h-[300px] overflow-y-auto border-none">
				{#if inputValue.trim().length === 0}
					<div class="px-1 py-2">
						<p
							class="px-2 pb-1.5 font-sans text-[10px] tracking-wider text-foreground/80 uppercase"
						>
							Try searching for...
						</p>
						{#if suggestions.states.length > 0}
							{#each suggestions.states as item (item.text)}
								<Command.Item
									value={`sug-state:${item.text}`}
									onSelect={() => handleSelectState(item.text)}
									class="flex cursor-pointer items-center gap-2 px-2 py-1 font-sans text-xs transition-colors aria-selected:bg-foreground/5 aria-selected:text-foreground"
								>
									<MapPin class="size-3 shrink-0 opacity-40" />
									<span class="truncate text-foreground/70">{item.text}</span>
									<span class="ml-auto font-sans text-[9px] text-foreground/70">state</span>
								</Command.Item>
							{/each}
						{/if}
						{#if suggestions.tags.length > 0}
							{#each suggestions.tags as item (item.text)}
								<Command.Item
									value={`sug-tag:${item.text}`}
									onSelect={() => handleSelectTag(item.display)}
									class="flex cursor-pointer items-center gap-2 px-2 py-1 font-sans text-xs transition-colors aria-selected:bg-foreground/5 aria-selected:text-foreground"
								>
									<Tag class="size-3 shrink-0 opacity-40" />
									<span class="truncate text-[10px] tracking-wider text-foreground/70 uppercase"
										>{item.text}</span
									>
									<span class="ml-auto font-sans text-[9px] text-foreground/70">topic</span>
								</Command.Item>
							{/each}
						{/if}
						{#if suggestions.categories.length > 0}
							{#each suggestions.categories as item (item.text)}
								<Command.Item
									value={`sug-cat:${item.text}`}
									onSelect={() => handleSelectCategory(item.text)}
									class="flex cursor-pointer items-center gap-2 px-2 py-1 font-sans text-xs transition-colors aria-selected:bg-foreground/5 aria-selected:text-foreground"
								>
									<BarChart3 class="size-3 shrink-0 opacity-40" />
									<span class="truncate text-foreground/70">{item.text}</span>
									<span class="ml-auto font-sans text-[9px] text-foreground/70">chart type</span>
								</Command.Item>
							{/each}
						{/if}
						{#if suggestions.titles.length > 0}
							{#each suggestions.titles as item (item.text)}
								<Command.Item
									value={`sug-title:${item.text}`}
									onSelect={() => handleSelectTitle(item.text)}
									class="flex cursor-pointer items-center gap-2 px-2 py-1 font-sans text-xs transition-colors aria-selected:bg-foreground/5 aria-selected:text-foreground"
								>
									<FileText class="size-3 shrink-0 opacity-40" />
									<span class="truncate text-foreground/70">{item.text}</span>
									<span class="ml-auto font-sans text-[9px] text-foreground/70">figure</span>
								</Command.Item>
							{/each}
						{/if}
					</div>
				{:else if !hasResults}
					<Command.Empty class="py-4 text-center font-sans text-xs text-muted-foreground"
						>No results found.</Command.Empty
					>
				{:else}
					{#if results.titles.length > 0}
						<Command.Group
							heading="Figures"
							value="titles"
							class="[&_[cmdk-group-heading]]:px-2 [&_[cmdk-group-heading]]:py-1.5 [&_[cmdk-group-heading]]:font-sans [&_[cmdk-group-heading]]:text-[12px] [&_[cmdk-group-heading]]:font-bold [&_[cmdk-group-heading]]:tracking-wider [&_[cmdk-group-heading]]:text-foreground/60 [&_[cmdk-group-heading]]:uppercase"
						>
							{#each results.titles as item (item.text)}
								<Command.Item
									value={`title:${item.text}`}
									onSelect={() => handleSelectTitle(item.text)}
									class="flex cursor-pointer items-center gap-2 px-2 py-1.5 font-sans text-xs transition-colors aria-selected:bg-foreground/5 aria-selected:text-foreground"
								>
									<FileText class="size-3 shrink-0 opacity-40" />
									<span class="truncate">{item.text}</span>
								</Command.Item>
							{/each}
						</Command.Group>
					{/if}

					{#if results.categories.length > 0}
						<Command.Group
							heading="Chart Types"
							value="categories"
							class="[&_[cmdk-group-heading]]:px-2 [&_[cmdk-group-heading]]:py-1.5 [&_[cmdk-group-heading]]:font-sans [&_[cmdk-group-heading]]:text-[12px] [&_[cmdk-group-heading]]:font-bold [&_[cmdk-group-heading]]:tracking-wider [&_[cmdk-group-heading]]:text-foreground/60 [&_[cmdk-group-heading]]:uppercase"
						>
							{#each results.categories as item (item.text)}
								<Command.Item
									value={`cat:${item.text}`}
									onSelect={() => handleSelectCategory(item.text)}
									class="flex cursor-pointer items-center gap-2 px-2 py-1.5 font-sans text-xs transition-colors aria-selected:bg-foreground/5 aria-selected:text-foreground"
								>
									<BarChart3 class="size-3 shrink-0 opacity-40" />
									<span class="truncate">{item.text}</span>
								</Command.Item>
							{/each}
						</Command.Group>
					{/if}
					{#if results.states.length > 0}
						<Command.Group
							heading="States"
							value="states"
							class="[&_[cmdk-group-heading]]:px-2 [&_[cmdk-group-heading]]:py-1.5 [&_[cmdk-group-heading]]:font-sans [&_[cmdk-group-heading]]:text-[9px] [&_[cmdk-group-heading]]:font-bold [&_[cmdk-group-heading]]:tracking-wider [&_[cmdk-group-heading]]:text-foreground/60 [&_[cmdk-group-heading]]:uppercase"
						>
							{#each results.states as item (item.text)}
								<Command.Item
									value={`state:${item.text}`}
									onSelect={() => handleSelectState(item.text)}
									class="flex cursor-pointer items-center gap-2 px-2 py-1.5 font-sans text-xs transition-colors aria-selected:bg-foreground/5 aria-selected:text-foreground"
								>
									<MapPin class="size-3 shrink-0 opacity-40" />
									<span class="truncate">{item.text}</span>
								</Command.Item>
							{/each}
						</Command.Group>
					{/if}
					{#if results.tags.length > 0}
						<Command.Group
							heading="Topics"
							value="tags"
							class="[&_[cmdk-group-heading]]:px-2 [&_[cmdk-group-heading]]:py-1.5 [&_[cmdk-group-heading]]:font-sans [&_[cmdk-group-heading]]:text-[12px] [&_[cmdk-group-heading]]:font-bold [&_[cmdk-group-heading]]:tracking-wider [&_[cmdk-group-heading]]:text-foreground/60 [&_[cmdk-group-heading]]:uppercase"
						>
							{#each results.tags as item (item.text)}
								<Command.Item
									value={`tag:${item.text}`}
									onSelect={() => handleSelectTag(item.display)}
									class="flex cursor-pointer items-center gap-2 px-2 py-1.5 font-sans text-xs transition-colors aria-selected:bg-foreground/5 aria-selected:text-foreground"
								>
									<Tag class="size-3 shrink-0 opacity-40" />
									<span class="truncate text-[10px] tracking-wider uppercase">{item.text}</span>
								</Command.Item>
							{/each}
						</Command.Group>
					{/if}
				{/if}
			</Command.List>
		</Command.Root>
	</Popover.Content>
</Popover.Root>
