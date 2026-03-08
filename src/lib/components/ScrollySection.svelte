<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		/** Index of the currently active scroll step (0-based) */
		activeStep?: number;
		/** Called when a new step enters the trigger zone */
		onStepChange?: (index: number) => void;
		/** The sticky graphic pane — receives activeStep */
		graphic: Snippet<[number]>;
		/** The scroll-text steps */
		children: Snippet;
		/** Whether text should overlay the graphic (true) or sit beside it (false). Default: false */
		overlay?: boolean;
		/** Trigger offset from top as a fraction of viewport height (0–1). Default: 0.5 */
		threshold?: number;
	}

	let {
		activeStep = $bindable(0),
		onStepChange,
		graphic,
		children,
		overlay = false,
		threshold = 0.5
	}: Props = $props();

	let stepsContainer: HTMLElement | null = $state(null);

	// Observe each .scroll-step child
	$effect(() => {
		if (!stepsContainer) return;

		const steps = stepsContainer.querySelectorAll('.scroll-step');
		if (!steps.length) return;

		const rootMargin = `-${Math.round(threshold * 100)}% 0px -${Math.round((1 - threshold) * 100)}% 0px`;

		const observer = new IntersectionObserver(
			(entries) => {
				for (const entry of entries) {
					if (entry.isIntersecting) {
						const idx = Number((entry.target as HTMLElement).dataset.stepIndex);
						if (!Number.isNaN(idx)) {
							activeStep = idx;
							onStepChange?.(idx);
						}
					}
				}
			},
			{ rootMargin }
		);

		steps.forEach((el) => observer.observe(el));
		return () => observer.disconnect();
	});
</script>

<div class="scrolly-section" class:scrolly-overlay={overlay}>
	<!-- Sticky graphic pane -->
	<div class="scrolly-graphic">
		{@render graphic(activeStep)}
	</div>

	<!-- Scrolling text steps -->
	<div class="scrolly-steps" bind:this={stepsContainer}>
		{@render children()}
	</div>
</div>

<style>
	.scrolly-section {
		position: relative;
		display: grid;
		grid-template-columns: 1fr minmax(260px, 420px);
		gap: 0;
	}

	/* Overlay mode: text column overlays the graphic */
	.scrolly-overlay {
		grid-template-columns: 1fr;
	}

	.scrolly-overlay .scrolly-graphic {
		grid-column: 1;
		grid-row: 1;
	}

	.scrolly-overlay .scrolly-steps {
		grid-column: 1;
		grid-row: 1;
		z-index: 2;
	}

	/* Sticky graphic */
	.scrolly-graphic {
		position: sticky;
		top: 0;
		height: 100svh;
		display: flex;
		align-items: center;
		justify-content: center;
		overflow: hidden;
	}

	/* Steps column */
	.scrolly-steps {
		position: relative;
		z-index: 2;
	}

	/* Mobile: stack vertically, graphic not sticky */
	@media (max-width: 767px) {
		.scrolly-section {
			grid-template-columns: 1fr;
		}

		.scrolly-graphic {
			position: sticky;
			height: 50svh;
		}

		.scrolly-steps {
			padding-inline: 1rem;
		}
	}
</style>
