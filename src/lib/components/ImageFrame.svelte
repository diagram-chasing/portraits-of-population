<script lang="ts">
	import { cn } from '$lib/utils.js';

	interface Props {
		src: string;
		alt: string;
		caption?: string;
		bordered?: boolean;
		stack?: boolean;
		class?: string;
	}

	let { src, alt, caption, bordered = false, stack = true, class: className }: Props = $props();
	$inspect(src);
</script>

<figure class={cn('m-0', className)}>
	{#if stack}
		<div class="paper-stack w-fit leading-none">
			<div class="paper-card"></div>
			<div class="paper-card"></div>
			<img
				{src}
				{alt}
				class="paper-shadow block h-auto w-full {bordered ? 'border border-foreground' : ''}"
			/>
		</div>
	{:else}
		<img
			{src}
			{alt}
			class="block h-auto w-full {bordered ? 'border border-foreground' : ''}"
		/>
	{/if}
	{#if caption}
		<figcaption
			class="mx-auto mt-6 max-w-[250px] text-center font-sans text-xs leading-snug font-medium text-balance text-muted-foreground"
		>
			{@html caption}
		</figcaption>
	{/if}
</figure>
