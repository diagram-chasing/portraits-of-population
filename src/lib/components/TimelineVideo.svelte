<script lang="ts">
	import Play from '@lucide/svelte/icons/play';
	import Pause from '@lucide/svelte/icons/pause';
	import { Slider } from 'bits-ui';
	import { Button } from '$lib/components/ui/button/index.js';
	import { cn } from '$lib/utils.js';
	import videoSrc from '$lib/assets/chavan.mp4';
	import filmstrip from '$lib/assets/images/filmstrip.jpg';

	interface Props {
		class?: string;
	}

	let { class: className }: Props = $props();

	let videoEl: HTMLVideoElement | null = $state(null);
	let paused = $state(true);
	let sliderValue = $state(0);
	let playbackRate = $state(1);
	let isDragging = $state(false);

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
		// Only seek when the user is dragging — bits-ui fires this on programmatic
		// bind:value updates too, so without this guard every ontimeupdate triggers
		// a redundant seek that disrupts playback.
		if (isDragging && videoEl) videoEl.currentTime = v;
	}

	function seekTo(t: number) {
		sliderValue = t;
		if (videoEl) videoEl.currentTime = t;
	}

	const keyframes: { page: number; t: number }[] = [{ page: 270, t: 3.5 }];
	const metaDuration: number = 36.1;

	$effect(() => {
		if (videoEl) videoEl.playbackRate = playbackRate;
	});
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
			ontimeupdate={() => {
				// Only let the video update the slider if the user ISN'T actively dragging it
				if (!isDragging && videoEl) {
					sliderValue = videoEl.currentTime;
				}
			}}
			src={videoSrc}
			playsinline
			autoplay
			loop
			muted
			preload="auto"
			class="paper-shadow block max-h-[40vh] w-auto max-w-full"
		></video>

		<Button
			variant="secondary"
			size="icon"
			class="absolute top-3 right-3 border-2 border-border bg-chart-1 text-white shadow-2xl backdrop-blur-sm"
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
			class="absolute top-3 left-3 min-w-[2.25rem] border-2 border-border bg-chart-1 text-[0.7rem] font-semibold tracking-wide text-white shadow-2xl backdrop-blur-sm"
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
				max={metaDuration}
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
					Graphic here
				</Button>
			</div>
		{/each}
	</div>
</figure>

<style>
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
