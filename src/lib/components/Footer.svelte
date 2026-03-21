<script lang="ts">
	import rawFeed from '$lib/data/rss-feed.json';
	import RssIcon from '@lucide/svelte/icons/rss';
	import logoSrc from '$lib/assets/dc-logo.png';

	interface FeedItem {
		title: string;
		link: string;
		description: string;
		pubDate: string;
		image: string;
	}

	const rssFeedData = rawFeed as { lastUpdated: string; error: string | null; items: FeedItem[] };

	const currentYear = new Date().getFullYear();

	const links = [
		{ name: 'Authors', href: 'https://diagramchasing.fun/authors' },
		{ name: 'Support', href: 'https://diagramchasing.fun/support' },
		{ name: 'RSS', href: 'https://diagramchasing.fun/rss.xml', icon: true },
		{ name: 'GitHub', href: 'https://github.com/diagram-chasing', external: true }
	];

	const loading = false;
	const error = rssFeedData.error || null;
	const feedItems = rssFeedData.error
		? []
		: rssFeedData.items.map((item) => ({
				...item,
				pubDate: new Date(item.pubDate)
			}));
</script>

<footer class="px-4 pb-10 md:px-0">
	<div class="mx-auto max-w-[600px]">
		<h2 class="mb-8 text-center font-heading text-lg font-normal tracking-tight text-foreground">
			~ More from Us ~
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

	<div class="mx-auto mt-12 max-w-[600px] pt-8 pb-10">
		<div class="flex flex-col items-center gap-6 md:flex-row md:justify-between">
			<div class="flex items-center gap-3">
				<svg
					viewBox="0 0 136 136"
					xmlns="http://www.w3.org/2000/svg"
					xmlns:xlink="http://www.w3.org/1999/xlink"
					class="h-auto w-12 shrink-0 md:w-14"
				>
					<circle cx="68" cy="68" r="65" fill="none" stroke="#000000" stroke-width="4" />
					<circle cx="68" cy="68" r="65" fill="none" stroke="rgb(0,26,98,0.4)" stroke-width="4" />
					<circle cx="68" cy="68" r="48" fill="none" stroke="#000000" stroke-width="1" />
					<circle cx="68" cy="68" r="46" fill="none" stroke="#000000" stroke-width="1" />
					<defs>
						<path id="text-path" d="M68 128A60 60 0 1 0 68 8a60 60 0 0 0 0 120" fill="none" />
						<clipPath id="circle-clip">
							<circle cx="68" cy="68" r="46" />
						</clipPath>
					</defs>
					<image
						href={logoSrc}
						x="22"
						y="22"
						width="92"
						height="92"
						clip-path="url(#circle-clip)"
					/>
					<text>
						<textPath
							xlink:href="#text-path"
							font-family="'Atkinson Hyperlegible', sans-serif"
							font-size="10"
							font-weight="600"
							fill="#000000"
							letter-spacing="4"
							startOffset="50%"
							text-anchor="middle"
						>
							• THE DIAGRAM CHASERS OF BLR • EST 2024
						</textPath>
					</text>
				</svg>
				<h3 class="font-heading text-lg font-bold text-foreground">Diagram Chasing</h3>
			</div>

			<nav class="flex flex-wrap gap-4">
				{#each links as link}
					<a
						href={link.href}
						{...link.external ? { target: '_blank', rel: 'noopener noreferrer' } : {}}
						class="flex items-center gap-1 font-sans text-sm text-muted-foreground underline underline-offset-4 transition-colors hover:text-foreground"
					>
						{#if link.icon}
							<RssIcon size={14} />
						{/if}
						{link.name}
					</a>
				{/each}
			</nav>
		</div>

		<p class="mt-6 pt-6 text-center font-sans text-xs text-muted-foreground">
			© {currentYear} Diagram Chasing. All rights reserved.
		</p>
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
