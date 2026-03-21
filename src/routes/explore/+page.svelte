<script lang="ts">
	import Explorer from '$lib/components/Explorer.svelte';
	import ComicPanel from '$lib/components/ComicPanel.svelte';
	import ArrowRight from '@lucide/svelte/icons/arrow-right';
	import comic1Src from '$lib/assets/comic-1.png';
	import DonateCTA from '$lib/components/DonateCTA.svelte';
	import Footer from '$lib/components/Footer.svelte';
	import Button from '$lib/components/ui/button/button.svelte';
	import logoSrc from '$lib/assets/log.png';
</script>

<svelte:head>
	<title>Explore — Portraits of Population</title>
</svelte:head>

<main id="main-content" class="relative px-4 py-8 pb-8 md:px-8">
	<a href="https://diagramchasing.fun" class="logo-corner"><img src={logoSrc} alt="Diagram Chasing" class="mix-blend-darken h-full w-auto" /></a>
	<Explorer standalone />

	<div class="story-teaser mt-32!">
		<div class="story-fade">
			<!-- Mobile: two comics side-by-side above the text -->
			<div class="mobile-comics" aria-hidden="true" style="--content-width: 100%">
				<ComicPanel src={comic1Src} rotation={-2} />
				<ComicPanel src={comic1Src} rotation={2.5} />
			</div>

			<div class="story-layout">
				<!-- Left flanking comics -->
				<div class="side-col" aria-hidden="true" style="--content-width: 100%">
					<ComicPanel src={comic1Src} rotation={-2} />
					<ComicPanel src={comic1Src} rotation={1.5} />
				</div>

				<!-- Story text -->
				<div class="story-text">
					<p>
						The Indian government’s digital census library houses nearly 8,000 documents. Unless you
						are deeply interested in the subject, these records are precisely what you would expect
						from Indian bureaucracy. They consist of dry appendixes, endless tables, and granular
						reports devoid of any narrative element.
					</p>
					<p>
						Officials themselves acknowledged this reality, noting that while the census is a "mine
						of information," it remains a "distant, uninteresting, even intimidating, corpus" for
						the common reader.
					</p>
				</div>

				<!-- Right flanking comics -->
				<div class="side-col side-col--right" aria-hidden="true" style="--content-width: 100%">
					<ComicPanel src={comic1Src} rotation={2.5} />
					<ComicPanel src={comic1Src} rotation={-1.2} />
				</div>
			</div>
		</div>

		<div class="story-hook">
			<p class="hook-question font-bold">
				What made these booklets different from other documents in the Census?
			</p>
			<Button href="/" variant="outline" size="lg" class="bg-white">
				Read the Story
				<ArrowRight class="size-3.5" />
			</Button>
		</div>
	</div>
</main>

<div class="space-y-8 pb-20">
	<DonateCTA />
	<Footer />
</div>

<style>
	.story-teaser {
		max-width: 1000px;
		margin: 2rem auto 0;
		padding-inline: 1rem;
	}

	.story-fade {
		padding-bottom: 5rem;
		mask-image: linear-gradient(to bottom, transparent 0%, black 18%, black 50%, transparent 100%);
		-webkit-mask-image: linear-gradient(
			to bottom,
			transparent 0%,
			black 18%,
			black 50%,
			transparent 100%
		);
	}

	.story-layout {
		display: grid;
		grid-template-columns: 220px minmax(0, 1fr) 220px;
		gap: 1.25rem;
		align-items: start;
	}

	.side-col {
		display: flex;
		flex-direction: column;
		gap: 1.5rem;
	}

	.side-col--right {
		margin-top: 4rem;
	}

	.story-text p {
		font-family: var(--font-sans);
		font-size: 1.05rem;
		line-height: 1.8;
		margin-bottom: 1.5rem;
		text-wrap: pretty;
		padding-inline: 0.5rem;
	}

	.story-hook {
		position: relative;
		margin-top: -8.5rem;
		margin-bottom: 3rem;
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 1.25rem;
		text-align: center;
		z-index: 10;
	}

	.hook-question {
		margin: 0;
		max-width: 50ch;
		font-family: var(--font-sans);
		font-size: 0.875rem;
	}

	.logo-corner {
		display: none;
	}

	@media (min-width: 641px) {
		.logo-corner {
			display: block;
			position: absolute;
			top: 1.5rem;
			left: 1.5rem;
			height: 4rem;
			width: auto;
		}
	}

	/* Mobile: hide side cols, show top comic row instead */
	.mobile-comics {
		display: none;
	}

	@media (max-width: 640px) {
		.story-layout {
			display: block;
		}

		.side-col {
			display: none;
		}

		.mobile-comics {
			display: grid;
			grid-template-columns: 1fr 1fr;
			gap: 0.25rem;
			margin-bottom: 1.5rem;
			margin-top: -5rem;
		}

		.story-hook {
			margin-top: -3.5rem;
		}
	}
</style>
