<script lang="ts">
	import Fuse from 'fuse.js';
	import { tick } from 'svelte';
	import * as Command from '$lib/components/ui/command/index.js';
	import * as Popover from '$lib/components/ui/popover/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Search, FileText, Tag, BarChart3, MapPin, X } from '@lucide/svelte';
	import type { FigureEntry } from './tsne-renderer.js';

	// ── Props ──────────────────────────────────────────────────────────────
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

	// ── Popover state ─────────────────────────────────────────────────────
	let open = $state(false);
	let triggerRef = $state<HTMLButtonElement>(null!);
	let inputValue = $state('');

	function closeAndFocusTrigger() {
		open = false;
		tick().then(() => triggerRef?.focus());
	}

	// ── Build unique searchable items ─────────────────────────────────────
	type SearchItem = { text: string; type: 'title' | 'tag' | 'category' | 'state' };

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
					if (trimmed) tagSet.add(trimmed);
				}
			}
		}

		const items: SearchItem[] = [];
		for (const t of titleSet) items.push({ text: t, type: 'title' });
		for (const t of tagSet) items.push({ text: t, type: 'tag' });
		for (const c of catSet) items.push({ text: c, type: 'category' });
		for (const s of stateSet) items.push({ text: s, type: 'state' });
		return items;
	});

	// ── Fuse index ────────────────────────────────────────────────────────
	const fuse = $derived(
		new Fuse(searchItems, {
			keys: ['text'],
			threshold: 0.35,
			includeScore: true
		})
	);

	// ── Filtered results grouped by type ──────────────────────────────────
	const MAX_PER_GROUP = 5;

	const results = $derived.by(() => {
		const q = inputValue.trim();
		if (!q) return { titles: [], tags: [], categories: [], states: [] };

		const raw = fuse.search(q, { limit: 30 });

		const titles: string[] = [];
		const tags: string[] = [];
		const categories: string[] = [];
		const states: string[] = [];

		for (const r of raw) {
			const item = r.item;
			if (item.type === 'title' && titles.length < MAX_PER_GROUP) titles.push(item.text);
			else if (item.type === 'tag' && tags.length < MAX_PER_GROUP) tags.push(item.text);
			else if (item.type === 'category' && categories.length < MAX_PER_GROUP)
				categories.push(item.text);
			else if (item.type === 'state' && states.length < MAX_PER_GROUP) states.push(item.text);
		}

		return { titles, tags, categories, states };
	});

	const hasResults = $derived(
		results.titles.length > 0 ||
			results.tags.length > 0 ||
			results.categories.length > 0 ||
			results.states.length > 0
	);

	// ── Current display label ─────────────────────────────────────────────
	const displayLabel = $derived.by(() => {
		if (searchQuery) return searchQuery;
		if (selectedState) return selectedState;
		if (selectedTheme) return selectedTheme;
		return '';
	});

	// ── Handlers ──────────────────────────────────────────────────────────
	function handleSelectTitle(title: string) {
		onSearchTitle(title);
		inputValue = '';
		closeAndFocusTrigger();
	}

	function handleSelectTag(tag: string) {
		onSelectTheme(tag);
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
		e.stopPropagation(); // Prevents the popover from opening when clicking the 'X'

		// Clear all active filters
		onSearchTitle('');
		onSelectState('');
		onSelectTheme('');
		onClearSearch();
		inputValue = '';
	}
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
					<span class="truncate">Search titles, tags, states…</span>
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
				class="h-12 rounded-none   px-3 font-sans text-xs"
			></Command.Input>
			<Command.List class="max-h-[300px] overflow-y-auto">
				{#if inputValue.trim().length === 0}
					<Command.Empty>
						<span class="block px-3 py-4 text-center font-sans text-xs text-muted-foreground">
							Search across <strong>titles</strong>, <strong>tags</strong>,
							<strong>chart types</strong>, and <strong>states</strong>
						</span>
					</Command.Empty>
				{:else if !hasResults}
					<Command.Empty class="py-4 text-center font-sans text-xs text-muted-foreground"
						>No results found.</Command.Empty
					>
				{:else}
					{#if results.titles.length > 0}
						<Command.Group
							heading="Titles"
							value="titles"
							class="[&_[cmdk-group-heading]]:px-2 [&_[cmdk-group-heading]]:py-1.5 [&_[cmdk-group-heading]]:font-sans [&_[cmdk-group-heading]]:text-[12px] [&_[cmdk-group-heading]]:font-bold [&_[cmdk-group-heading]]:tracking-wider [&_[cmdk-group-heading]]:text-foreground/60 [&_[cmdk-group-heading]]:uppercase"
						>
							{#each results.titles as title (title)}
								<Command.Item
									value={`title:${title}`}
									onSelect={() => handleSelectTitle(title)}
									class="flex cursor-pointer items-center gap-2 px-2 py-1.5 font-sans text-xs transition-colors aria-selected:bg-foreground/5 aria-selected:text-foreground"
								>
									<FileText class="size-3 shrink-0 opacity-40" />
									<span class="truncate">{title}</span>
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
							{#each results.categories as cat (cat)}
								<Command.Item
									value={`cat:${cat}`}
									onSelect={() => handleSelectCategory(cat)}
									class="flex cursor-pointer items-center gap-2 px-2 py-1.5 font-sans text-xs transition-colors aria-selected:bg-foreground/5 aria-selected:text-foreground"
								>
									<BarChart3 class="size-3 shrink-0 opacity-40" />
									<span class="truncate">{cat}</span>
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
							{#each results.states as state (state)}
								<Command.Item
									value={`state:${state}`}
									onSelect={() => handleSelectState(state)}
									class="flex cursor-pointer items-center gap-2 px-2 py-1.5 font-sans text-xs transition-colors aria-selected:bg-foreground/5 aria-selected:text-foreground"
								>
									<MapPin class="size-3 shrink-0 opacity-40" />
									<span class="truncate">{state}</span>
								</Command.Item>
							{/each}
						</Command.Group>
					{/if}
					{#if results.tags.length > 0}
						<Command.Group
							heading="Tags"
							value="tags"
							class="[&_[cmdk-group-heading]]:px-2 [&_[cmdk-group-heading]]:py-1.5 [&_[cmdk-group-heading]]:font-sans [&_[cmdk-group-heading]]:text-[12px] [&_[cmdk-group-heading]]:font-bold [&_[cmdk-group-heading]]:tracking-wider [&_[cmdk-group-heading]]:text-foreground/60 [&_[cmdk-group-heading]]:uppercase"
						>
							{#each results.tags as tag (tag)}
								<Command.Item
									value={`tag:${tag}`}
									onSelect={() => handleSelectTag(tag)}
									class="flex cursor-pointer items-center gap-2 px-2 py-1.5 font-sans text-xs transition-colors aria-selected:bg-foreground/5 aria-selected:text-foreground"
								>
									<Tag class="size-3 shrink-0 opacity-40" />
									<span class="truncate text-[10px] tracking-wider uppercase">{tag}</span>
								</Command.Item>
							{/each}
						</Command.Group>
					{/if}
				{/if}
			</Command.List>
		</Command.Root>
	</Popover.Content>
</Popover.Root>
