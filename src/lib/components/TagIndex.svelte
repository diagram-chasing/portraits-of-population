<script lang="ts">
	import { ScrollArea } from '$lib/components/ui/scroll-area/index.js';
	import type { FigureEntry } from './tsne-renderer.js';
	import { tick } from 'svelte';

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

	const sections = $derived.by(() => {
		const geo: Entry[] = [];
		const time: Entry[] = [];
		const topicMap = new Map<string, Entry[]>();
		const other: Entry[] = [];

		for (const [tag, count] of tagCounts) {
			if (count <= 3) continue;

			const label = readableValue(tag);
			const entry: Entry = { tag, label, count };
			if (tag.startsWith('geo:')) {
				geo.push(entry);
			} else if (tag.startsWith('time:')) {
				time.push(entry);
			} else if (tag.startsWith('topic:')) {
				const value = tag.slice(6);
				const firstWord = value.split('_')[0].split('-')[0];
				const groupKey = firstWord[0].toUpperCase() + firstWord.slice(1);
				if (!topicMap.has(groupKey)) topicMap.set(groupKey, []);
				topicMap.get(groupKey)!.push(entry);
			} else {
				other.push(entry);
			}
		}

		geo.sort((a, b) => a.label.localeCompare(b.label));

		time.sort((a, b) => {
			const aYear = parseInt(a.tag.slice(5));
			const bYear = parseInt(b.tag.slice(5));
			if (!isNaN(aYear) && !isNaN(bYear)) return aYear - bYear;
			if (!isNaN(aYear)) return -1;
			if (!isNaN(bYear)) return 1;
			return a.tag.localeCompare(b.tag);
		});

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
		class="group mb-1 flex w-full items-baseline gap-2 text-left transition-colors hover:cursor-pointer
      {indentLevel === 1 ? 'pl-4' : indentLevel === 2 ? 'pl-8' : ''}
      {selectedTheme === entry.tag
			? 'font-bold text-foreground'
			: 'text-foreground/70 hover:text-foreground'}"
	>
		<span class="shrink-0 font-sans text-sm">{entry.label}</span>
		<span
			class="dotleader min-w-[12px] flex-1 overflow-hidden font-sans text-sm whitespace-nowrap
        {selectedTheme === entry.tag ? 'text-foreground/30' : 'text-foreground/15'}"
			aria-hidden="true"
		></span>
		<span
			class="shrink-0 font-sans text-xs tabular-nums
        {selectedTheme === entry.tag ? 'text-foreground/80' : 'text-foreground/40'}"
			>{entry.count}</span
		>
	</button>
{/snippet}

{#snippet sectionHeader(label: string)}
	<p
		class="mt-6 mb-3 border-b border-foreground/10 pb-1.5 font-heading text-sm font-bold tracking-wide text-foreground/90 uppercase first:mt-0"
	>
		{label}
	</p>
{/snippet}

{#snippet letterMark(letter: string)}
	<p class="mt-3 mb-1.5 pl-4 font-heading text-sm font-bold text-foreground/80 first:mt-0">
		{letter}
	</p>
{/snippet}

{#snippet groupMark(key: string)}
	<p
		class="mt-3 mb-1.5 pl-4 font-sans text-xs font-bold tracking-wider text-foreground/60 uppercase first:mt-0"
	>
		{key}
	</p>
{/snippet}

{#snippet timeContent()}
	{#if sections.time.length > 0}
		<section>
			{@render sectionHeader('Time')}
			{#each sections.time as entry (entry.tag)}
				{@render row(entry, 1)}
			{/each}
		</section>
	{/if}
{/snippet}

{#snippet geoContent()}
	{#if sections.geoGroups.length > 0}
		<section>
			{@render sectionHeader('Geography')}
			{#each sections.geoGroups as group (group.letter)}
				<div>
					{@render letterMark(group.letter)}
					{#each group.entries as entry (entry.tag)}
						{@render row(entry, 2)}
					{/each}
				</div>
			{/each}
		</section>
	{/if}
{/snippet}

{#snippet topicContent()}
	{#if sections.topicGroups.length > 0 || sections.other.length > 0}
		<section>
			{@render sectionHeader('Topic')}
			{#each sections.topicGroups as group (group.key)}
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
			{#if sections.other.length > 0}
				<div>
					{@render groupMark('Other')}
					{#each sections.other as entry (entry.tag)}
						{@render row(entry, 2)}
					{/each}
				</div>
			{/if}
		</section>
	{/if}
{/snippet}

<h3 class="text-center font-sans text-xs font-bold text-foreground/70 md:-mt-10">Index</h3>
{#if mobile}
	<ScrollArea bind:viewportRef={viewportElement} class="scroll-fade h-[50svh]">
		<div class="px-5 py-6">
			{@render timeContent()}
			{@render geoContent()}
			{@render topicContent()}
		</div>
	</ScrollArea>
{:else}
	<ScrollArea bind:viewportRef={viewportElement} class="scroll-fade h-[200px] w-100">
		<div class="py-6">
			{@render timeContent()}
			{@render geoContent()}
			{@render topicContent()}
		</div>
	</ScrollArea>
{/if}

<style>
	.dotleader::after {
		content: '.........................................................................................';
		letter-spacing: 3px;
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
