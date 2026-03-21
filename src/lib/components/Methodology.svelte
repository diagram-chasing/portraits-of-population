<script lang="ts">
	import type { Snippet } from 'svelte';
	import * as Collapsible from '$lib/components/ui/collapsible/index.js';
	import ChevronRight from '@lucide/svelte/icons/chevron-right';

	let {
		title = 'Methodology',
		open = false,
		children
	}: {
		title?: string;
		open?: boolean;
		children: Snippet;
	} = $props();
</script>

<aside class="methodology">
	<Collapsible.Root bind:open>
		<Collapsible.Trigger class="methodology-trigger">
			<ChevronRight size={16} class="methodology-chevron" />
			<span>{title}</span>
		</Collapsible.Trigger>
		<Collapsible.Content>
			<div class="methodology-body">
				{@render children()}
			</div>
		</Collapsible.Content>
	</Collapsible.Root>
</aside>

<style>
	.methodology {
		border-top: 1px solid var(--border);
	}

	:global(.methodology-trigger) {
		display: flex;
		align-items: center;
		gap: 0.375rem;
		width: 100%;
		padding: 0.75rem 0;
		font-family: var(--font-heading);
		font-size: 0.8125rem;
		font-weight: 600;
		letter-spacing: 0.03em;
		text-transform: uppercase;
		color: var(--muted-foreground);
		background: none;
		border: none;
		cursor: pointer;
	}

	:global(.methodology-trigger:hover) {
		color: var(--foreground);
	}

	:global(.methodology-chevron) {
		transition: transform 150ms ease;
		flex-shrink: 0;
	}

	:global([data-state='open'] .methodology-chevron) {
		transform: rotate(90deg);
	}

	.methodology-body {
		padding-bottom: 1.5rem;
		font-size: 0.875rem;
		line-height: 1.7;
		color: var(--muted-foreground);
	}

	.methodology-body :global(p) {
		margin-block: 0.75rem;
	}

	.methodology-body :global(p:first-child) {
		margin-top: 0;
	}
</style>
