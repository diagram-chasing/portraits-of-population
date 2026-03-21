<script lang="ts">
	import { cn } from '$lib/utils.js';
	import Button from '$lib/components/ui/button/button.svelte';
	import logoSrc from '$lib/assets/logo.png';

	interface Props {
		class?: string;
	}

	let { class: className }: Props = $props();
</script>

<figure class={cn('mx-auto flex max-w-2xl justify-center', className)}>
	<div class="w-full border border-border bg-card p-8 text-center">
		<img
			src={logoSrc}
			alt="Diagram Chasing"
			class="mx-auto mb-4 h-24 w-auto opacity-80 grayscale dark:invert"
			draggable="false"
		/>

		<p class="font-heading text-base font-bold uppercase tracking-wide">
			A <a href="https://diagramchasing.fun" class="link">Diagram Chasing</a> Production
		</p>

		<p class="mx-auto mt-2 max-w-md text-sm leading-relaxed text-muted-foreground">
			This project is independently produced and reader-supported. If you enjoyed it, please
			consider sending a tip to support us in creating more such work.
		</p>

		<Button
			variant="default"
			class="mt-4 rounded-sm px-8 py-5 text-sm uppercase tracking-wide"
		>
			₹ Support us
		</Button>
	</div>
</figure>
