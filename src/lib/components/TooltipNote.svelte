<script lang="ts">
	import type { Snippet } from 'svelte';
	import { MediaQuery } from 'svelte/reactivity';
	import * as Tooltip from '$lib/components/ui/tooltip/index.js';
	import * as Popover from '$lib/components/ui/popover/index.js';

	let { note, children }: { note: string; children: Snippet } = $props();

	const desktop = new MediaQuery('min-width: 768px');
</script>

<!-- {#if desktop.current}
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
{:else} -->
	<Popover.Root>
		<Popover.Trigger class="note-trigger">
			{@render children()}
		</Popover.Trigger>
		<Popover.Content class="w-56 p-4 text-sm text-wrap" sideOffset={6}>
			{note}
		</Popover.Content>
	</Popover.Root>
<!-- {/if} -->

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
