<script lang="ts">
	import './layout.css';
	import './story.css';
	import '$lib/chart/chart.css';
	import favicon from '$lib/assets/favicon.svg';
	import SEO from '$lib/components/SEO.svelte';
	import ChartThemeProvider from '$lib/components/ChartThemeProvider.svelte';
	import { story } from '$lib/story.config';

	let { children } = $props();
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
</svelte:head>

<SEO
	canonicalUrl={story.canonicalUrl}
	seoTitle={story.seoTitle}
	seoDescription={story.seoDescription}
	shareTitle={story.shareTitle}
	shareDescription={story.shareDescription}
	shareImgPath={story.shareImgPath}
	shareImgAlt={story.shareImgAlt}
	publishTime={story.publishTime}
	updateTime={story.updateTime}
	contributors={story.contributors}
	keywords={story.keywords}
/>

<ChartThemeProvider>
	<div class="page-wrapper">
		{@render children()}
	</div>
</ChartThemeProvider>
