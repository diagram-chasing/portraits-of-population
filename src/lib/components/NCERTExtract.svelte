<script lang="ts">
	import { cn } from '$lib/utils.js';
	import emblemSrc from '$lib/assets/images/ncert.png';

	interface Props {
		class?: string;
	}

	let { class: className }: Props = $props();
</script>

<div class={cn('mx-auto px-6 md:px-0 mt-3 mb-8 max-w-sm', className)}>
	<figure class="paper-stack relative mx-auto">
		<div class="paper-card opacity-50"></div>
		<div class="paper-card opacity-50"></div>

		<div class="paper-texture paper-shadow relative flex py-2">
			<!-- Ring-binder gutter: no background so holes show through to paper texture -->
			<div
				class="flex w-[20px] shrink-0 flex-col items-center justify-evenly border-r border-black/10 py-4"
				aria-hidden="true"
			>
				<div class="ring-hole size-[8px] rounded-full"></div>
				<div class="ring-hole size-[8px] rounded-full"></div>
				<div class="ring-hole size-[8px] rounded-full"></div>
			</div>

			<!-- Page content -->
			<div class="flex flex-1 flex-col px-3.5 pt-3.5 pb-3 text-gray-900">
				<div class="mb-2.5 flex items-center gap-2.5 border-b border-gray-800 pb-2.5">
					<img
						src={emblemSrc}
						alt="NCERT emblem"
						class="h-auto w-7 shrink-0 opacity-85 mix-blend-multiply grayscale"
					/>
					<div
						class="flex flex-col
				 gap-2"
					>
						<span
							class="font-heading text-sm leading-tight font-bold text-balance text-gray-900 uppercase"
						>
							Objectives of Population Education
						</span>
						<span class="font-sans text-sm leading-snug text-gray-800 italic">
							Lower Secondary Level (13–15 yrs)
						</span>
					</div>
				</div>

				<div class="flex-1 font-sans text-sm leading-relaxed opacity-90 mix-blend-multiply">
					<p class="mb-2 font-semibold">Skills, Abilities and Attitudes:</p>
					<p class="mb-1.5">
						(13) to develop an <mark
							>ability to interpret simple line-graphs, bar-graphs or pictograms etc.</mark
						> showing distribution of population, its growth etc.
					</p>
					<p class="mb-1.5">
						(14) to develop an <mark
							>ability to present data relating to population growth in a tabular, diagrammatic,
							pictorial and symbolic form.</mark
						>
					</p>
					<p class="mb-0">
						(15) to develop an ability to state facts and express his views on problems related to
						population growth.
					</p>
				</div>

				<div
					class="mt-2.5 flex items-baseline justify-between gap-4 border-t border-gray-800 pt-2.5 font-sans text-xs opacity-90 mix-blend-multiply"
				>
					<span class="leading-snug font-medium text-gray-800">Population Education, pp. 14</span>
					<span class="font-heading font-bold tracking-wide text-gray-800 uppercase">NCERT</span>
				</div>
			</div>
		</div>
	</figure>
	<p
		class="mx-auto mt-4 max-w-xs text-center font-sans text-xs leading-snug text-balance text-muted-foreground"
	>
		Snippet of recommendations from <em>Population Education</em>, NCERT, 1969
	</p>
</div>

<style>
	/* Paper texture — SVG data URL must stay in CSS */
	.paper-texture {
		background-color: #f4f1ea;
		background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)' opacity='0.06'/%3E%3C/svg%3E");
	}

	/* Transparent hole — rim + inset shadow give punch-through depth */
	.ring-hole {
		box-shadow:
			0 0 0 1px rgba(0, 0, 0, 0.18),
			inset 0 1.5px 3px rgba(0, 0, 0, 0.3),
			inset 0 -0.5px 0 rgba(255, 255, 255, 0.35);
	}

	mark {
		background-color: transparent;
		background-image: linear-gradient(
			to right,
			color-mix(in srgb, var(--color-chart-3), transparent 40%),
			color-mix(in srgb, var(--color-chart-3), transparent 40%)
		);
		background-repeat: no-repeat;
		background-size: 100% 100%;
		padding: 0;
	}
</style>
