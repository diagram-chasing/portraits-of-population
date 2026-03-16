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
	seoDescription="An archive of nearly 700 hand-drawn charts and maps from India's 1971 and 1981 Census Portrait of Population series."
	shareTitle="Portraits of Population"
	shareDescription="An archive of nearly 700 unique, hand-drawn charts from a brief experiment in Indian state messaging."
	shareImgPath="https://diagramchasing.fun/2026/portraits-of-population/sharecard.jpg"
	shareImgAlt="A grid of hand-drawn charts from the Indian Census Portrait of Population series"
	publishTime="2026-03-01T00:00:00.000Z"
/>

<div class="page-wrapper">
	{@render children()}
</div>
<aside class="-mt-20 mb-8 text-center font-heading-rough text-background">
	© {new Date().getFullYear()} Diagram Chasing
</aside>
