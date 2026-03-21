<script lang="ts">
	import { onMount } from 'svelte';
	import carouselData from '$lib/assets/atlas/carousel.json';

	const allKeys = Object.keys(carouselData.frames);
	const picks = [...allKeys].sort(() => Math.random() - 0.5).slice(0, 50);

	// Each sprite: background-position + its natural width/height from the manifest
	const sprites = picks.map((key) => {
		const { frame } = carouselData.frames[key as keyof typeof carouselData.frames];
		return {
			bx: frame.x,
			by: frame.y,
			w:  frame.w,
			h:  frame.h,
		};
	});

	// Total strip dimensions (used for background-size)
	const SW = carouselData.meta.size.w;
	const SH = carouselData.meta.size.h;

	const track = [...sprites, ...sprites];

	let carouselImageUrl = $state('');

	onMount(() => {
		import('$lib/assets/atlas/carousel.webp?url').then((m) => {
			carouselImageUrl = m.default;
		});
	});
</script>

<div class="strip" aria-hidden="true">
	<div class="track">
		{#each track as s, i (i)}
			<div
				class="sprite"
				style:background-image="url({carouselImageUrl})"
				style:background-position="-{s.bx}px -{s.by}px"
				style:background-size="{SW}px {SH}px"
				style:width="{s.w}px"
				style:height="{s.h}px"
			></div>
		{/each}
	</div>
</div>

<style>
	.strip {
		/* stretch full viewport width from a centered parent */
		position: absolute;
		top: 50%;
		left: calc(-50vw + 50%);
		width: 100vw;
		transform: translateY(-50%);
		overflow: hidden;
		pointer-events: none;
		opacity: 0.28;
		mix-blend-mode: multiply;
		-webkit-mask-image: linear-gradient(
			to right,
			transparent 0%,
			black 8%,
			black 92%,
			transparent 100%
		);
		mask-image: linear-gradient(to right, transparent 0%, black 8%, black 92%, transparent 100%);
	}

	.track {
		display: flex;
		align-items: center;
		gap: 10px;
		padding: 0 10px;
		width: max-content;
		animation: slide 150s linear infinite;
	}

	.sprite {
		flex-shrink: 0;
		background-repeat: no-repeat;
	}

	@keyframes slide {
		from {
			transform: translateX(0);
		}
		to {
			transform: translateX(-50%);
		}
	}

	@media (prefers-reduced-motion: reduce) {
		.track {
			animation: none;
		}
	}
</style>
