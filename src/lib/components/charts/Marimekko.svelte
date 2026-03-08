<script lang="ts">
	import rawMetadata from '$lib/assets/figures/metadata.csv';
	import { Plot, Rect, Text, stackMosaicX } from 'svelteplot';
	import { groups, rollups } from 'd3';

	const data = rollups(
		rawMetadata.filter((d) => d.remove !== 'true' && d.folder_id.match(/_(\d{4})_/)),
		(v) => v.length,
		(d) => d.folder_id.match(/_(\d{4})_/)![1],
		(d) => d.category
	).flatMap(([year, cats]) => cats.map(([category, count]) => ({ year, category, count })));

	const stacked = $derived(
		stackMosaicX(
			{ data, x: 'year', y: 'category', value: 'count' },
			{ x: { percent: true }, y: { percent: true } }
		)
	);
</script>

<div class="mx-auto max-w-2xl">
	<Plot
		frame
		height={800}
		x={{ percent: true, label: false }}
		y={{ percent: true, label: false }}
		marginTop={15}
		marginRight={15}
	>
		<Rect {...stacked} inset={0.5} opacity={0.5} fill="category" />
		<Text {...stacked} fontSize={9} text={(d) => `${d.category}\n${d.count}`} />
		<!-- horizontal labels: census year -->
		<Text
			data={groups(stacked.data, (d) => d.year).map(([text, g]) => ({
				text,
				x: g[0][stacked.x]
			}))}
			x="x"
			text="text"
			lineAnchor="bottom"
			fontSize={10}
			dy={-5}
			frameAnchor="top"
		/>
		<!-- vertical labels: category -->
		<Text
			data={groups(stacked.data, (d) => d.category).map(([text, g]) => ({
				text,
				y: g.at(-1)[stacked.y]
			}))}
			y="y"
			text="text"
			lineAnchor="bottom"
			textAnchor="middle"
			fontSize={10}
			rotate={90}
			dx={5}
			frameAnchor="right"
		/>
	</Plot>
</div>
