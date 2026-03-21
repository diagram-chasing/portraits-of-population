<script lang="ts">
	import Play from '@lucide/svelte/icons/play';
	import Pause from '@lucide/svelte/icons/pause';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Skeleton } from '$lib/components/ui/skeleton/index.js';
	import { cn } from '$lib/utils';
	interface Props {
		src: string;
		caption?: string;
		class?: string;
	}

	let { src, caption, class: className }: Props = $props();

	let videoEl = $state<HTMLVideoElement | null>(null);
	let paused = $state(false);
	let loading = $state(true);

	function toggle() {
		if (!videoEl) return;
		paused ? videoEl.play() : videoEl.pause();
	}
</script>

<figure class={cn('mx-auto my-0', className)}>
	<div class="paper-shadow relative mx-auto w-fit cursor-pointer leading-none" onclick={toggle}>
		<video
			bind:this={videoEl}
			bind:paused
			{src}
			playsinline
			preload="metadata"
			loop
			autoplay
			muted
			onloadeddata={() => (loading = false)}
			class="block max-h-[55vh] w-auto max-w-full border border-border"
			class:opacity-0={loading}
		>
			<track kind="captions" srclang="en" label="English" src="" default />
			<!-- TODO: Add proper .vtt caption file -->
		</video>
		{#if loading}
			<div class="absolute inset-0">
				<Skeleton class="h-full w-full" />
			</div>
		{/if}

		<Button
			variant="secondary"
			size="icon"
			class="absolute right-3 bottom-3 border-2 border-border bg-chart-1 text-white shadow-2xl backdrop-blur-sm "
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
