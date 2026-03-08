<script lang="ts">
	import comparisons from '$lib/data/comparisons.json';
	import emblemSrc from '$lib/assets/images/emblem.svg';

	const figureImages = import.meta.glob('/src/lib/assets/figures/*/images/*.png', {
		query: '?url',
		import: 'default',
		eager: true
	}) as Record<string, string>;

	function getImgUrl(folder_id: string, filename: string): string {
		return figureImages[`/src/lib/assets/figures/${folder_id}/images/${filename}`] ?? '';
	}

	const textCards: Record<string, any> = {
		dependency: {
			type: 'text',
			title: 'DEPENDENCY RATIO',
			body: 'The dependency ratio of a population closely reflects its age distribution. In developing countries, economic development is directly linked to age composition, since every member of society is a consumer, but only some are producers...'
		},
		sexRatio: {
			type: 'text',
			title: 'ARE THE MEN AND WOMEN BALANCED?',
			body: 'In the Indian census the sex ratio is defined as the number of females per 1,000 males. In many of the countries of the world the sex ratio is expressed as the number of males per hundred females. We will be adopting the Indian concept...'
		},
		religion: {
			type: 'text',
			title: 'THE RELIGIONS WE FOLLOW',
			body: 'Ours is a land of many faiths, yet we all live in harmony. Religion, considered a basic cultural characteristic of our population, is recorded in the census in 1971, it appeared as the tenth question on the individual slip. Enumerators were instructed to record those with no religion accordingly, and to not confuse religion with caste...'
		},
		literacy: {
			type: 'text',
			title: 'HOW MANY OF US CAN READ?',
			body: 'A literate is a person who can both read and write with understanding in any language, without necessarily having formal education. Children up to age four were treated as illiterate regardless of ability. Those who could only read or could only sign their name were not considered literate.'
		},
		growth: {
			type: 'text',
			title: 'POPULATION\nGROWTH',
			body: 'The natural increase of a population is the annual difference between the number of births and deaths in a specific area. The rate at which that population expands over a given period is known as the growth rate.'
		}
	};

	function img(folder: string, file: string) {
		return { type: 'img' as const, folder, file };
	}

	// Explicit column assignments — topics clustered at same vertical band
	const columnDefs = [
		// Column 1 (left)
		[
			img('42291_1971_POR-1', 'page_0151_fig_01.png'), // Dependency: Mysore
			textCards.sexRatio,

			img('52043_1971_POR', 'page_0089_fig_01.png'), // Sex Ratio: Kerala line
			img('51680_1971_POR', 'page_0101_fig_01.png'), // Literacy: Tamil Nadu
			textCards.literacy,
			img('26782_1971_POR', 'page_0071_fig_01.png') // Literacy: J&K 3D
		],
		// Column 2 (middle)
		[
			textCards.dependency,

			img('28809_1981_POR', 'page_0071_fig_01.png'), // Dependency: Nagaland 1981
			img('52213_1981_POR', 'page_0064_fig_01.png'), // Sex Ratio: Orissa
			img('29034_1981_POR', 'page_0077_fig_01.png'), // Sex Ratio: A&N
			img('47552_1971_POR', 'page_0162_fig_01.png'), // Religion: Tripura
			img('26782_1971_POR', 'page_0076_fig_01.png'), // Literacy: J&K radial

			textCards.growth
		],
		// Column 3 (right)
		[
			img('44930_1971_POR', 'page_0069_fig_01.png'), // Dependency: Nagaland 1971
			img('26592_1971_POR', 'page_0083_fig_01.png'), // Dependency: Assam house
			img('44930_1971_POR', 'page_0059_fig_01.png'), // Sex Ratio: Nagaland balance
			textCards.religion,

			img('40830_1971_POR', 'page_0296_fig_01.png'), // Religion: Orissa buildings
			img('52043_1971_POR', 'page_0128_fig_01.png'), // Religion: Kerala
			img('48837_1971_POR', 'page_0026_fig_01.png') // Scale: UP
		]
	];

	// Mobile layout: topic-grouped with text card spanning full, images in 2-col grid
	// 'full' = spans both columns, 'half' = spans one column
	const mobileTopics = [
		{
			text: textCards.dependency,
			figures: [
				{ ...img('42291_1971_POR-1', 'page_0151_fig_01.png'), span: 'full' },
				{ ...img('28809_1981_POR', 'page_0071_fig_01.png'), span: 'half' },
				{ ...img('44930_1971_POR', 'page_0069_fig_01.png'), span: 'half' },
				{ ...img('26592_1971_POR', 'page_0083_fig_01.png'), span: 'full' }
			]
		},
		{
			text: textCards.sexRatio,
			figures: [
				{ ...img('52043_1971_POR', 'page_0089_fig_01.png'), span: 'half' },
				{ ...img('44930_1971_POR', 'page_0059_fig_01.png'), span: 'half' },
				{ ...img('52213_1981_POR', 'page_0064_fig_01.png'), span: 'full' },
				{ ...img('29034_1981_POR', 'page_0077_fig_01.png'), span: 'full' }
			]
		},
		{
			text: textCards.religion,
			figures: [
				{ ...img('47552_1971_POR', 'page_0162_fig_01.png'), span: 'full' },
				{ ...img('40830_1971_POR', 'page_0296_fig_01.png'), span: 'half' },
				{ ...img('52043_1971_POR', 'page_0128_fig_01.png'), span: 'half' }
			]
		},
		{
			text: textCards.literacy,
			figures: [
				{ ...img('51680_1971_POR', 'page_0101_fig_01.png'), span: 'full' },
				{ ...img('26782_1971_POR', 'page_0071_fig_01.png'), span: 'half' },
				{ ...img('26782_1971_POR', 'page_0076_fig_01.png'), span: 'half' }
			]
		},
		{
			text: textCards.growth,
			figures: [
				{ ...img('48837_1971_POR', 'page_0026_fig_01.png'), span: 'full' }
			]
		}
	];

	const allFigures = comparisons.topics.flatMap((t) => t.figures);

	function resolveFig(item: { type: 'img'; folder: string; file: string }) {
		const figData = allFigures.find(
			(f: any) => f.folder_id === item.folder && f.filename === item.file
		);
		return { ...item, ...figData };
	}

	const resolvedColumns = columnDefs.map((col) =>
		col.map((item) => {
			if (item.type === 'text') return item;
			return resolveFig(item);
		})
	);

	const resolvedMobileTopics = mobileTopics.map((topic) => ({
		text: topic.text,
		figures: topic.figures.map((fig) => ({ ...resolveFig(fig), span: fig.span }))
	}));
</script>

{#snippet textCard(item: any)}
	<div
		class="paper-texture relative flex flex-col items-center justify-center border p-6 text-center font-serif text-gray-900 shadow-lg md:p-12"
	>
		<img
			src={emblemSrc}
			alt="National Emblem of India"
			class="mb-2 h-auto w-10 opacity-85 mix-blend-multiply grayscale"
		/>

		<h3
			class="my-4 w-full border-b border-gray-800 pb-4 font-heading-rough text-xl font-bold text-balance whitespace-pre-line text-gray-900 uppercase md:text-2xl"
			style="line-height: 1.1;"
		>
			{item.title}
		</h3>
		<p class="mx-auto my-4 text-left font-sans text-sm text-pretty">
			{item.body}
		</p>
	</div>
{/snippet}

{#snippet figureCard(item: any)}
	{#if item.w}
		<figure class="relative m-0 flex flex-col items-center overflow-hidden">
			<img
				src={getImgUrl(item.folder, item.file)}
				alt="{item.state}, {item.year}"
				width={item.w}
				height={item.h}
				loading="lazy"
				class="block h-auto w-full border border-black bg-white/20 object-cover drop-shadow-xs"
			/>
		</figure>
	{/if}
{/snippet}

<!-- Mobile layout: topic-grouped -->
<div class="relative w-full overflow-hidden px-4 py-12 md:hidden">
	<div class="mx-auto flex w-full max-w-[500px] flex-col gap-8">
		{#each resolvedMobileTopics as topic}
			<div class="flex flex-col gap-4">
				{@render textCard(topic.text)}
				<div class="grid grid-cols-2 gap-4">
					{#each topic.figures as fig}
						<div class={fig.span === 'full' ? 'col-span-2' : 'col-span-1'}>
							{@render figureCard(fig)}
						</div>
					{/each}
				</div>
			</div>
		{/each}
	</div>
</div>

<!-- Desktop layout: curated columns -->
<div class="relative hidden w-full overflow-hidden px-4 py-12 md:block">
	<div class="mx-auto grid w-full max-w-[1000px] grid-cols-2 gap-4 xl:grid-cols-3">
		{#each resolvedColumns as column}
			<div class="flex flex-col gap-4">
				{#each column as item}
					{#if item.type === 'text'}
						{@render textCard(item)}
					{:else}
						{@render figureCard(item)}
					{/if}
				{/each}
			</div>
		{/each}
	</div>
</div>

<style>
	.paper-texture {
		background-color: #f4f1ea;
		background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)' opacity='0.06'/%3E%3C/svg%3E");
	}
</style>
