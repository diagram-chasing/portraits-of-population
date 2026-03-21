<script lang="ts">
	let { src, alt, caption }: { src: string; alt: string; caption?: string } = $props();
</script>

<figure>
	<img {src} {alt} />
	{#if caption}<figcaption>{caption}</figcaption>{/if}
</figure>

<style>
	figure {
		margin-block: 2rem;
	}

	img {
		display: block;
		max-width: 100%;
		height: auto;
	}

	figcaption {
		margin-top: 0.5rem;
		font-size: 0.875rem;
		line-height: 1.5;
		color: var(--muted-foreground);
		text-align: center;
	}
</style>
