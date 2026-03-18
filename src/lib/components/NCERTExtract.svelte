<script lang="ts">
	import { cn } from '$lib/utils.js';
	import emblemSrc from '$lib/assets/images/emblem.svg';

	interface Props {
		class?: string;
	}

	let { class: className }: Props = $props();
</script>

<figure class={cn('mx-auto mt-3 mb-8 flex max-w-xs justify-center', className)}>
	<div class="relative w-full max-w-2xl">
		<!-- Paper depth cards -->
		<div class="paper-card-1 absolute inset-0 opacity-50"></div>
		<div class="paper-card-2 absolute inset-0 opacity-50"></div>

		<!-- Main paper -->
		<div class="paper-texture relative w-full px-5 pt-4 pb-4 font-serif text-gray-900 shadow-md">
			<!-- Header -->
			<div class="mb-3 flex items-center gap-3 border-b border-gray-800 pb-3">
				<img
					src={emblemSrc}
					alt="NCERT emblem"
					class="h-auto w-8 opacity-85 mix-blend-multiply grayscale"
				/>
				<div class="flex w-full flex-col items-center justify-center">
					<span
						class="mt-0.5 font-heading text-sm leading-tight font-semibold text-gray-900 uppercase"
					>
						Objectives of Population Education
					</span>
				</div>
			</div>

			<!-- Extract body with fade masks -->
			<div class="relative overflow-hidden">
				<div class="fade-top pointer-events-none absolute inset-x-0 top-0 z-10 h-7"></div>

				<div class="font-sans text-sm leading-relaxed opacity-90 mix-blend-multiply">
					<p class="mb-0.5 text-center text-sm font-bold text-gray-900">Lower Secondary Level</p>
					<p class="mb-3 text-center text-xs text-gray-600 italic">
						(3 years duration — 13 to 15 years age group)
					</p>

					<!-- Objectives -->
					<p class="my-4 text-center text-xs font-semibold">Skills, Abilities and Attitudes:</p>

					<p class="mb-1.5">
						(13) <mark
							>to develop an ability to interpret simple line-graphs, bar-graphs or pictograms etc.
							showing distribution of population, its growth etc.</mark
						>
					</p>
					<p class="mb-1.5">
						(14) <mark
							>to develop an ability to present data relating to population growth in a tabular,
							diagrammatic, pictorial and symbolic form.</mark
						>
					</p>
					<p class="mb-0">
						(15) to develop an ability to state facts and express his views on problems related to
						population growth.
					</p>
				</div>

				<div class="fade-bottom pointer-events-none absolute inset-x-0 bottom-0 z-10 h-7"></div>
			</div>

			<!-- Footer -->
			<div
				class="mt-4 flex items-start justify-between gap-4 border-t border-gray-800 pt-3 font-sans text-xs opacity-90 mix-blend-multiply"
			>
				<span class="leading-snug font-medium text-gray-800"> Population Education, pp. 14</span>
				<div class="shrink-0 text-right">
					<div class="font-bold tracking-wide text-gray-800 uppercase">NCERT</div>
				</div>
			</div>
		</div>
	</div>
</figure>

<style>
	/* Paper texture — must stay in CSS (SVG data URL) */
	.paper-texture {
		background-color: #f4f1ea;
		background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)' opacity='0.06'/%3E%3C/svg%3E");
	}

	/* Paper depth cards — rotate transforms aren't expressible without arbitrary values */
	.paper-card-1 {
		background-color: #ede8dc;
		transform: translate(4px, 4px) rotate(0.8deg);
	}

	.paper-card-2 {
		background-color: #ede8dc;
		transform: translate(2px, 2px) rotate(-0.4deg);
	}

	/* Mark highlight — matches the scrolly article style */
	mark {
		background-color: transparent;
		background-image: linear-gradient(
			to right,
			color-mix(in srgb, var(--color-chart-3), transparent 40%),
			color-mix(in srgb, var(--color-chart-3), transparent 40%)
		);
		background-repeat: no-repeat;
		background-size: 100% 100%;
	}
</style>
