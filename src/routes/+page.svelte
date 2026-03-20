<script>
	import Footer from '$lib/components/Footer.svelte';
	import logoSrc from '$lib/assets/log.png';
	import Content from './content.md';
	import AtlasBanner from '$lib/components/AtlasBanner.svelte';
	import { ArrowDown } from '@lucide/svelte';
	import { onMount } from 'svelte';

	// hidden = explorer is visible OR we've already scrolled past it
	let archiveBtnHidden = $state(false);

	onMount(() => {
		const explorer = document.getElementById('explorer');
		if (!explorer) return;

		const observer = new IntersectionObserver(
			([entry]) => {
				// Hide when intersecting (at archive) or top < 0 (scrolled past it)
				archiveBtnHidden = entry.isIntersecting || entry.boundingClientRect.top <= 0;
			},
			{ threshold: 0.05 }
		);

		observer.observe(explorer);
		return () => observer.disconnect();
	});

	function skipToExplorer() {
		document.getElementById('explorer')?.scrollIntoView({ behavior: 'smooth' });
	}
</script>

<section
	class="hero relative flex flex-col items-center justify-center overflow-hidden px-4 pt-8 pb-4 md:px-8"
	aria-labelledby="page-title"
>
	<a role="button" href="https://diagramchasing.fun"
		><img
			src={logoSrc}
			alt="Diagram Chasing"
			class="mx-auto mb-8 h-18 w-auto border border-foreground bg-white px-2 py-1 shadow"
		/></a
	>
	<div class="relative">
		<!-- Visual shell only — no content inside so strip can overlay it -->
		<div
			class="scooped-card w-[min(340px,88vw)] px-8 py-20 md:w-auto md:px-28 md:py-16"
			aria-hidden="true"
		>
			<!-- spacer so the card keeps its visual size -->
			<div class="pointer-events-none select-none opacity-0" aria-hidden="true">
				<div class="my-4">
					<span class="block text-5xl leading-none md:text-6xl">Portraits</span>
					<span class="block text-xl"> of </span>
					<span class="block text-5xl leading-none md:text-6xl">Population</span>
				</div>
				<p class="max-w-[220px] text-sm sm:max-w-xs sm:text-base md:max-w-md">
					An archive of 700 hand-drawn charts from India's census, and why they were made
				</p>
			</div>
		</div>

		<!-- Strip overlays the card shell -->
		<AtlasBanner />

		<!-- Soft blob above the strip, below the text -->
		<div class="card-halo" aria-hidden="true"></div>

		<!-- Text content above everything -->
		<div
			class="pointer-events-none absolute inset-0 flex flex-col items-center justify-center gap-2 px-8 md:px-28"
		>
			<header class="mx-auto my-4 text-center">
				<h1 id="page-title" class="contents">
					<span
						class="m-0 block font-heading-rough text-5xl leading-none tracking-tight text-foreground uppercase md:text-6xl"
					>
						Portraits
					</span>
					<div class="title-rule mx-6 -my-0.5 flex items-center gap-2.5">
						<span class="font-sans text-xl tracking-[0.15em] text-foreground/90 italic"> of </span>
					</div>
					<span
						class="m-0 block font-heading-rough text-5xl leading-none tracking-tight text-foreground uppercase md:text-6xl"
					>
						Population
					</span>
				</h1>
			</header>

			<p
				class="m-0 max-w-[220px] text-center font-serif text-sm leading-relaxed text-balance text-foreground sm:max-w-xs sm:text-base md:max-w-md"
			>
				An archive of 700 hand-drawn charts from India's census, and why they were made
			</p>
		</div>
	</div>
</section>

<p class="m-0 my-8 text-center font-sans text-sm md:my-8">
	By <span class="font-medium underline decoration-accent-foreground/40 underline-offset-3"
		>Aman Bhargava</span
	>
	and
	<span class="font-medium underline decoration-accent-foreground/40 underline-offset-3"
		>Vivek Matthew</span
	>
	<br /> Illustrations by
	<span class="font-medium underline decoration-accent-foreground/40 underline-offset-3"
		>Aditi Ankush</span
	>
</p>

<main id="main-content">
	<Content />
	<Footer />
</main>

<!-- Desktop: always-visible pill, bottom-right -->
<button
	onclick={skipToExplorer}
	class="archive-btn-desktop fixed right-10 bottom-3 z-40 hidden cursor-pointer items-center gap-2 bg-foreground px-5 py-3 font-sans text-sm tracking-wider text-background shadow-md md:flex"
	class:btn--hidden={archiveBtnHidden}
	aria-label="Go to archive"
>
	Go to archive <ArrowDown class="size-4" />
</button>

<!-- Mobile: compact FAB, bottom-right -->
<button
	onclick={skipToExplorer}
	class="archive-btn-mobile fixed right-5 bottom-0 z-40 flex cursor-pointer items-center gap-1.5 bg-foreground py-2.5 pr-4 pl-3 font-sans text-xs tracking-wider text-background shadow-md md:hidden"
	class:btn--hidden={archiveBtnHidden}
	aria-label="Go to archive"
>
	<ArrowDown class="size-3.5" />
	Archive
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

	.card-halo {
		position: absolute;
		inset: -20px;
		pointer-events: none;
		background: radial-gradient(
			ellipse 62% 68% at 50% 50%,
			rgba(255, 255, 255, 0.88) 0%,
			rgba(255, 255, 255, 0.95) 42%,
			transparent 70%
		);
	}

	.archive-btn-desktop,
	.archive-btn-mobile {
		/* ease-out: element decelerates into place (entrance) */
		transition:
			opacity 220ms cubic-bezier(0, 0, 0.2, 1),
			transform 220ms cubic-bezier(0, 0, 0.2, 1);
	}

	.archive-btn-desktop:hover,
	.archive-btn-mobile:hover {
		opacity: 0.75;
	}

	.archive-btn-desktop:active,
	.archive-btn-mobile:active {
		transform: scale(0.96);
		opacity: 0.6;
		transition-duration: 80ms;
	}

	.btn--hidden {
		opacity: 0 !important;
		transform: translateY(100%);
		pointer-events: none;
		/* ease-in: element accelerates out (exit) */
		transition:
			opacity 160ms cubic-bezier(0.4, 0, 1, 1),
			transform 160ms cubic-bezier(0.4, 0, 1, 1) !important;
	}
</style>
