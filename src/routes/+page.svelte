<script>
	import Footer from '$lib/components/Footer.svelte';
	import dcLogoSrc from '$lib/assets/dc-logo.png';
	// @ts-ignore — mdsvex .md imports aren't resolved by TypeScript; Vite handles them at build time
	import Content from './content.md';
	import { story } from '$lib/story.config';

	// Group contributors by role for the byline
	/** @type {Record<string, typeof story.contributors>} */
	const byRole = {};
	for (const c of story.contributors) {
		if (!byRole[c.role]) byRole[c.role] = [];
		byRole[c.role].push(c);
	}
</script>

<a href="https://diagramchasing.fun" class="mx-auto mt-10 mb-8 block w-fit">
	<img
		src={dcLogoSrc}
		alt="Diagram Chasing"
		class="h-16 w-auto border border-foreground bg-white px-2 py-1 shadow"
	/>
</a>

<header class="content-width mb-10 text-center">
	<h1 class="font-heading text-4xl font-normal leading-tight tracking-tight">
		{story.shareTitle}
	</h1>
	<p class="mt-4 text-sm text-muted-foreground">
		{#each Object.entries(byRole) as [role, people], i}
			{#if i > 0} &middot; {/if}
			{role} by
			{#each people as person, j}
				{#if j > 0}{j === people.length - 1 ? ' and ' : ', '}{/if}
				<a href={person.link} class="font-medium underline underline-offset-2">{person.name}</a>
			{/each}
		{/each}
	</p>
</header>

<main id="main-content">
	<Content />
	<Footer />
</main>
