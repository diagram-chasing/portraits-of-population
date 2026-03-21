<script lang="ts">
	import { cn } from '$lib/utils.js';

	interface Props {
		src: string;
		alt: string;
		caption?: string;
		bordered?: boolean;
		stack?: boolean;
		class?: string;
		loading?: 'lazy' | 'eager';
	}

	let { src, alt, caption, bordered = false, stack = true, class: className, loading = 'lazy' }: Props = $props();
</script>

<figure class={cn('m-0', className)}>
	{#if stack}
		<div class="paper-stack w-fit leading-none">
			<div class="paper-card"></div>
			<div class="paper-card"></div>
			<img
				{src}
				{alt}
				{loading}
				decoding="async"
				class="paper-shadow block h-auto w-full {bordered ? 'border border-foreground' : ''}"
			/>
		</div>
	{:else}
		<img {src} {alt} {loading} decoding="async" class="block h-auto w-full {bordered ? 'border border-foreground' : ''}" />
	{/if}
	{#if caption}
		<figcaption
			class="mx-auto mt-6 max-w-[300px] text-center font-sans text-sm leading-snug font-medium text-pretty text-muted-foreground"
		>
			{@html caption}
		</figcaption>
	{/if}
</figure>
