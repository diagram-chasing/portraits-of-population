<script lang="ts">
	import type { Snippet } from 'svelte';
	import { cn } from '$lib/utils.js';
	import emblemSrc from '$lib/assets/images/emblem.svg';

	interface Props {
		titleHi?: string;
		titleEn?: string;
		authorName?: string;
		authorTitle?: string;
		citation?: string;
		class?: string;
		children: Snippet;
	}

	let {
		titleHi = 'भारत सरकार',
		titleEn = 'GOVERNMENT OF INDIA',
		authorName = 'Anonymous',
		authorTitle = 'Joint Secretary to the Govt. of India',
		citation = 'Census of India, 1971 — Introduction',
		class: className,
		children
	}: Props = $props();
</script>

<figure class={cn('mx-auto flex max-w-2xl justify-center', className)}>
	<div class="paper-stack">
		<div class="paper-card opacity-50"></div>
		<div class="paper-card opacity-50"></div>
		<div
			class="paper-texture relative w-full max-w-3xl px-5 pt-4 pb-4 font-serif text-gray-900 shadow-md"
		>
			<div class="mb-3 flex items-center gap-3 border-b border-gray-800 pb-3">
				<img
					src={emblemSrc}
					alt="National Emblem of India"
					class="h-auto w-8 opacity-85 mix-blend-multiply grayscale"
				/>
				<div class="flex flex-col">
					<span class="text-sm leading-tight font-bold tracking-wide" lang="hi">{titleHi}</span>
					<span
						class="font-heading text-xs leading-tight font-bold tracking-tight text-gray-800 uppercase"
						>{titleEn}</span
					>
				</div>
			</div>

			<div
				class="doc-content text-justify font-sans text-sm leading-relaxed opacity-90 mix-blend-multiply"
			>
				{@render children()}
			</div>

			{#if citation || authorName || authorTitle}
				<div
					class="mt-4 flex items-start justify-between gap-4 border-t border-gray-800 pt-3 font-sans text-xs opacity-90 mix-blend-multiply"
				>
					<div class="text-gray-800">
						{#if citation}
							<span class="leading-snug font-medium">{citation}</span>
						{/if}
					</div>

					<div class="text-right font-sans">
						{#if authorName || authorTitle}
							<div class="font-bold tracking-wide text-gray-800 uppercase">{authorName}</div>
							<div class="mt-0.5 text-gray-600">{authorTitle}</div>
						{/if}
					</div>
				</div>
			{/if}
		</div>
	</div>
</figure>

<style>
	.paper-texture {
		background-color: #f4f1ea;
		background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)' opacity='0.06'/%3E%3C/svg%3E");
	}

	/* Restored clean, readable paragraph styling */
	:global(.doc-content p) {
		margin-bottom: 1rem;
		font-size: medium !important;
		text-indent: 2rem;
	}

	/* Prevent extra space at the bottom of the content block */
	:global(.doc-content p:last-child) {
		margin-bottom: 0;
	}
</style>
