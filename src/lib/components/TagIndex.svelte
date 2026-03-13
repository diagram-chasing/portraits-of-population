<script lang="ts">
	import Fuse from 'fuse.js';
	import { ScrollArea } from '$lib/components/ui/scroll-area/index.js';
	import * as InputGroup from '$lib/components/ui/input-group/index.js';
	import type { FigureEntry } from './tsne-renderer.js';
	import { tick } from 'svelte';
	import { Search } from '@lucide/svelte';

	interface Props {
		figures: FigureEntry[];
		selectedTheme: string | null;
		onSelectTheme: (tag: string) => void;
		mobile?: boolean;
	}

	let { figures, selectedTheme, onSelectTheme, mobile = false }: Props = $props();

	function readableValue(raw: string): string {
		const colon = raw.indexOf(':');
		const value = colon === -1 ? raw : raw.slice(colon + 1);
		return value.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
	}

	const tagCounts = $derived.by(() => {
		const counts = new Map<string, number>();
		for (const fig of figures) {
			if (!fig.tags) continue;
			for (const t of fig.tags.split(';')) {
				const tag = t.trim();
				if (tag) counts.set(tag, (counts.get(tag) ?? 0) + 1);
			}
		}
		return counts;
	});

	type Entry = { tag: string; label: string; count: number };

	// Semantic grouping for topics that should be grouped under an explicit parent
	const SEMANTIC_GROUPS: Record<string, string> = {
		buddhism: 'Religion',
		hinduism: 'Religion',
		islam: 'Religion',
		jainism: 'Religion',
		sikhism: 'Religion',
		christianity: 'Religion',
		christian_population: 'Religion',
		hindu_population: 'Religion',
		muslim_population: 'Religion',
		muslims: 'Religion',
		religious_buildings: 'Religion',
		religious_composition: 'Religion',
		religion: 'Religion',
		scheduled_caste: 'Caste',
		scheduled_tribes: 'Caste',
		caste: 'Caste'
	};

	// Indian state geo tags to exclude (already covered by IndiaTileMap)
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

	const sections = $derived.by(() => {
		const geo: Entry[] = [];
		const timeRaw: { tag: string; label: string; count: number; endYear: number | null }[] = [];
		const topicMap = new Map<string, Entry[]>();
		const other: Entry[] = [];

		for (const [tag, count] of tagCounts) {
			if (count <= 2) continue;

			const label = readableValue(tag);
			const entry: Entry = { tag, label, count };

			if (tag.startsWith('geo:')) {
				if (!STATE_GEO_TAGS.has(tag)) geo.push(entry);
			} else if (tag.startsWith('time:')) {
				const value = tag.slice(5);
				const rangeMatch = value.match(/^(\d{4})-(\d{4})$/);
				const singleMatch = value.match(/^(\d{4})$/);
				const endYear = rangeMatch
					? parseInt(rangeMatch[2])
					: singleMatch
						? parseInt(singleMatch[1])
						: null;
				timeRaw.push({ tag, label, count, endYear });
			} else if (tag.startsWith('topic:')) {
				const value = tag.slice(6);
				const semanticGroup = SEMANTIC_GROUPS[value];
				if (semanticGroup) {
					if (!topicMap.has(semanticGroup)) topicMap.set(semanticGroup, []);
					topicMap.get(semanticGroup)!.push(entry);
				} else {
					const firstWord = value.split('_')[0].split('-')[0];
					const groupKey = firstWord[0].toUpperCase() + firstWord.slice(1);
					if (!topicMap.has(groupKey)) topicMap.set(groupKey, []);
					topicMap.get(groupKey)!.push(entry);
				}
			} else {
				other.push(entry);
			}
		}

		geo.sort((a, b) => a.label.localeCompare(b.label));

		// Normalize time: merge entries with the same end year
		const endYearBuckets = new Map<number, { tags: string[]; totalCount: number }>();
		const nonNumericTime: Entry[] = [];

		for (const t of timeRaw) {
			if (t.endYear !== null) {
				const bucket = endYearBuckets.get(t.endYear);
				if (bucket) {
					bucket.tags.push(t.tag);
					bucket.totalCount += t.count;
				} else {
					endYearBuckets.set(t.endYear, { tags: [t.tag], totalCount: t.count });
				}
			} else {
				nonNumericTime.push({ tag: t.tag, label: t.label, count: t.count });
			}
		}

		const time: Entry[] = [];
		for (const [year, bucket] of endYearBuckets) {
			time.push({ tag: bucket.tags[0], label: String(year), count: bucket.totalCount });
		}
		time.sort((a, b) => parseInt(a.label) - parseInt(b.label));
		time.push(...nonNumericTime);

		const geoLetterMap = new Map<string, Entry[]>();
		for (const e of geo) {
			const l = e.label[0].toUpperCase();
			if (!geoLetterMap.has(l)) geoLetterMap.set(l, []);
			geoLetterMap.get(l)!.push(e);
		}
		const geoGroups = [...geoLetterMap.entries()]
			.sort(([a], [b]) => a.localeCompare(b))
			.map(([letter, entries]) => ({ letter, entries }));

		const topicGroups: { key: string; entries: Entry[]; grouped: boolean }[] = [];
		for (const [key, entries] of topicMap) {
			entries.sort((a, b) => a.label.localeCompare(b.label));
			topicGroups.push({ key, entries, grouped: entries.length > 1 });
		}
		topicGroups.sort((a, b) => a.key.localeCompare(b.key));

		other.sort((a, b) => a.label.localeCompare(b.label));

		return { geoGroups, time, topicGroups, other };
	});

	// --- Fuse-based filter ---
	let filterText = $state('');

	// Flat list of all entries for fuse searching
	const allEntries = $derived.by(() => {
		const entries: Entry[] = [];
		for (const e of sections.time) entries.push(e);
		for (const g of sections.geoGroups) entries.push(...g.entries);
		for (const g of sections.topicGroups) entries.push(...g.entries);
		entries.push(...sections.other);
		return entries;
	});

	const indexFuse = $derived(
		new Fuse(allEntries, {
			keys: ['label'],
			threshold: 0.35,
			includeScore: true
		})
	);

	const filteredSections = $derived.by(() => {
		const q = filterText.trim();
		if (!q) return sections;

		const matchedTags = new Set(indexFuse.search(q, { limit: 40 }).map((r) => r.item.tag));

		const filterEntries = (entries: Entry[]) => entries.filter((e) => matchedTags.has(e.tag));

		const geoGroups = sections.geoGroups
			.map((g) => ({ ...g, entries: filterEntries(g.entries) }))
			.filter((g) => g.entries.length > 0);

		const time = filterEntries(sections.time);

		const topicGroups = sections.topicGroups
			.map((g) => ({ ...g, entries: filterEntries(g.entries) }))
			.filter((g) => g.entries.length > 0);

		const otherFiltered = filterEntries(sections.other);

		return { geoGroups, time, topicGroups, other: otherFiltered };
	});

	let viewportElement = $state<HTMLElement | null>(null);

	$effect(() => {
		if (selectedTheme && viewportElement) {
			tick().then(() => {
				const activeEl = viewportElement?.querySelector(
					`[data-tag="${CSS.escape(selectedTheme)}"]`
				) as HTMLElement;

				if (activeEl && viewportElement) {
					const itemTop = activeEl.offsetTop;
					const offset = 40;

					viewportElement.scrollTo({
						top: itemTop - offset,
						behavior: 'smooth'
					});
				}
			});
		}
	});
</script>

{#snippet row(entry: Entry, indentLevel = 0)}
	<button
		data-tag={entry.tag}
		onclick={() => onSelectTheme(entry.tag)}
		class="group flex w-full items-baseline gap-1.5 py-[1px] text-left transition-colors hover:cursor-pointer
      {indentLevel === 1 ? 'pl-3' : indentLevel === 2 ? 'pl-6' : ''}
      {selectedTheme === entry.tag
			? 'font-bold text-foreground'
			: 'text-foreground/70 hover:text-foreground'}"
	>
		<span class="shrink-0 font-sans text-[12px] leading-tight">{entry.label}</span>
		<span
			class="dotleader min-w-[8px] flex-1 overflow-hidden font-sans text-[12px] whitespace-nowrap
        {selectedTheme === entry.tag ? 'text-foreground/30' : 'text-foreground/15'}"
			aria-hidden="true"
		></span>
		<span
			class="shrink-0 font-sans text-xs tabular-nums
        {selectedTheme === entry.tag ? 'text-foreground/80' : 'text-foreground/80'}"
			>{entry.count}</span
		>
	</button>
{/snippet}

{#snippet sectionHeader(label: string)}
	<p
		class="mt-4 mb-1.5 border-b border-foreground/10 pb-1 font-heading text-[11px] font-bold tracking-widest text-foreground/90 uppercase first:mt-0"
	>
		{label}
	</p>
{/snippet}

{#snippet groupMark(key: string)}
	<p
		class="mt-2 mb-0.5 pl-3 font-sans text-[10px] font-bold tracking-wider text-foreground/55 uppercase"
	>
		{key}
	</p>
{/snippet}

{#snippet filterInput()}
	<div class={mobile ? 'px-5' : ''}>
		<InputGroup.Root class="rounded-none border-x-0 border-t-0 shadow-none">
			<InputGroup.Input
				bind:value={filterText}
				placeholder="Browse by topic..."
				class="font-sans text-xs! placeholder:text-foreground/80"
			/>
		</InputGroup.Root>
	</div>
{/snippet}

{#snippet timeContent()}
	{#if filteredSections.time.length > 0}
		<section>
			{@render sectionHeader('Time')}
			{#each filteredSections.time as entry (entry.tag)}
				{@render row(entry, 1)}
			{/each}
		</section>
	{/if}
{/snippet}

{#snippet geoContent()}
	{#if filteredSections.geoGroups.length > 0}
		<section>
			{@render sectionHeader('Geography')}
			{#each filteredSections.geoGroups as group (group.letter)}
				<div>
					{@render groupMark(group.letter)}
					{#each group.entries as entry (entry.tag)}
						{@render row(entry, 2)}
					{/each}
				</div>
			{/each}
		</section>
	{/if}
{/snippet}

{#snippet topicContent()}
	{#if filteredSections.topicGroups.length > 0 || filteredSections.other.length > 0}
		<section>
			{@render sectionHeader('Topic')}
			{#each filteredSections.topicGroups as group (group.key)}
				<div>
					{#if group.grouped}
						{@render groupMark(group.key)}
						{#each group.entries as entry (entry.tag)}
							{@render row(entry, 2)}
						{/each}
					{:else}
						{@render row(group.entries[0], 1)}
					{/if}
				</div>
			{/each}
			{#if filteredSections.other.length > 0}
				<div>
					{@render groupMark('Other')}
					{#each filteredSections.other as entry (entry.tag)}
						{@render row(entry, 2)}
					{/each}
				</div>
			{/if}
		</section>
	{/if}
{/snippet}

{@render filterInput()}
{#if mobile}
	<ScrollArea bind:viewportRef={viewportElement} class="scroll-fade h-[50svh]">
		<div class="px-5 py-3">
			{@render timeContent()}
			{@render topicContent()}
			{@render geoContent()}
		</div>
	</ScrollArea>
{:else}
	<ScrollArea bind:viewportRef={viewportElement} class="scroll-fade h-[240px] w-full">
		<div class="py-3">
			{@render timeContent()}
			{@render topicContent()}
			{@render geoContent()}
		</div>
	</ScrollArea>
{/if}

<style>
	.dotleader {
		height: 1em;
		background-image: radial-gradient(circle, #8f8b82 1px, transparent 1px);
		background-size: 5px 1px;
		background-repeat: repeat-x;
		background-position: left bottom;
	}

	:global(.scroll-fade) {
		-webkit-mask-image: linear-gradient(
			to bottom,
			transparent,
			black 1.5rem,
			black calc(100% - 1.5rem),
			transparent
		);
		mask-image: linear-gradient(
			to bottom,
			transparent,
			black 1.5rem,
			black calc(100% - 1.5rem),
			transparent
		);
	}
</style>
