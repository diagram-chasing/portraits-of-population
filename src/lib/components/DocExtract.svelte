<script lang="ts">
	import type { Snippet } from 'svelte';
	import emblemSrc from '$lib/assets/images/emblem.svg';

	interface Props {
		titleHi?: string;
		titleEn?: string;
		docNumber?: string;
		date?: string;
		authorName?: string;
		authorTitle?: string;
		citation?: string;
		children: Snippet;
	}

	let {
		titleHi = 'भारत सरकार',
		titleEn = 'GOVERNMENT OF INDIA',
		date = 'February 21, 2026',
		authorName = 'Dr. A. K. Sharma',
		authorTitle = 'Joint Secretary to the Govt. of India',
		citation = 'Ref: Gazette Notification Pt. II, Sec 3(i)',
		children
	}: Props = $props();
</script>

<figure class="mx-auto flex max-w-2xl justify-center">
	<div
		class="paper-texture relative w-full max-w-3xl border border-border/20 p-6 font-serif text-gray-900 shadow-lg sm:p-6"
	>
		<div
			class="l flexpx-1 absolute top-4 right-4 font-sans text-xs font-bold tracking-wider text-gray-800 uppercase"
		>
			<span>{date}</span>
		</div>
		<div class="mb-6 flex flex-col items-center border-b border-gray-800 pb-4">
			<img
				src={emblemSrc}
				alt="National Emblem of India"
				class="mb-2 h-auto w-10 opacity-85 mix-blend-multiply grayscale"
			/>

			<h1 class="mb-0.5 text-center text-lg font-bold tracking-wide">{titleHi}</h1>
			<h2
				class="text-center font-heading text-base font-bold tracking-tight text-gray-800 uppercase"
			>
				{titleEn}
			</h2>
		</div>

		<div
			class="doc-content text-justify font-sans text-sm leading-relaxed opacity-90 mix-blend-multiply"
		>
			{@render children()}
		</div>

		<div
			class="mt-8 grid grid-cols-2 items-end gap-6 border-t border-gray-800 pt-6 opacity-90 mix-blend-multiply"
		>
			<div class="text-left text-xs text-gray-800">
				{#if citation}
					<div class="leading-snug font-medium">{citation}</div>
				{/if}
			</div>

			<div class="text-right text-xs">
				{#if authorName || authorTitle}
					<div class="font-bold tracking-wide uppercase">{authorName}</div>
					<div class="mt-0.5 text-gray-800">{authorTitle}</div>
				{/if}
			</div>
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
