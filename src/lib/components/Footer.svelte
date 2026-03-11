<script>
	import rssFeedData from '$lib/data/rss-feed.json';

	const loading = false;
	const error = rssFeedData.error || null;
	const feedItems = rssFeedData.error
		? []
		: rssFeedData.items.map((item) => ({
				...item,
				pubDate: new Date(item.pubDate)
			}));
</script>

<footer class="px-4 pt-10 md:px-0">
	<div class="mx-auto max-w-[600px]">
		<h2 class="mb-8 font-heading text-lg font-normal tracking-tight text-foreground">
			More from Diagram Chasing
		</h2>

		{#if loading}
			<p class="font-sans text-sm text-muted-foreground">Loading latest posts…</p>
		{:else if error}
			<p class="font-sans text-sm text-muted-foreground">
				Unable to load latest posts —
				<a
					href="https://diagramchasing.fun"
					target="_blank"
					rel="noopener noreferrer"
					class="text-foreground underline underline-offset-[3px]">visit Diagram Chasing →</a
				>
			</p>
		{:else if feedItems.length > 0}
			<div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
				{#each feedItems as item}
					<a
						href={item.link}
						target="_blank"
						rel="noopener noreferrer"
						class="feed-card flex flex-col text-foreground no-underline transition-[box-shadow,transform] duration-150 hover:shadow-md"
					>
						{#if item.image}
							<div class="h-40 w-full flex-shrink-0 overflow-hidden">
								<img
									src={item.image}
									alt={item.title}
									loading="lazy"
									class="h-full w-full object-cover mix-blend-multiply"
								/>
							</div>
						{/if}
						<div class="flex flex-1 flex-col gap-1.5 p-3">
							<h3 class="m-0 font-heading text-lg leading-snug font-bold text-foreground">
								{item.title}
							</h3>
							<p
								class="m-0 flex-1 font-sans text-[0.8rem] leading-relaxed text-pretty text-muted-foreground"
							>
								{item.description}
							</p>
							<time class="mt-1 font-sans text-[0.7rem] text-muted-foreground opacity-75">
								{item.pubDate.toLocaleDateString('en-US', {
									year: 'numeric',
									month: 'short',
									day: 'numeric'
								})}
							</time>
						</div>
					</a>
				{/each}
			</div>
		{:else}
			<p class="font-sans text-sm text-muted-foreground">
				No recent posts —
				<a
					href="https://diagramchasing.fun"
					target="_blank"
					rel="noopener noreferrer"
					class="text-foreground underline underline-offset-[3px]">visit Diagram Chasing →</a
				>
			</p>
		{/if}
	</div>
</footer>

<style>
	/* Tailwind can't express the warm parchment card background */
	.feed-card {
		background: #f4f1ea;
		border: 1px solid color-mix(in oklch, var(--foreground) 25%, transparent);
		box-shadow:
			0 0.9px 4px rgba(0, 0, 0, 0.08),
			0 0px 2px rgba(0, 0, 0, 0.07);
	}
</style>
