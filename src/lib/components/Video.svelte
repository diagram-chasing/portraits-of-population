<script lang="ts">
	import { Play, Pause } from '@lucide/svelte';
	import { Button } from '$lib/components/ui/button/index.js';

	interface Props {
		src: string;
		caption?: string;
	}

	let { src, caption }: Props = $props();

	let videoEl = $state<HTMLVideoElement | null>(null);
	let paused = $state(false);

	function toggle() {
		if (!videoEl) return;
		paused ? videoEl.play() : videoEl.pause();
	}
</script>

<figure class="content-width mx-auto my-0">
	<div
		class="paper-shadow relative mx-auto w-fit cursor-pointer leading-none"
		onclick={toggle}
	>
		<video
			bind:this={videoEl}
			bind:paused
			{src}
			playsinline
			preload="metadata"
			loop
			autoplay
			muted
			class="block max-h-[55vh] w-auto max-w-full"
		>
			<track kind="captions" srclang="en" label="English" src="" default />
			<!-- TODO: Add proper .vtt caption file -->
		</video>

		<Button
			variant="secondary"
			size="icon"
			class="play-btn-compact"
			onclick={(e) => {
				e.stopPropagation();
				toggle();
			}}
			aria-label={paused ? 'Play' : 'Pause'}
		>
			{#if paused}
				<Play size={18} strokeWidth={1.5} />
			{:else}
				<Pause size={18} strokeWidth={1.5} />
			{/if}
		</Button>
	</div>

	{#if caption}
		<figcaption class="mt-3 text-center font-sans text-xs text-foreground/50">{caption}</figcaption>
	{/if}
</figure>

<style>
	:global(.play-btn-compact) {
		position: absolute !important;
		top: 90%;
		right: 5%;
		transform: translateX(50%);
		background: oklch(0 0 0 / 0.8) !important;
		color: white !important;
		backdrop-filter: blur(4px);
	}

	:global(.play-btn-compact:hover) {
		background: oklch(0 0 0 / 0.6) !important;
	}
</style>
