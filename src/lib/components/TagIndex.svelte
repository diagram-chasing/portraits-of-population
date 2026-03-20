<script lang="ts">
	import { ScrollArea } from '$lib/components/ui/scroll-area/index.js';
	import * as Accordion from '$lib/components/ui/accordion/index.js';
	import type { FigureEntry } from './utils/tsne-renderer.js';
	import { tick } from 'svelte';

	interface Props {
		figures: FigureEntry[];
		selectedTheme: string | null;
		onSelectTheme: (tag: string) => void;
		mobile?: boolean;
	}

	let { figures, selectedTheme, onSelectTheme, mobile = false }: Props = $props();

	type Entry = { tag: string; label: string; count: number };
	type EntryGroup = { key?: string; entries: Entry[]; grouped: boolean };

	function readableValue(raw: string): string {
		const colon = raw.indexOf(':');
		const value = colon === -1 ? raw : raw.slice(colon + 1);
		return value.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
	}

	const sortByLabel = (arr: Entry[]) => arr.sort((a, b) => a.label.localeCompare(b.label));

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

	const VALID_CATEGORIES = new Set([
		'Bar Chart',
		'Pie Chart',
		'Illustration',
		'Line Chart',
		'Pyramid Chart',
		'Choropleth Map',
		'Line Map',
		'Symbol Map',
		'Pictogram',
		'Stacked Bar Chart',
		'Waffle Chart',
		'Dot Map',
		'Organogram',
		'Radial Chart',
		'Bubble Chart',
		'Table',
		'Photography',
		'Dot Density Map'
	]);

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

	const sectionsData = $derived.by(() => {
		const counts = new Map<string, number>();
		for (const fig of figures) {
			if (!fig.tags) continue;
			for (const t of fig.tags.split(';')) {
				const tag = t.trim();
				if (tag) counts.set(tag, (counts.get(tag) ?? 0) + 1);
			}
		}

		const geo: Entry[] = [];
		const timeRaw: { tag: string; label: string; count: number; endYear: number | null }[] = [];
		const topicMap = new Map<string, Entry[]>();
		const other: Entry[] = [];

		for (const [tag, count] of counts) {
			if (count < 2) continue;

			const label = readableValue(tag);
			const entry: Entry = { tag, label, count };

			if (tag.startsWith('geo:')) {
				if (!STATE_GEO_TAGS.has(tag)) geo.push(entry);
			} else if (tag.startsWith('time:')) {
				const value = tag.slice(5);
				let endYear = null;
				const rangeMatch = value.match(/^\d{4}-(\d{4})$/);

				if (rangeMatch) endYear = parseInt(rangeMatch[1], 10);
				else {
					const singleMatch = value.match(/^(\d{4})$/);
					if (singleMatch) endYear = parseInt(singleMatch[1], 10);
				}
				timeRaw.push({ tag, label, count, endYear });
			} else if (tag.startsWith('topic:')) {
				const value = tag.slice(6);
				const groupKey =
					SEMANTIC_GROUPS[value] ||
					value.split(/[_-]/)[0].charAt(0).toUpperCase() + value.split(/[_-]/)[0].slice(1);

				if (!topicMap.has(groupKey)) topicMap.set(groupKey, []);
				topicMap.get(groupKey)!.push(entry);
			} else {
				other.push(entry);
			}
		}

		const endYearBuckets = new Map<number, Entry>();
		const nonNumericTime: Entry[] = [];

		for (const t of timeRaw) {
			if (t.endYear !== null) {
				const existing = endYearBuckets.get(t.endYear);
				if (existing) existing.count += t.count;
				else
					endYearBuckets.set(t.endYear, { tag: t.tag, label: String(t.endYear), count: t.count });
			} else {
				nonNumericTime.push({ tag: t.tag, label: t.label, count: t.count });
			}
		}

		const timeGroups: EntryGroup[] = [
			{
				grouped: false,
				entries: [
					...Array.from(endYearBuckets.values()).sort(
						(a, b) => parseInt(a.label) - parseInt(b.label)
					),
					...nonNumericTime
				]
			}
		];

		const topicGroups: EntryGroup[] = Array.from(topicMap.entries())
			.map(([key, entries]) => ({
				key,
				entries: sortByLabel(entries),
				grouped: entries.length > 1
			}))
			.sort((a, b) => (a.key as string).localeCompare(b.key as string));

		if (other.length > 0) {
			topicGroups.push({ key: 'Other', entries: sortByLabel(other), grouped: true });
		}

		const geoMap = new Map<string, Entry[]>();
		for (const e of sortByLabel(geo)) {
			const l = e.label[0].toUpperCase();
			if (!geoMap.has(l)) geoMap.set(l, []);
			geoMap.get(l)!.push(e);
		}
		const geoGroups: EntryGroup[] = Array.from(geoMap.entries())
			.map(([key, entries]) => ({ key, entries, grouped: true }))
			.sort((a, b) => (a.key as string).localeCompare(b.key as string));

		const catCounts = new Map<string, number>();
		for (const fig of figures) {
			const cat = fig.category?.trim();
			if (cat && VALID_CATEGORIES.has(cat)) catCounts.set(cat, (catCounts.get(cat) ?? 0) + 1);
		}
		const typeEntries: Entry[] = Array.from(catCounts.entries())
			.filter(([, count]) => count > 2)
			.map(([cat, count]) => ({ tag: `category:${cat}`, label: cat, count }))
			.sort((a, b) => b.count - a.count);
		const typeGroups: EntryGroup[] =
			typeEntries.length > 0 ? [{ entries: typeEntries, grouped: false }] : [];

		return [
			{ title: 'Chart Type', groups: typeGroups },
			{ title: 'Topic', groups: topicGroups.filter((g) => g.entries.length > 0) },
			{ title: 'Time', groups: timeGroups.filter((g) => g.entries.length > 0) },
			{ title: 'Geography', groups: geoGroups.filter((g) => g.entries.length > 0) }
		].filter((section) => section.groups.length > 0);
	});

	let openSection = $state<string>('Chart Type');

	function getOpenSection() {
		return openSection;
	}

	function setOpenSection(next: string) {
		if (next) openSection = next;
	}

	$effect(() => {
		if (!selectedTheme) return;
		for (const section of sectionsData) {
			for (const group of section.groups) {
				if (group.entries.some((e) => e.tag === selectedTheme)) {
					openSection = section.title;
					return;
				}
			}
		}
	});

	let rootEl = $state<HTMLElement | null>(null);

	$effect(() => {
		if (!selectedTheme || !rootEl) return;
		void openSection; // re-run when accordion section changes

		let cancelled = false;

		tick().then(async () => {
			if (cancelled) return;

			const activeEl = rootEl?.querySelector(
				`[data-tag="${CSS.escape(selectedTheme)}"]`
			) as HTMLElement | null;
			if (!activeEl) return;

			const viewport = activeEl.closest('[data-slot="scroll-area-viewport"]') as HTMLElement | null;
			if (!viewport) return;

			// wait for the accordion-open animation to finish before measuring
			const accordionContent = activeEl.closest(
				'[data-slot="accordion-content"]'
			) as HTMLElement | null;
			if (accordionContent) {
				const animations = accordionContent.getAnimations?.() ?? [];
				if (animations.length > 0) {
					await Promise.allSettled(animations.map((a) => a.finished));
				}
			}

			if (cancelled) return;

			const viewportRect = viewport.getBoundingClientRect();
			const elRect = activeEl.getBoundingClientRect();
			const targetScroll =
				viewport.scrollTop +
				(elRect.top - viewportRect.top) -
				viewportRect.height / 2 +
				elRect.height / 2;
			viewport.scrollTo({ top: targetScroll, behavior: 'smooth' });
		});

		return () => {
			cancelled = true;
		};
	});
</script>

{#snippet row(entry: Entry, indentLevel = 0)}
	<button
		data-tag={entry.tag}
		onclick={() => onSelectTheme(entry.tag)}
		aria-pressed={selectedTheme === entry.tag}
		class="group flex w-full items-baseline gap-1.5 px-2 py-[1px] text-left transition-colors hover:cursor-pointer
      {indentLevel === 1 ? 'pl-3' : indentLevel === 2 ? 'pl-6' : ''}
      {selectedTheme === entry.tag
			? 'bg-foreground text-background'
			: 'text-foreground/70 hover:text-foreground'}"
	>
		<span class="shrink-0 font-sans text-[12px] leading-tight">{entry.label}</span>
		<span
			class="dotleader min-w-[8px] flex-1 overflow-hidden font-sans text-[12px] whitespace-nowrap {selectedTheme ===
			entry.tag
				? 'text-foreground/30'
				: 'text-foreground/15'}"
			aria-hidden="true"
		></span>
		<span
			class="shrink-0 font-sans text-xs {selectedTheme === entry.tag
				? 'text-background/90'
				: 'text-foreground/90'} tabular-nums">{entry.count}</span
		>
	</button>
{/snippet}

{#snippet groupMark(key: string)}
	<p class="mt-2 mb-0.5 pl-3 font-sans text-[10px] font-bold tracking-wider uppercase">
		{key}
	</p>
{/snippet}

{#snippet sectionContent(groups: EntryGroup[])}
	<div>
		{#each groups as group}
			<div>
				{#if group.grouped && group.key}
					{@render groupMark(group.key)}
					{#each group.entries as entry (entry.tag)}
						{@render row(entry, 2)}
					{/each}
				{:else}
					{#each group.entries as entry (entry.tag)}
						{@render row(entry, 1)}
					{/each}
				{/if}
			</div>
		{/each}
	</div>
{/snippet}

<Accordion.Root
	bind:ref={rootEl}
	type="single"
	bind:value={getOpenSection, setOpenSection}
	class="w-full px-3 md:px-0"
>
	{#each sectionsData as section (section.title)}
		<Accordion.Item value={section.title} class="border-foreground/10">
			<Accordion.Trigger
				class="py-2 font-heading text-[11px] font-bold tracking-widest text-foreground/90 uppercase hover:no-underline md:py-2"
			>
				{section.title}
			</Accordion.Trigger>
			<Accordion.Content class="pt-0 pb-1">
				<ScrollArea class="scroll-fade {mobile ? 'h-[35svh]' : 'h-[160px]'}">
					{@render sectionContent(section.groups)}
				</ScrollArea>
			</Accordion.Content>
		</Accordion.Item>
	{/each}
</Accordion.Root>

<style>
	.dotleader {
		height: 1em;
		background-image: radial-gradient(circle, #8f8b82 1px, transparent 1px);
		background-size: 5px 1px;
		background-repeat: repeat-x;
		background-position: left bottom;
	}

	:global(.scroll-fade [data-slot='scroll-area-viewport']) {
		padding-block: 1rem;
		padding-right: 0.75rem;
	}

	:global(.scroll-fade) {
		mask-image: linear-gradient(
			to bottom,
			transparent,
			black 1.25rem,
			black calc(100% - 1.25rem),
			transparent
		);
		-webkit-mask-image: linear-gradient(
			to bottom,
			transparent,
			black 1.25rem,
			black calc(100% - 1.25rem),
			transparent
		);
	}
</style>
