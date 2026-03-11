<script lang="ts">
	import { cn } from '$lib/utils.js';
	import Image from './Image.svelte';
	interface Props {
		src: string;
		alt: string;
		caption?: string;
		class?: string;
	}

	let { src, alt, caption, class: className }: Props = $props();
	$inspect(src);
</script>

<figure class={cn('m-0', className)}>
	<div class="paper-stack w-fit leading-none">
		<div class="paper-card"></div>
		<div class="paper-card"></div>
		<Image {src} {alt} class="paper-shadow block h-auto w-full" />
	</div>
	{#if caption}
		<figcaption
			class="mx-auto mt-6 max-w-[200px] text-center font-sans text-xs leading-snug font-medium text-balance text-muted-foreground"
		>
			{@html caption}
		</figcaption>
	{/if}
</figure>
