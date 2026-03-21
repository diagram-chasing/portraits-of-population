<script lang="ts">
	import type { Snippet } from 'svelte';
	import { cn } from '$lib/utils.js';

	interface Props {
		side?: 'left' | 'right';
		width?: string;
		class?: string;
		children: Snippet;
	}

	let { side = 'right', width = '55%', class: className, children }: Props = $props();
</script>

<aside class={cn(`side-float side-float-${side}`, className)} style:--sf-width={width}>
	{@render children()}
</aside>

<style>
	.side-float {
		width: var(--sf-width, 55%);
		max-width: 280px;
		margin-bottom: 0.75rem;
	}

	.side-float-right {
		float: right;
		margin-left: 1.25rem;
	}

	.side-float-left {
		float: left;
		margin-right: 1.25rem;
	}


	@media (max-width: 767px) {
		.side-float-right,
		.side-float-left {
			float: none;
			width: 100%;
			margin-left: 0;
			margin-right: 0;
		}
	}
</style>
