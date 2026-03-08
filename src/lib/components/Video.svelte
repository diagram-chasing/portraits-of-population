<script lang="ts">
	import { Play, Pause } from '@lucide/svelte';
	import { Slider } from 'bits-ui';
	import { Button } from '$lib/components/ui/button/index.js';
	import videoSrc from '$lib/assets/images/pdf-animation-web.mp4';
	import filmstrip from '$lib/assets/images/filmstrip.jpg';
	import meta from '$lib/assets/images/filmstrip.json';

	let videoEl: HTMLVideoElement | null = $state(null);
	let paused = $state(true);
	let duration = $state(0);
	let sliderValue = $state(0);
	let playbackRate = $state(1);

	const speeds = [1, 1.5, 2];

	function toggle(e: MouseEvent) {
		e.stopPropagation();
		if (!videoEl) return;
		paused ? videoEl.play() : videoEl.pause();
	}

	function cycleSpeed(e: MouseEvent) {
		e.stopPropagation();
		if (!videoEl) return;
		const nextIndex = (speeds.indexOf(playbackRate) + 1) % speeds.length;
		playbackRate = speeds[nextIndex];
		videoEl.playbackRate = playbackRate;
	}

	function onValueChange(v: number) {
		if (!videoEl) return;
		videoEl.currentTime = v;
	}

	function seekTo(t: number) {
		if (!videoEl) return;
		videoEl.currentTime = t;
		sliderValue = t;
	}

	const keyframes: { page: number; t: number }[] = meta.keyframes;
	const metaDuration: number = meta.duration;
</script>

<figure class="video-player content-width mx-auto">
	<div class="video-wrap" role="none" onclick={toggle}>
		<div class="card1"></div>
		<div class="card2"></div>
		<!-- svelte-ignore a11y_media_has_caption -->
		<video
			bind:this={videoEl}
			bind:paused
			bind:duration
			ontimeupdate={() => {
				sliderValue = videoEl?.currentTime ?? 0;
			}}
			src={videoSrc}
			playsinline
			preload="metadata"
		></video>

		<Button
			variant="secondary"
			size="icon"
			class="play-btn"
			onclick={toggle}
			aria-label={paused ? 'Play' : 'Pause'}
		>
			{#if paused}
				<Play size={18} strokeWidth={1.5} />
			{:else}
				<Pause size={18} strokeWidth={1.5} />
			{/if}
		</Button>

		<Button
			variant="secondary"
			size="icon"
			class="speed-btn"
			onclick={cycleSpeed}
			aria-label="Playback speed: {playbackRate}x"
		>
			{playbackRate}x
		</Button>
	</div>

	<div class="filmstrip-wrap mt-8">
		<img src={filmstrip} alt="Video timeline" draggable="false" />
		<div class="slider-overlay">
			<Slider.Root
				type="single"
				bind:value={sliderValue}
				{onValueChange}
				min={0}
				max={duration || 1}
				step={0.1}
				class="filmstrip-slider"
			>
				{#snippet children({ thumbItems })}
					<span class="slider-track">
						<Slider.Range class="slider-range" />
					</span>
					{#each thumbItems as { index } (index)}
						<Slider.Thumb {index} class="slider-thumb" />
					{/each}
				{/snippet}
			</Slider.Root>
		</div>
	</div>

	<div class="annotations" aria-label="Keyframe navigation">
		{#each keyframes as { page, t } (page)}
			<div class="annotation" style="left: {(t / metaDuration) * 100}%">
				<div class="annotation-tick" aria-hidden="true"></div>
				<Button variant="ghost" size="sm" class="annotation-btn" onclick={() => seekTo(t)}>
					graphic
				</Button>
			</div>
		{/each}
	</div>
</figure>

<style>
	.video-player {
		margin: 0 auto;
	}

	.video-wrap {
		position: relative;
		width: fit-content;
		margin-inline: auto;
		line-height: 0;
		cursor: pointer;
	}
	.card1,
	.card2 {
		background: #f4f1ea;

		box-shadow:
			0 0.9px 4px rgba(0, 0, 0, 0.12),
			0 2.1px 9.5px rgba(0, 0, 0, 0.12),
			inset 0 0 0 -1px rgba(0, 0, 0, 0.16);
		width: 100%;
		height: 100%;
	}

	.card1 {
		transform: rotate(-4deg) translateX(-8px);
		position: absolute;
		z-index: -1;
	}

	.card2 {
		transform: rotate(4deg) translateX(-2px);

		position: absolute;
		z-index: -1;
	}

	video {
		display: block;
		max-height: 45vh;
		width: auto;
		max-width: 100%;

		box-shadow:
			0 0.9px 4px rgba(0, 0, 0, 0.12),
			0 2.1px 9.5px rgba(0, 0, 0, 0.12),
			inset 0 0 0 -1px rgba(0, 0, 0, 0.16);
	}

	:global(.play-btn) {
		position: absolute !important;
		top: 0.5rem;
		right: 0.5rem;
		background: oklch(0 0 0 / 0.4) !important;
		color: white !important;
		backdrop-filter: blur(4px);
	}

	:global(.play-btn:hover) {
		background: oklch(0 0 0 / 0.6) !important;
	}

	:global(.speed-btn) {
		position: absolute !important;
		top: 0.5rem;
		left: 0.5rem;
		background: oklch(0 0 0 / 0.4) !important;
		color: white !important;
		backdrop-filter: blur(4px);
		font-size: 0.7rem !important;
		font-weight: 600 !important;
		letter-spacing: 0.03em;
		min-width: 2.25rem;
	}

	:global(.speed-btn:hover) {
		background: oklch(0 0 0 / 0.6) !important;
	}

	/* ── Filmstrip ───────────────────────────────────────────────── */

	.filmstrip-wrap {
		position: relative;
		border-top: 1px solid currentColor;
		line-height: 0;
	}

	.filmstrip-wrap img {
		display: block;
		width: 100%;
		height: auto;
		user-select: none;
		opacity: 0.85;
	}

	.slider-overlay {
		position: absolute;
		inset: 0;
		display: flex;
		align-items: center;
	}

	:global(.filmstrip-slider) {
		width: 100%;
		height: 100%;
	}

	:global(.slider-track) {
		position: relative;
		display: block;
		width: 100%;
		height: 100%;
		background: transparent;
		overflow: hidden;
	}

	:global(.slider-range) {
		position: absolute;
		height: 100%;
		background: var(--chart-1);
		opacity: 0.2;
	}

	:global(.slider-thumb) {
		display: block;
		width: 2px;
		height: 100%;
		border-radius: 0;
		border: none;
		background: var(--chart-1);
		box-shadow: none;
		cursor: ew-resize;

		&:focus-visible {
			outline: none;
			box-shadow: none;
		}
	}

	/* ── Annotations ─────────────────────────────────────────────── */

	.annotations {
		position: relative;
		border-top: 1px solid currentColor;
		height: 2.25rem;
	}

	.annotation {
		position: absolute;
		top: 0;
		transform: translateX(-50%);
		display: flex;
		flex-direction: column;
		align-items: center;
	}

	.annotation-tick {
		width: 1px;
		height: 9px;
		background: var(--chart-1);
		margin-top: 1px;
	}

	:global(.annotation-btn) {
		height: auto !important;
		padding: 0.1rem 0.3rem !important;
		font-family: var(--font-sans) !important;
		font-size: 0.6rem !important;
		letter-spacing: 0.05em !important;
		white-space: nowrap;
		background-color: white;
		border: 0.5px var(--color-foreground) solid;
	}
</style>
