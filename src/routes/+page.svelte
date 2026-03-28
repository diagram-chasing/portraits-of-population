<script>
	import Footer from '$lib/components/Footer.svelte';
	import logoSrc from '$lib/assets/log.png';
	import man1Src from '$lib/assets/man-1.webp';
	import man2Src from '$lib/assets/man-2.webp';
	import Content from './content.md';
	import ArrowDown from '@lucide/svelte/icons/arrow-down';
	import { onMount } from 'svelte';
	import carouselData from '$lib/assets/atlas/carousel.json';
	import carouselImageUrl from '$lib/assets/atlas/carousel.webp?url';

	const THUMB_SIZE = 100;
	const GAP = 12;
	const STEP = THUMB_SIZE + GAP;
	const AW = carouselData.meta.size.w;
	const AH = carouselData.meta.size.h;

	const COUNT = Object.keys(carouselData.frames).length;
	const INITIAL_OFFSET = THUMB_SIZE / 2;
	const WRAP_BUFFER = 6;

	// Atlas is rendered at 2× (200px wide sprites) for retina; display at 1× (100px CSS)
	const ATLAS_SCALE = AW / (THUMB_SIZE * COUNT);

	// Use 90th-percentile height (in display px) so one tall outlier doesn't inflate the container
	const _heights = Object.values(carouselData.frames)
		.map((f) => f.frame.h / ATLAS_SCALE)
		.sort((a, b) => a - b);
	const CAROUSEL_H = _heights[Math.floor(_heights.length * 0.9)];

	/** @type {{ bx: number; by: number; h: number }[]} */
	let sprites = $state([]);
	let track = $derived([...sprites, ...sprites.slice(0, WRAP_BUFFER)]);

	let index = $state(0);
	let transitioning = $state(false);

	let archiveBtnHidden = $state(false);

	onMount(() => {
		sprites = [...Object.keys(carouselData.frames)]
			.sort(() => Math.random() - 0.5)
			.map((key) => {
				const { frame } =
					carouselData.frames[/** @type {keyof typeof carouselData.frames} */ (key)];
				return { bx: frame.x, by: frame.y, h: frame.h };
			});

		const explorer = document.getElementById('explorer');
		if (explorer) {
			const observer = new IntersectionObserver(
				([entry]) => {
					archiveBtnHidden = entry.isIntersecting || entry.boundingClientRect.top <= 0;
				},
				{ threshold: 0.05 }
			);
			observer.observe(explorer);
		}

		const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
		if (prefersReducedMotion.matches) return;

		/** @type {ReturnType<typeof setInterval> | undefined} */
		let interval;

		function startInterval() {
			interval = setInterval(() => {
				index++;
				transitioning = true;
			}, 1500);
		}

		function handleVisibility() {
			if (document.hidden) {
				// Pause while tab is hidden so the index doesn't accumulate
				clearInterval(interval);
			} else {
				// Snap cleanly back to start, then resume
				transitioning = false;
				index = 0;
				startInterval();
			}
		}

		document.addEventListener('visibilitychange', handleVisibility);
		startInterval();

		return () => {
			clearInterval(interval);
			document.removeEventListener('visibilitychange', handleVisibility);
		};
	});

	function handleTransitionEnd() {
		if (index >= COUNT) {
			transitioning = false;
			index = 0;
		}
	}

	function skipToExplorer() {
		document.getElementById('explorer')?.scrollIntoView({ behavior: 'smooth' });
	}
</script>

<section
	class="hero flex flex-col items-center justify-center px-4 pt-8 pb-4 md:px-8"
	aria-labelledby="page-title"
>
	<a role="button" href="https://diagramchasing.fun"
		><img
			src={logoSrc}
			alt="Diagram Chasing"
			class="mx-auto mb-8 h-15 w-auto border border-foreground bg-white px-2 py-1 shadow"
		/></a
	>

	<div class="paper-stack">
		<img
			src={man1Src}
			class="pointer-events-none absolute right-[78%] bottom-2 w-[72px] origin-bottom -rotate-15 select-none sm:right-[105%] sm:bottom-0 sm:rotate-0 md:w-[70px]"
			alt=""
			aria-hidden="true"
		/>
		<img
			src={man2Src}
			class="pointer-events-none absolute bottom-2 left-[88%] w-[55px] origin-bottom-left rotate-12 select-none sm:bottom-0 sm:left-[105%] sm:rotate-0 md:w-[50px]"
			alt=""
			aria-hidden="true"
		/>
		<div class="paper-card opacity-50"></div>
		<div class="paper-card opacity-50"></div>

		<div class="doc-cover relative w-[min(300px,88vw)] px-6 py-8 md:w-[28rem] md:px-10 md:py-12">
			<div class="inner-frame" aria-hidden="true"></div>

			<header class="my-6 text-center">
				<h1 id="page-title" class="contents">
					<span
						class="m-0 block font-heading-rough text-4xl leading-none tracking-tight text-foreground uppercase md:text-5xl"
					>
						Portraits
					</span>
					<div class="title-rule mx-6 -my-0.5 flex items-center gap-2.5">
						<span class="font-sans text-xl tracking-[0.15em] text-foreground/90 italic"> of </span>
					</div>
					<span
						class="m-0 block font-heading-rough text-4xl leading-none tracking-tight text-foreground uppercase md:text-5xl"
					>
						Population
					</span>
				</h1>
			</header>

			<div class="carousel-mask my-6" aria-hidden="true" style:height="{CAROUSEL_H}px">
				<div
					class={['carousel-track', transitioning && 'carousel-animated']}
					style:transform="translateX(-{INITIAL_OFFSET + index * STEP}px)"
					ontransitionend={handleTransitionEnd}
				>
					{#each track as s}
						<div
							class="thumb-sprite"
							style:background-image="url({carouselImageUrl})"
							style:background-position="-{s.bx / ATLAS_SCALE}px -{s.by / ATLAS_SCALE}px"
							style:background-size="{AW / ATLAS_SCALE}px {AH / ATLAS_SCALE}px"
							style:height="{s.h / ATLAS_SCALE}px"
						></div>
					{/each}
				</div>
			</div>

			<p
				class="m-0 text-center font-serif text-sm leading-relaxed text-balance text-foreground/90 sm:text-base"
			>
				An archive of 700 hand-drawn charts and graphics from India's census, and why they were made
			</p>
		</div>
	</div>
</section>

<p class="m-0 my-8 text-center font-sans text-sm md:my-8">
	By <a href="https://diagramchasing.fun/authors/aman" target="_blank" rel="noopener noreferrer" class="font-medium underline decoration-accent-foreground/40 underline-offset-3"
		>Aman Bhargava</a
	>
	and
	<a href="https://diagramchasing.fun/authors/vivek" target="_blank" rel="noopener noreferrer" class="font-medium underline decoration-accent-foreground/40 underline-offset-3"
		>Vivek Matthew</a
	>
	<br /> Illustrations by
	<a href="https://diagramchasing.fun/authors/aditi" target="_blank" rel="noopener noreferrer" class="font-medium underline decoration-accent-foreground/40 underline-offset-3"
		>Aditi Ankush</a
	>
</p>

<main id="main-content">
	<Content />
	<Footer />
</main>

<button
	onclick={skipToExplorer}
	class={[
		'archive-btn-desktop fixed right-10 bottom-3 z-40 hidden cursor-pointer items-center gap-2 bg-foreground px-5 py-3 font-sans text-sm tracking-wider text-background shadow-md md:flex',
		archiveBtnHidden && 'btn--hidden'
	]}
	aria-label="Go to archive"
>
	Go to archive <ArrowDown class="size-4" />
</button>

<button
	onclick={skipToExplorer}
	class={[
		'archive-btn-mobile fixed right-5 bottom-0 z-40 flex cursor-pointer items-center gap-1.5 bg-foreground py-2.5 pr-4 pl-3 font-sans text-xs tracking-wider text-background shadow-md md:hidden',
		archiveBtnHidden && 'btn--hidden'
	]}
	aria-label="Go to archive"
>
	<ArrowDown class="size-3.5" />
	Archive
</button>

<style>
	.doc-cover {
		background-color: #f4f1ea;
		background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)' opacity='0.06'/%3E%3C/svg%3E");
	}

	.inner-frame {
		position: absolute;
		inset: 8px;
		border: 2px solid var(--foreground);
		opacity: 0.95;
		pointer-events: none;
	}

	.carousel-mask {
		overflow: hidden;
		margin-inline: -8.5px;
		/* height set via inline style from AH (strip's max frame height) */
	}

	@media (min-width: 768px) {
		.carousel-mask {
			margin-inline: -20.5px;
		}
	}

	.carousel-track {
		display: flex;
		align-items: center;
		height: 100%;
		gap: 12px;
		will-change: transform;
	}

	.carousel-animated {
		transition: transform 700ms cubic-bezier(0.22, 1, 0.36, 1);
	}

	.thumb-sprite {
		width: 100px;
		flex-shrink: 0;
		background-repeat: no-repeat;
		mix-blend-mode: multiply;
		border: 1px solid var(--foreground);
		box-shadow: 0 1px 3px rgba(0, 0, 0, 0.12);
	}

	:global(.dark) .thumb-sprite {
		mix-blend-mode: normal;
	}

	.archive-btn-desktop,
	.archive-btn-mobile {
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
		transition:
			opacity 160ms cubic-bezier(0.4, 0, 1, 1),
			transform 160ms cubic-bezier(0.4, 0, 1, 1) !important;
	}
</style>
