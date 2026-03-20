<script lang="ts">
	import Video from './Video.svelte';
	import searchSrc from '$lib/assets/search.mp4?url';
	import statesSrc from '$lib/assets/states.mp4?url';
	import indexSrc from '$lib/assets/index.mp4?url';
	import archiveSrc from '$lib/assets/archive.mp4?url';
	import shareSrc from '$lib/assets/share.mp4?url';
	import layoutsSrc from '$lib/assets/layouts.mp4?url';

	const media = [searchSrc, statesSrc, indexSrc, archiveSrc, shareSrc, layoutsSrc];

	const steps = [
		{
			heading: 'Search by keyword',
			body: "Type any word into the search box to filter the archive. Searches across topics, chart types, states, years, chart titles and any other metadata. Try searching for 'literacy' or 'dependency' to see how the same subject was treated across different states and census years."
		},
		{
			heading: 'Filter by state',
			body: "Click any state on the India map to show only the visualizations from that state's Portrait of Population booklet. The map reflects the administrative divisions as they stood in 1972, so some state names and boundaries differ from today's. Click the same state again to clear the filter."
		},
		{
			heading: 'Browse by theme',
			body: 'There is an index that organizes every visualization by chart type, topic, time period, and geography. Clicking a tag filters the archive to that category. The number beside each entry shows how many figures carry that tag.'
		},
		{
			heading: 'Go beyond the figure',
			body: 'Click any image to open it in full. The detail view shows the figure title, the state and census year it comes from, and all the tags attached to it. A direct link takes you to the original census document on the Internet Archive, where you can read the surrounding pages and full context.'
		},
		{
			heading: 'Bookmark and share',
			body: 'Every search term, selected state, and active tag can be shared using the Share button. A URL to the explorer is copied to your clipboard so you can save or share that exact view. The link will reopen the explorer with the same filters in place, which also makes it useful for linking to a specific figure or topic.'
		},
		{
			heading: 'Switch between views',
			body: 'The archive offers two arrangements of the same images. The similarity view clusters figures together based on their visual features, placing charts that look alike near each other. The states view arranges the same figures as a loose map of India, grouping each visualization near the state it came from.'
		}
	];
</script>

<div class="w-full">
	{#each steps as step, i}
		{@const src = media[i]}
		<div
			class="border-t border-foreground/10 py-10 first:border-t-0 first:pt-0 last:border-b-0 last:pb-0 {i ===
			steps.length - 1
				? 'border-b'
				: ''}"
		>
			<div class="flex flex-col items-start gap-6 md:flex-row md:items-center">
				<!-- Media column -->
				<div class="w-full shrink-0 md:w-[52%]">
					<Video {src} />
				</div>

				<!-- Text column -->
				<div class="w-full md:w-[45%]">
					<h3 class="mb-3 font-heading text-lg font-bold tracking-tight text-foreground">
						{step.heading}
					</h3>
					<p class="font-sans text-sm leading-relaxed text-balance text-foreground/70">
						{step.body}
					</p>
				</div>
			</div>
		</div>
	{/each}
</div>
