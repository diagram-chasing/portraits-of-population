<script>
	import Footer from '$lib/components/Footer.svelte';
	import logoSrc from '$lib/assets/log.png';
	import Content from './content.md';
	import { ArrowDown } from '@lucide/svelte';
	import { MediaQuery } from 'svelte/reactivity';
	import { onMount } from 'svelte';

	let scrollY = $state(0);
	let pageHeight = $state(1);

	const isMobile = new MediaQuery('max-width: 767px');

	onMount(() => {
		const updateHeight = () => {
			pageHeight = document.documentElement.scrollHeight;
		};

		updateHeight();

		window.addEventListener('resize', updateHeight);
		return () => window.removeEventListener('resize', updateHeight);
	});

	const pillVisible = $derived.by(() => {
		if (pageHeight <= 1) return false;
		const pct = scrollY / pageHeight;
		return isMobile.current ? pct > 0.02 && pct < 0.2 : pct < 0.1;
	});

	function skipToExplorer() {
		document.getElementById('explorer')?.scrollIntoView({ behavior: 'smooth' });
	}
</script>

<svelte:window bind:scrollY />

<section
	class="hero relative flex flex-col items-center justify-center overflow-hidden px-4 py-24 pb-4 md:px-8"
	aria-labelledby="page-title"
>
	<a href="https://diagramchasing.fun"><img src={logoSrc} alt="Diagram Chasing" class="mx-auto mb-8 h-24 w-auto mix-blend-darken" /></a>
	<div class="relative">
		<div
			class="scooped-card relative flex w-[min(340px,88vw)] flex-col items-center justify-center gap-2 px-8 py-20 md:w-auto md:px-28 md:py-16"
		>
			<header class="mx-auto my-4 text-center">
				<p
					class="m-0 font-heading-rough text-5xl leading-none tracking-tight text-foreground uppercase md:text-6xl"
				>
					Portraits
				</p>
				<div class="title-rule mx-6 -my-0.5 flex items-center gap-2.5">
					<span class="font-sans text-xl tracking-[0.15em] text-foreground/90 italic"> of </span>
				</div>
				<p
					class="m-0 font-heading-rough text-5xl leading-none tracking-tight text-foreground uppercase md:text-6xl"
				>
					Population
				</p>
			</header>

			<p
				class="m-0 max-w-[220px] text-center font-serif text-sm leading-relaxed text-pretty text-foreground italic sm:max-w-xs sm:text-base md:max-w-md"
			>
				An archive of nearly 700 unique, hand-drawn charts from a brief experiment in state
				messaging
			</p>
		</div>
	</div>
</section>

<p class="m-0 my-8 text-center font-sans text-sm md:my-10">
	By <a
		href="#"
		class="font-medium underline decoration-accent-foreground/40 underline-offset-3 transition-colors hover:text-foreground hover:decoration-accent-foreground"
		>Aman Bhargava</a
	>
	and
	<a
		href="#"
		class="font-medium underline decoration-accent-foreground/40 underline-offset-3 transition-colors hover:text-foreground hover:decoration-accent-foreground"
		>Vivek Matthew</a
	>
	<br /> Illustrations by
	<a
		href="#"
		class="font-medium underline decoration-accent-foreground/40 underline-offset-3 transition-colors hover:text-foreground hover:decoration-accent-foreground"
		>Aditi Ankush</a
	>
</p>

<main>
	<Content />
	<Footer />
</main>

<button
	onclick={skipToExplorer}
	class="pill fixed bottom-6 left-1/2 z-40 cursor-pointer bg-foreground px-6 py-3.5 font-sans text-sm tracking-wider text-background shadow-md backdrop-blur-sm md:right-6 md:left-auto md:translate-x-0
    {pillVisible ? 'pill--visible' : 'pill--hidden'}"
	aria-label="Skip to explorer"
>
	Skip to archive <ArrowDown class="ml-1 inline size-5" />
</button>

<style>
	.scooped-card {
		--scoop-radius: 24px;
		--border-width: 4px;
		--border-color: var(--foreground);
		--bg-color: var(--color-white);
		--border-stop: calc(var(--scoop-radius) + var(--border-width));
		--scoop-gradient:
			transparent var(--scoop-radius), var(--border-color) calc(var(--scoop-radius) + 0.5px),
			var(--border-color) var(--border-stop), var(--bg-color) calc(var(--border-stop) + 0.5px);

		background-image:
			/* straight edges */
			linear-gradient(to bottom, var(--border-color), var(--border-color)),
			linear-gradient(to left, var(--border-color), var(--border-color)),
			linear-gradient(to top, var(--border-color), var(--border-color)),
			linear-gradient(to right, var(--border-color), var(--border-color)),
			/* scooped corners */ radial-gradient(circle at 0 0, var(--scoop-gradient)),
			radial-gradient(circle at 100% 0, var(--scoop-gradient)),
			radial-gradient(circle at 100% 100%, var(--scoop-gradient)),
			radial-gradient(circle at 0 100%, var(--scoop-gradient)),
			/* center fill */ linear-gradient(var(--bg-color), var(--bg-color)),
			linear-gradient(var(--bg-color), var(--bg-color));

		background-position:
			top center,
			right center,
			bottom center,
			left center,
			top left,
			top right,
			bottom right,
			bottom left,
			top center,
			left center;

		background-size:
			calc(100% - (var(--scoop-radius) + 1px) * 2) var(--border-width),
			var(--border-width) calc(100% - (var(--scoop-radius) + 1px) * 2),
			calc(100% - (var(--scoop-radius) + 1px) * 2) var(--border-width),
			var(--border-width) calc(100% - (var(--scoop-radius) + 1px) * 2),
			var(--border-stop) var(--border-stop),
			var(--border-stop) var(--border-stop),
			var(--border-stop) var(--border-stop),
			var(--border-stop) var(--border-stop),
			calc(100% - var(--border-stop) * 2) 100%,
			100% calc(100% - var(--border-stop) * 2);

		background-repeat: no-repeat;
	}

	.scooped-card::after {
		content: '';
		position: absolute;
		inset: 10px;
		pointer-events: none;
		z-index: 10;

		--inner-scoop-radius: 20px;
		--inner-border-width: 2px;
		--inner-border-stop: calc(var(--inner-scoop-radius) + var(--inner-border-width));

		--inner-line-gap: calc(var(--inner-scoop-radius) + 0.5px);
		--inner-corner-size: calc(var(--inner-border-stop) + 12px);

		--inner-scoop-gradient:
			transparent var(--inner-scoop-radius),
			var(--foreground) calc(var(--inner-scoop-radius) + 0.5px),
			var(--foreground) var(--inner-border-stop), transparent calc(var(--inner-border-stop) + 0.5px);

		opacity: 0.9;

		background-image:
			linear-gradient(to bottom, var(--foreground), var(--foreground)),
			linear-gradient(to left, var(--foreground), var(--foreground)),
			linear-gradient(to top, var(--foreground), var(--foreground)),
			linear-gradient(to right, var(--foreground), var(--foreground)),
			radial-gradient(circle at 0 0, var(--inner-scoop-gradient)),
			radial-gradient(circle at 100% 0, var(--inner-scoop-gradient)),
			radial-gradient(circle at 100% 100%, var(--inner-scoop-gradient)),
			radial-gradient(circle at 0 100%, var(--inner-scoop-gradient));

		background-position:
			top center,
			right center,
			bottom center,
			left center,
			top left,
			top right,
			bottom right,
			bottom left;

		background-size:
			calc(100% - var(--inner-line-gap) * 2) var(--inner-border-width),
			var(--inner-border-width) calc(100% - var(--inner-line-gap) * 2),
			calc(100% - var(--inner-line-gap) * 2) var(--inner-border-width),
			var(--inner-border-width) calc(100% - var(--inner-line-gap) * 2),
			var(--inner-corner-size) var(--inner-corner-size),
			var(--inner-corner-size) var(--inner-corner-size),
			var(--inner-corner-size) var(--inner-corner-size),
			var(--inner-corner-size) var(--inner-corner-size);

		background-repeat: no-repeat;
	}

	:global(.pill) {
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
