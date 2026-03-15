<script lang="ts">
	import type { Snippet } from 'svelte';
	import { cn } from '$lib/utils.js';

	interface Props {
		src: string;
		alt?: string;
		side?: 'left' | 'right';
		/** Fixed width of the panel on desktop */
		width?: string;
		class?: string;
		children?: Snippet;
	}

	let {
		src,
		alt = '',
		side = 'right',
		width = '390px',
		class: className,
		children
	}: Props = $props();
</script>

<aside
	class={cn(className)}
	class:comic-panel={true}
	class:comic-panel-right={side === 'right'}
	class:comic-panel-left={side === 'left'}
	style:--cp-width={width}
>
	<div>
		<figure class="mx-4 border md:mx-0">
			{#if children}
				<div class="border-b bg-white px-2 py-3">
					<p class="m-0 text-center font-sans text-sm leading-snug font-medium italic">
						{@render children()}
					</p>
				</div>
			{/if}
			<div class="relative">
				<img {src} {alt} class="relative z-0 block h-auto w-full" draggable="false" />
			</div>
		</figure>
	</div>
</aside>

<style>
	.comic-panel {
		width: var(--cp-width, 390px);
		margin-bottom: 0.75rem;
	}

	@media (max-width: 1250px) {
		.comic-panel {
			width: 100%;
			float: none;
			margin: 0 auto;
			max-width: var(--content-width);
		}
	}

	@media (min-width: 1250px) {
		.comic-panel-right {
			float: right;
			transform: translateY(-30%);
			margin-right: max(1rem, calc(50vw - 300px - var(--cp-width, 260px) - 2rem));
		}

		.comic-panel-left {
			float: left;
			transform: translateY(-30%);
			margin-left: max(1rem, calc(50vw - 300px - var(--cp-width, 260px) - 2rem));
		}
	}
</style>
