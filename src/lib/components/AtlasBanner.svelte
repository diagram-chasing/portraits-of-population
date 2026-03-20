<script lang="ts">
	import atlasData from '$lib/assets/atlas/thumbnails.json';
	import atlasImageUrl from '$lib/assets/atlas/thumbnails.webp?url';

	const COUNT = 50;
	const DISPLAY = 155; // px per thumb
	const SCALE = DISPLAY / 128;
	const AW = atlasData.meta.size.w * SCALE;
	const AH = atlasData.meta.size.h * SCALE;

	const allKeys = Object.keys(atlasData.frames);
	const picks = [...allKeys].sort(() => Math.random() - 0.5).slice(0, COUNT);

	const sprites = picks.map((key) => {
		const { frame } = atlasData.frames[key as keyof typeof atlasData.frames];
		return {
			bx: frame.x * SCALE,
			by: frame.y * SCALE
		};
	});

	const track = [...sprites, ...sprites];
</script>

<div class="strip" aria-hidden="true">
	<div class="track">
		{#each track as s, i (i)}
			<div
				class="sprite"
				style:background-image="url({atlasImageUrl})"
				style:background-position="-{s.bx}px -{s.by}px"
				style:background-size="{AW}px {AH}px"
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
		width: 155px;
		height: 155px;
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
