<script lang="ts">
	import type { CslEntry } from '$lib/cite.js';
	import { formatAuthors, formatYear } from '$lib/cite.js';

	let {
		entries,
		title = 'References'
	}: {
		entries: CslEntry[];
		title?: string;
	} = $props();

	const sorted = $derived(
		[...entries].sort((a, b) => {
			const aName = a.author?.[0]?.family ?? '';
			const bName = b.author?.[0]?.family ?? '';
			return aName.localeCompare(bName);
		})
	);
</script>

<section class="bibliography">
	<h2>{title}</h2>
	<ol>
		{#each sorted as entry (entry.id)}
			<li id={entry.id}>
				<span class="bib-authors">{formatAuthors(entry.author ?? entry.editor)}</span>
				{#if entry.issued}
					<span class="bib-year">({formatYear(entry.issued)})</span>
				{/if}
				{#if entry.title}
					<span class="bib-title">{entry.title}{entry['container-title'] ? '.' : ''}</span>
				{/if}
				{#if entry['container-title']}
					<em class="bib-container">{entry['container-title']}</em>{#if entry.volume}<span>, {entry.volume}</span>{/if}{#if entry.issue}<span>({entry.issue})</span>{/if}{#if entry.page}<span>, {entry.page}</span>{/if}.
				{/if}
				{#if entry.publisher}
					<span class="bib-publisher">{entry.publisher}{entry['publisher-place'] ? `, ${entry['publisher-place']}` : ''}.</span>
				{/if}
				{#if entry.URL}
					<a href={entry.URL} class="bib-url" target="_blank" rel="noopener">{entry.DOI ? `doi:${entry.DOI}` : entry.URL}</a>
				{/if}
			</li>
		{/each}
	</ol>
</section>

<style>
	.bibliography {
		border-top: 1px solid var(--border);
		padding-top: 1.5rem;
		margin-bottom: 2.5rem;
	}

	h2 {
		font-family: var(--font-heading);
		font-size: 0.8125rem;
		font-weight: 600;
		letter-spacing: 0.03em;
		text-transform: uppercase;
		color: var(--muted-foreground);
		margin: 0 0 1rem;
		padding: 0;
		border: none;
	}

	ol {
		list-style: none;
		padding: 0;
		margin: 0;
		display: flex;
		flex-direction: column;
		gap: 0.75rem;
	}

	li {
		font-size: 0.8125rem;
		line-height: 1.6;
		color: var(--muted-foreground);
		padding-left: 1.5rem;
		text-indent: -1.5rem;
	}

	.bib-authors {
		font-weight: 500;
		color: var(--foreground);
	}

	.bib-year {
		margin-inline: 0.2em;
	}

	.bib-title {
		margin-inline: 0.2em;
	}

	.bib-url {
		word-break: break-all;
		color: var(--muted-foreground);
		text-decoration: underline;
		text-decoration-style: dotted;
		text-underline-offset: 2px;
	}

	.bib-url:hover {
		color: var(--foreground);
	}
</style>
