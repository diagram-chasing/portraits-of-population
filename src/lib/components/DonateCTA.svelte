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
	<div class="paper-stack w-full">
		<div class="paper-card opacity-50"></div>
		<div class="paper-card opacity-50"></div>
		<div
			class="paper-texture relative flex w-full flex-col items-center space-y-3 px-8 py-10 text-center font-serif text-gray-900 shadow-md"
		>
			<img
				src={logoSrc}
				alt="Diagram Chasing"
				class=" h-30 w-auto opacity-80 mix-blend-multiply grayscale dark:mix-blend-normal"
				draggable="false"
			/>

			<p class=" font-heading text-lg font-bold uppercase">
				A <a href="https://diagramchasing.fun" class="methodology-link">Diagram Chasing</a> Production
			</p>

			<p
				class=" font-sans text-sm leading-relaxed text-foreground mix-blend-multiply dark:text-muted-foreground dark:mix-blend-normal"
			>
				This project is independently produced and reader-supported. If you enjoyed it, please
				consider sending a tip to support us in creating more such work.
			</p>

			<Button
				href="https://diagramchasing.fun/support"
				variant="default"
				class="text-md rounded-none border-gray-800 bg-foreground px-8 py-5 font-sans tracking-wide  text-background uppercase outline-offset-4 outline-foreground transition-colors hover:bg-foreground hover:text-[#f4f1ea] hover:outline dark:border-foreground/40 dark:text-foreground dark:hover:bg-foreground dark:hover:text-background"
			>
				₹ Support us
			</Button>
		</div>
	</div>
</figure>

<style>
	.paper-texture {
		background-color: #f4f1ea;
		background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)' opacity='0.06'/%3E%3C/svg%3E");
	}
	:global(.dark) .paper-texture {
		background-color: transparent;
		background-image: none;
	}
</style>
