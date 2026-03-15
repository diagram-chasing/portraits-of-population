<script lang="ts">
	import { Play, Pause } from '@lucide/svelte';
	import { Slider } from 'bits-ui';
	import { Button } from '$lib/components/ui/button/index.js';
	import { cn } from '$lib/utils.js';
	import videoSrc from '$lib/assets/images/pdf-animation-web.mp4';
	import filmstrip from '$lib/assets/images/filmstrip.jpg';
	import meta from '$lib/assets/images/filmstrip.json';

	interface Props {
		class?: string;
	}

	let { class: className }: Props = $props();

	let videoEl: HTMLVideoElement | null = $state(null);
	let paused = $state(true);
	let duration = $state(0);
	let sliderValue = $state(0);
	let playbackRate = $state(2);
	let isDragging = $state(false); // New: Tracks when the user is holding the slider

	const speeds = [1, 1.5, 2];

	function toggle(e: MouseEvent) {
		e.stopPropagation();
		if (!videoEl) return;

		// MUST call play() directly in the user click event to pass browser security
		if (videoEl.paused) {
			videoEl.play();
		} else {
			videoEl.pause();
		}
	}

	function cycleSpeed(e: MouseEvent) {
		e.stopPropagation();
		if (!videoEl) return;
		const nextIndex = (speeds.indexOf(playbackRate) + 1) % speeds.length;
		playbackRate = speeds[nextIndex];
		videoEl.playbackRate = playbackRate;
	}

	function onValueChange(v: number) {
		sliderValue = v;
		if (videoEl) videoEl.currentTime = v;
	}

	function seekTo(t: number) {
		sliderValue = t;
		if (videoEl) videoEl.currentTime = t;
	}

	const keyframes: { page: number; t: number }[] = meta.keyframes;
	const metaDuration: number = meta.duration;
</script>

<svelte:window
	onpointerup={() => (isDragging = false)}
	onpointercancel={() => (isDragging = false)}
/>

<figure class={cn('content-width mx-auto my-0', className)}>
	<div class="paper-stack mx-auto w-fit cursor-pointer leading-none" role="none" onclick={toggle}>
		<div class="paper-card"></div>
		<div class="paper-card"></div>

		<video
			bind:this={videoEl}
			onplay={() => (paused = false)}
			onpause={() => (paused = true)}
			ondurationchange={() => (duration = videoEl?.duration || 0)}
			ontimeupdate={() => {
				// Only let the video update the slider if the user ISN'T actively dragging it
				if (!isDragging && videoEl) {
					sliderValue = videoEl.currentTime;
				}
			}}
			src={videoSrc}
			playsinline
			preload="metadata"
			class="paper-shadow block max-h-[45vh] w-auto max-w-full"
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

	<div class="relative mt-8 border-t border-current leading-none">
		<img
			src={filmstrip}
			alt="Video timeline"
			draggable="false"
			class="block h-auto w-full opacity-85 select-none"
		/>

		<div class="absolute inset-0 flex items-center" onpointerdown={() => (isDragging = true)}>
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

	<div class="relative h-9 border-t border-current" aria-label="Keyframe navigation">
		{#each keyframes as { page, t } (page)}
			<div
				class="absolute top-0 flex -translate-x-1/2 flex-col items-center"
				style="left: {(t / metaDuration) * 100}%"
			>
				<div class="mt-px h-[9px] w-px bg-chart-1" aria-hidden="true"></div>
				<Button variant="ghost" size="sm" class="annotation-btn" onclick={() => seekTo(t)}>
					graphic
				</Button>
			</div>
		{/each}
	</div>
</figure>

<style>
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
