<script lang="ts">
	import './layout.css';
	import favicon from '$lib/assets/favicon.svg';
	import SEO from '$lib/components/SEO.svelte';

	let { children } = $props();
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
</svelte:head>

<SEO
	canonicalUrl="https://diagramchasing.fun/2026/portraits-of-population/"
	seoTitle="Portraits of Population — Diagram Chasing"
	seoDescription="An archive of nearly 700 hand-drawn charts and maps from India's 1971 and 1981 Census Portrait of Population series."
	shareTitle="Portraits of Population"
	shareDescription="An archive of nearly 700 unique, hand-drawn charts from a brief experiment in Indian state messaging."
	shareImgPath="https://diagramchasing.fun/2026/portraits-of-population/sharecard.jpg"
	shareImgAlt="A grid of hand-drawn charts from the Indian Census Portrait of Population series"
	publishTime="2026-03-01T00:00:00.000Z"
/>

<div class="page-wrapper">
	<section
		class="hero relative flex flex-col items-center justify-center overflow-hidden px-4 py-24 pb-4 md:px-8"
		aria-labelledby="page-title"
	>
		<div class="relative">
			<div
				class="scooped-card relative flex w-[min(340px,88vw)] flex-col items-center justify-center gap-2 px-8 py-20 md:w-auto md:px-28 md:py-16"
			>
				<header class="mx-auto my-4 text-center">
					<p
						class="m-0 mb-0.5 font-heading text-[0.7rem] tracking-[0.15em] text-foreground/90 uppercase"
					>
						Diagram Chasing Presents
					</p>
					<p
						class="m-0 pt-4 font-heading-rough text-5xl leading-none tracking-tight text-foreground uppercase md:text-6xl"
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
	<p class="m-0 my-8 text-center font-sans text-sm md:my-20">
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
	<main>{@render children()}</main>
</div>
<aside class="-mt-20 mb-8 text-center font-heading-rough text-background">
	© {new Date().getFullYear()} Diagram Chasing
</aside>

<style>
	.scooped-card {
		--scoop-radius: 24px;
		--border-width: 4px;
		--border-color: var(--foreground);
		--bg-color: var(--background);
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
</style>
