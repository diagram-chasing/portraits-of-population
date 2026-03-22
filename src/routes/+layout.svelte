<script lang="ts">
	import './layout.css';
	import favicon from '$lib/assets/favicon.svg';
	import SEO from '$lib/components/SEO.svelte';

	let { children } = $props();
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
</svelte:head>

<SEO
	canonicalUrl="https://diagramchasing.fun/2026/portraits-of-population/"
	seoTitle="Portraits of Population — Diagram Chasing"
	seoDescription="An archive of 700 hand-drawn charts and graphics from India's census, and why they were made"
	shareTitle="Portraits of Population"
	shareDescription="An archive of 700 hand-drawn charts and graphics from India's census, and why they were made"
	shareImgPath="https://diagramchasing.fun/2026/portraits-of-population/sharecard.jpg"
	shareImgAlt="A grid of hand-drawn charts from the Indian Census Portrait of Population series"
	publishTime="2026-03-28T00:00:00.000Z"
/>

<div class="page-wrapper">
	{@render children()}
</div>
