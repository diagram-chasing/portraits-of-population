<script lang="ts">
	import Explorer from '$lib/components/Explorer.svelte';
	import ArrowRight from '@lucide/svelte/icons/arrow-right';
	import DonateCTA from '$lib/components/DonateCTA.svelte';
	import Footer from '$lib/components/Footer.svelte';
	import logoSrc from '$lib/assets/log.png';
</script>

<svelte:head>
	<title>Explore — Portraits of Population</title>
</svelte:head>

<main id="main-content" class="relative px-4 py-8 pb-8 md:px-8">
	<a href="https://diagramchasing.fun" class="logo-corner"><img src={logoSrc} alt="Diagram Chasing" class="mix-blend-darken h-full w-auto" /></a>
	<Explorer standalone />

	<div class="story-teaser">
		<div class="paper-stack mx-auto w-fit">
			<div class="paper-card"></div>
			<div class="paper-card"></div>
			<a href="/" class="story-cover doc-cover block no-underline">
				<div class="inner-frame" aria-hidden="true"></div>
				<p class="cover-eyebrow">What's all this about?</p>
				<h2 class="cover-title">
					<span>Portraits</span>
					<div class="title-rule mx-6 -my-0.5 flex items-center gap-2.5">
						<span class="font-sans text-xl tracking-[0.15em] text-foreground/90 italic"> of </span>
					</div>
					<span>Population</span>
				</h2>
				<p class="cover-body">
					Why did the Indian government bother turning dry census data into these illustrated booklets
					for the common reader?
				</p>
				<span class="cover-cta">
					Read the Story <ArrowRight class="inline size-3.5 align-middle" />
				</span>
			</a>
		</div>
	</div>
</main>

<div class="space-y-8 pb-20">
	<DonateCTA />
	<Footer />
</div>

<style>
	.story-teaser {
		margin: 5rem auto 3rem;
		padding-inline: 1rem;
		text-align: center;
	}

	.doc-cover {
		background-color: #f4f1ea;
		background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)' opacity='0.06'/%3E%3C/svg%3E");
	}

	.story-cover {
		position: relative;
		width: min(300px, 88vw);
		padding: 2rem 1.75rem 1.75rem;
		color: var(--foreground);
		transition: transform 0.15s ease;
	}

	.story-cover:hover {
		transform: translateY(-2px);
	}

	.inner-frame {
		position: absolute;
		inset: 8px;
		border: 2px solid var(--foreground);
		opacity: 0.95;
		pointer-events: none;
	}

	.cover-eyebrow {
		margin: 0 0 0.75rem;
		font-family: var(--font-heading);
		font-size: 0.65rem;
		text-transform: uppercase;
		opacity: 0.7;
	}

	.cover-title {
		margin: 0 0 1rem;
		font-family: var(--font-heading-rough);
		font-size: 2.25rem;
		line-height: 1;
		letter-spacing: -0.02em;
		text-transform: uppercase;
	}

	.title-rule::before,
	.title-rule::after {
		content: '';
		flex: 1;
		height: 1px;
		background: var(--foreground);
		opacity: 0.95;
	}

	.cover-body {
		margin: 0 0 1.25rem;
		font-family: var(--font-sans);
		font-size: 0.8rem;
		line-height: 1.65;
		text-wrap: pretty;
		opacity: 0.8;
	}

	.cover-cta {
		font-family: var(--font-sans);
		font-size: 0.7rem;
		letter-spacing: 0.12em;
		text-transform: uppercase;
		font-weight: 600;
		border-bottom: 1px solid currentColor;
		padding-bottom: 1px;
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
</style>
