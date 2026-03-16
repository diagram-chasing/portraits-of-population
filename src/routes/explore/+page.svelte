<script lang="ts">
	import Explorer from '$lib/components/Explorer.svelte';
	import { ArrowLeft } from '@lucide/svelte';
</script>

<svelte:head>
	<title>Explore — Portraits of Population</title>
</svelte:head>

<main class="px-4 py-8 pb-8 md:px-8">
	<Explorer standalone={true} />

	<div class="mx-auto mt-20 max-w-2xl">
		<div class="paper-stack">
			<div class="paper-card opacity-55" style="--c1-r: -2deg; --c1-tx: -5px;"></div>
			<div class="paper-card opacity-55" style="--c2-r: 1.5deg; --c2-tx: 3px;"></div>
			<div class="cta-paper relative flex flex-col items-center gap-5 px-10 py-14 text-center">
				<p class="m-0 max-w-sm font-sans text-sm leading-relaxed text-foreground/70">
					What are these graphics, where did they come from and what makes them special? All this
					and more in our story.
				</p>

				<a
					href="/"
					class="mt-1 inline-flex items-center gap-2 border border-foreground px-7 py-3 font-sans text-xs tracking-wide text-foreground uppercase transition-colors hover:bg-foreground hover:text-background"
				>
					<ArrowLeft class="size-3.5" />
					Read the Article
				</a>
			</div>
		</div>
	</div>
</main>

<style>
	.cta-paper {
		background-color: #f4f1ea;
		background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)' opacity='0.06'/%3E%3C/svg%3E");
	}

	:global(.dark) .cta-paper {
		background-color: transparent;
		background-image: none;
	}
</style>
