<script>
	import Footer from '$lib/components/Footer.svelte';
	import Button from '$lib/components/ui/button/button.svelte';
	import Content from './content.md';
	import { ArrowDown } from '@lucide/svelte';
	import { MediaQuery } from 'svelte/reactivity';
	import { onMount } from 'svelte';

	let scrollY = $state(0);
	let pageHeight = $state(1); // Default to 1 to prevent division by zero before mount

	const isMobile = new MediaQuery('max-width: 767px');

	onMount(() => {
		// Calculate height once on mount
		const updateHeight = () => {
			pageHeight = document.documentElement.scrollHeight;
		};

		updateHeight();

		// Only recalculate when the window resizes, NOT when it scrolls
		window.addEventListener('resize', updateHeight);
		return () => window.removeEventListener('resize', updateHeight);
	});

	const pillVisible = $derived.by(() => {
		if (pageHeight <= 1) return false;
		const pct = scrollY / pageHeight;
		// On mobile, visible between 2% and 12% scroll depth
		return isMobile.current ? pct > 0.02 && pct < 0.2 : pct < 0.1;
	});

	function skipToExplorer() {
		document.getElementById('explorer')?.scrollIntoView({ behavior: 'smooth' });
	}
</script>

<svelte:window bind:scrollY />

<Content />

<Footer />

<Button
	variant="outline"
	onclick={skipToExplorer}
	class="pill fixed bottom-6 left-1/2 z-40 cursor-pointer bg-foreground py-5 font-sans text-sm tracking-wider text-background shadow-md backdrop-blur-sm md:right-6 md:left-auto md:translate-x-0
    {pillVisible ? 'pill--visible' : 'pill--hidden'}"
	aria-label="Skip to explorer"
>
	Skip to archive <ArrowDown class="ml-1 inline size-5" />
</Button>

<style>
	:global(.pill) {
		/* Add will-change to hardware accelerate the transition */
		will-change: transform, opacity;
		transition:
			transform 700ms
				linear(
					0,
					0.009 0.9%,
					0.038 1.9%,
					0.152 4%,
					0.304 6%,
					0.763 11.4%,
					0.988 14.7%,
					1.069 16.3%,
					1.13 17.9%,
					1.173 19.5%,
					1.199 21.2%,
					1.208 23.3%,
					1.193 25.7%,
					1.16 28.1%,
					1.055 34.1%,
					1.01 37.1%,
					0.976 40.5%,
					0.959 43.9%,
					0.96 48.7%,
					0.997 59.8%,
					1.008 66.2%,
					1
				),
			opacity 200ms ease;
	}

	:global(.pill--visible) {
		transform: translateX(-50%) translateY(0);
		opacity: 1;
		pointer-events: auto;
	}

	:global(.pill--hidden) {
		transform: translateX(-50%) translateY(80px);
		opacity: 0;
		pointer-events: none;
	}

	@media (min-width: 768px) {
		:global(.pill--visible) {
			transform: translateY(0);
		}
		:global(.pill--hidden) {
			transform: translateY(80px);
		}
	}
</style>
