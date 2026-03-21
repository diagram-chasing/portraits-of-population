<script lang="ts">
	import type { Snippet } from 'svelte';
	import { Plot } from 'svelteplot';

	let {
		source,
		note,
		breakout = false,
		maxWidth,
		class: className,
		children,
		...plotProps
	}: {
		source?: string;
		note?: string;
		breakout?: boolean;
		maxWidth?: string;
		class?: string;
		children: Snippet;
		[key: string]: unknown;
	} = $props();
</script>

<div
	class="chart-container {className ?? ''}"
	class:chart-breakout={breakout}
	style:--chart-max-width={maxWidth}
>
	<Plot {...plotProps}>
		{@render children()}

		{#snippet footer()}
			{#if note}
				<p class="chart-note">{note}</p>
			{/if}
			{#if source}
				<p class="chart-source">{source}</p>
			{/if}
		{/snippet}
	</Plot>
</div>
