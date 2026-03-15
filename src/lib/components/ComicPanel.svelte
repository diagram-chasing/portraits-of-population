<script module lang="ts">
	let instanceCounter = 0;

	const rotationSequence = [-1.5, 1.1, -0.8, -1.7, 1.2, -1.2, -1.0];
</script>

<script lang="ts">
	import type { Snippet } from 'svelte';
	import { cn } from '$lib/utils.js';

	interface Props {
		src: string;
		alt?: string;
		side?: 'left' | 'right';
		width?: string;
		rotation?: number;
		class?: string;
		children?: Snippet;
	}

	const autoRotation = rotationSequence[instanceCounter % rotationSequence.length];
	instanceCounter++;

	let {
		src,
		alt = '',
		side = 'right',
		width = '380px',
		rotation = autoRotation,
		class: className,
		children
	}: Props = $props();
</script>

<aside
	class={cn(className, 'comic-clipping group z-10')}
	class:comic-panel-right={side === 'right'}
	class:comic-panel-left={side === 'left'}
	style:--cp-width={width}
	style:--cp-rotation="{rotation}deg"
>
	<div class="css-tape"></div>

	<div class="clipping-paper bg-[#fcfbf9] dark:bg-card">
		{#if children}
			<div class="clipping-caption">
				<p
					class="fluid-caption m-0 text-center font-sans leading-snug font-medium text-balance text-gray-800 italic dark:text-gray-200"
				>
					{@render children()}
				</p>
			</div>
		{/if}
		<figure class="relative m-0">
			<img
				{src}
				{alt}
				class="relative block h-auto w-full object-cover mix-blend-multiply dark:mix-blend-normal"
				draggable="false"
			/>
		</figure>
	</div>
</aside>

<style>
	.comic-clipping {
		container-type: inline-size;
		container-name: clipping;

		width: var(--cp-width, 380px);
		margin-bottom: 1.5rem;
		position: relative;
		transform: rotate(var(--cp-rotation));
		transition: transform 0.2s ease-in-out;
	}

	.clipping-paper {
		padding: 0.75rem;
		box-shadow:
			0 1px 3px rgba(0, 0, 0, 0.08),
			0 4px 12px rgba(0, 0, 0, 0.05),
			inset 0 0 0 1px rgba(0, 0, 0, 0.06);
	}

	.clipping-caption {
		padding-bottom: 0.75rem;
		margin-bottom: 0.75rem;
		border-bottom: 1px dashed rgba(0, 0, 0, 0.45);
	}

	.fluid-caption {
		font-size: clamp(0.85rem, 4cqw, 1rem);
	}

	.css-tape {
		position: absolute;
		top: -12px;
		left: 50%;
		transform: translateX(-50%) rotate(2deg);
		width: 90px;
		height: 28px;
		background-color: rgba(255, 255, 255, 0.4);
		box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
		backdrop-filter: blur(2px);
		z-index: 10;
		clip-path: polygon(1% 2%, 99% 0%, 98% 98%, 2% 100%);
		opacity: 0.95;
	}

	.dark .css-tape {
		background-color: rgba(255, 255, 255, 0.1);
	}

	.dark .clipping-caption {
		border-bottom-color: rgba(255, 255, 255, 0.15);
	}

	@media (max-width: 1250px) {
		.comic-clipping {
			width: 100%;
			float: none;
			margin: 2rem auto;
			max-width: var(--content-width);
			padding: 0 1rem;
		}
	}

	@media (min-width: 1250px) {
		.comic-clipping {
			--dynamic-width: clamp(var(--cp-width, 380px), calc(40vw - 300px), 550px);
			width: var(--dynamic-width);
		}

		.comic-panel-right {
			float: right;
			transform: translateY(-30%) rotate(var(--cp-rotation));
			margin-right: max(1rem, calc(50vw - 300px - var(--dynamic-width) - 2rem));
		}

		.comic-panel-left {
			float: left;
			transform: translateY(-30%) rotate(var(--cp-rotation));
			margin-left: max(1rem, calc(50vw - 300px - var(--dynamic-width) - 2rem));
		}
	}
</style>
