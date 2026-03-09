<script lang="ts">
	import type { Snippet } from 'svelte';
	import * as Tooltip from '$lib/components/ui/tooltip/index.js';

	let { note, children }: { note: string; children: Snippet } = $props();
</script>

<Tooltip.Provider>
	<Tooltip.Root>
		<Tooltip.Trigger class="note-trigger">
			{@render children()}
		</Tooltip.Trigger>
		<Tooltip.Content class="w-56 p-4 text-sm text-wrap" sideOffset={6}>
			{note}
		</Tooltip.Content>
	</Tooltip.Root>
</Tooltip.Provider>

<style>
	:global(.note-trigger) {
		text-decoration: underline;
		text-decoration-style: dotted;
		text-decoration-color: oklch(0.45 0.01 248 / 0.85);
		text-underline-offset: 3px;
		text-decoration-thickness: 2px;
		cursor: help;
		background-color: oklch(0.85 0.02 85 / 0.85);
		padding-inline: 4px;
		line-height: 1.4;
		border-radius: 2px;
	}
</style>
