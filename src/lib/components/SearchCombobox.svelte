<script lang="ts">
	import Fuse from 'fuse.js';
	import { tick } from 'svelte';
	import * as Command from '$lib/components/ui/command/index.js';
	import * as Popover from '$lib/components/ui/popover/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import Search from '@lucide/svelte/icons/search';
	import FileText from '@lucide/svelte/icons/file-text';
	import Tag from '@lucide/svelte/icons/tag';
	import BarChart3 from '@lucide/svelte/icons/bar-chart-3';
	import MapPin from '@lucide/svelte/icons/map-pin';
	import X from '@lucide/svelte/icons/x';
	import type { FigureEntry } from './utils/tsne-renderer.js';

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

	type ItemType = 'title' | 'tag' | 'category' | 'state';
	type SearchItem = { text: string; display: string; type: ItemType };

	function selectAndClose(fn: () => void) {
		fn();
		inputValue = '';
		closeAndFocusTrigger();
	}

	// Central config — change icons, labels, handlers here
	const TYPE_CONFIG = [
		{
			type: 'title' as const,
			heading: 'Figures',
			label: 'figure',
			Icon: FileText,
			onSelect: (item: SearchItem) => selectAndClose(() => onSearchTitle(item.text))
		},
		{
			type: 'category' as const,
			heading: 'Chart Types',
			label: 'chart type',
			Icon: BarChart3,
			onSelect: (item: SearchItem) => selectAndClose(() => onSearchTitle(item.text))
		},
		{
			type: 'state' as const,
			heading: 'States',
			label: 'state',
			Icon: MapPin,
			onSelect: (item: SearchItem) => selectAndClose(() => onSelectState(item.text))
		},
		{
			type: 'tag' as const,
			heading: 'Topics',
			label: 'topic',
			Icon: Tag,
			onSelect: (item: SearchItem) => selectAndClose(() => onSelectTheme(item.display))
		}
	];

	// Shared styles
	const GROUP_HEADING_CLASS =
		'[&_[cmdk-group-heading]]:px-2 [&_[cmdk-group-heading]]:py-1.5 [&_[cmdk-group-heading]]:font-sans [&_[cmdk-group-heading]]:text-[12px] [&_[cmdk-group-heading]]:font-bold [&_[cmdk-group-heading]]:tracking-wider [&_[cmdk-group-heading]]:text-foreground/60 [&_[cmdk-group-heading]]:capitalize';
	const ITEM_CLASS =
		'flex cursor-pointer items-center gap-2 px-2 font-sans text-xs transition-colors aria-selected:bg-foreground/5 aria-selected:text-foreground';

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
		if (!q) return {} as Record<ItemType, SearchItem[]>;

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

		const grouped: Record<ItemType, SearchItem[]> = {
			title: [],
			tag: [],
			category: [],
			state: []
		};
		for (const item of seen.values()) {
			if (grouped[item.type].length < MAX_PER_GROUP) grouped[item.type].push(item);
		}
		return grouped;
	});

	const hasResults = $derived(TYPE_CONFIG.some((cfg) => (results[cfg.type]?.length ?? 0) > 0));

	const displayLabel = $derived.by(() => {
		if (searchQuery) return searchQuery;
		if (selectedState) return selectedState;
		if (selectedTheme) return readableTag(selectedTheme);
		return '';
	});

	function clearFilters(e: MouseEvent) {
		e.preventDefault();
		e.stopPropagation();
		onSearchTitle('');
		onSelectState('');
		onSelectTheme('');
		onClearSearch();
		inputValue = '';
	}

	// Pick a stable subset of suggestions to show when dropdown opens
	const suggestions = $derived.by(() => {
		const MAX = 3;
		const grouped: Record<ItemType, SearchItem[]> = {
			title: [],
			tag: [],
			category: [],
			state: []
		};
		for (const item of searchItems) {
			if (grouped[item.type].length < MAX) grouped[item.type].push(item);
		}
		return grouped;
	});
</script>

{#snippet searchItem(item: SearchItem, cfg: (typeof TYPE_CONFIG)[number], compact = false)}
	<Command.Item
		value={`${cfg.type}:${item.text}`}
		onSelect={() => cfg.onSelect(item)}
		class="{ITEM_CLASS} {compact ? 'py-1' : 'py-1.5'}"
	>
		<cfg.Icon class="size-3 shrink-0 opacity-40" />
		<span class="truncate text-foreground/70">{item.text}</span>
		{#if compact}
			<span class="ml-auto font-sans text-[9px] text-foreground/70">{cfg.label}</span>
		{/if}
	</Command.Item>
{/snippet}

<Popover.Root bind:open>
	<Popover.Trigger bind:ref={triggerRef}>
		{#snippet child({ props })}
			<Button
				{...props}
				variant="outline"
				class="flex h-10 min-w-0 w-full items-center justify-between rounded-none px-3 py-2 font-sans {className}"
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
					<span class="truncate">Search figures, topics, charts...</span>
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
				aria-label="Search figures, topics, states, or chart types"
				class="text-normal rounded-none px-3 font-sans"
			></Command.Input>
			<Command.List class="max-h-[300px] overflow-y-auto border-none">
				{#if inputValue.trim().length === 0}
					<div class="px-1 py-2">
						<p
							class="px-2 pb-2 text-center font-sans text-xs font-bold tracking-wide text-foreground/90"
						>
							Search for something like...
						</p>
						{#each TYPE_CONFIG as cfg}
							{#each suggestions[cfg.type] as item (item.text)}
								{@render searchItem(item, cfg, true)}
							{/each}
						{/each}
					</div>
				{:else if !hasResults}
					<Command.Empty class="py-4 text-center font-sans text-xs text-muted-foreground">
						No results found.
					</Command.Empty>
				{:else}
					{#each TYPE_CONFIG as cfg}
						{#if results[cfg.type]?.length > 0}
							<Command.Group heading={cfg.heading} value={cfg.type} class={GROUP_HEADING_CLASS}>
								{#each results[cfg.type] as item (item.text)}
									{@render searchItem(item, cfg)}
								{/each}
							</Command.Group>
						{/if}
					{/each}
				{/if}
			</Command.List>
		</Command.Root>
	</Popover.Content>
</Popover.Root>
