<script lang="ts">
	import type { Snippet } from 'svelte';
	import * as Popover from '$lib/components/ui/popover/index.js';
	import { Info } from '@lucide/svelte';

	let { note, children }: { note: string; children: Snippet } = $props();
</script>

<Popover.Root>
	<Popover.Trigger class="note-trigger">
		<Info size={12} strokeWidth={2} />
		{@render children()}
	</Popover.Trigger>
	<Popover.Content class="w-56 p-4 text-sm text-wrap" sideOffset={6}>
		{note}
	</Popover.Content>
</Popover.Root>

<style>
	:global(.note-trigger) {
		display: inline-flex;
		align-items: center;
		gap: 0.25rem;
		background-color: var(--secondary);
		border: 1px solid color-mix(in oklch, var(--foreground) 30%, transparent);
		border-radius: 0.15rem;
		color: var(--foreground);
		padding: 0 0.45rem;
		line-height: 1.6;
		cursor: pointer;
		transition: color 0.2s ease;
		vertical-align: middle;
	}

	:global(.note-trigger:hover) {
		color: var(--foreground);
	}
</style>
