<script lang="ts">
	import comparisons from '$lib/data/comparisons.json';
	import emblemSrc from '$lib/assets/images/emblem.svg';

	const figureImages = import.meta.glob('/src/lib/assets/figures/*/images/*.png', {
		query: '?url',
		import: 'default',
		eager: true
	}) as Record<string, string>;

	function getImgUrl(folder: string, filename: string): string {
		return figureImages[`/src/lib/assets/figures/${folder}/images/${filename}`] ?? '';
	}

	type Figure = {
		folder: string;
		file: string;
		col: 0 | 1 | 2;
		span: 'full' | 'half';
	};

	type Topic = {
		title: string;
		body: string;
		figures: Figure[];
	};

	type ResolvedFigure = Figure & {
		type: 'img';
		w?: number;
		h?: number;
		state?: string;
		year?: string;
	};

	type TextCard = { type: 'text'; title: string; body: string };
	type ColumnItem = TextCard | ResolvedFigure;

	const topics: Topic[] = [
		{
			title: 'DEPENDENCY RATIO',
			body: 'The dependency ratio of a population closely reflects its age distribution. In developing countries, economic development is directly linked to age composition, since every member of society is a consumer, but only some are producers...',
			figures: [
				{ folder: '42291_1971_POR-1', file: 'page_0151_fig_01.png', col: 0, span: 'full' },
				{ folder: '47552_1971_POR', file: 'page_0112_fig_01.png', col: 0, span: 'half' },
				{ folder: '28809_1981_POR', file: 'page_0071_fig_01.png', col: 1, span: 'half' },
				{ folder: '44930_1971_POR', file: 'page_0069_fig_01.png', col: 2, span: 'full' },
				{ folder: '26592_1971_POR', file: 'page_0083_fig_01.png', col: 2, span: 'full' }
			]
		},
		{
			title: 'ARE THE MEN AND WOMEN BALANCED?',
			body: 'In the Indian census the sex ratio is defined as the number of females per 1,000 males. In many of the countries of the world the sex ratio is expressed as the number of males per hundred females. We will be adopting the Indian concept...',
			figures: [
				{ folder: '52043_1971_POR', file: 'page_0089_fig_01.png', col: 0, span: 'full' },
				{ folder: '52213_1981_POR', file: 'page_0064_fig_01.png', col: 1, span: 'full' },
				{ folder: '44930_1971_POR', file: 'page_0059_fig_01.png', col: 2, span: 'full' },
				{ folder: '47965_1971_POR', file: 'page_0110_fig_01.png', col: 2, span: 'full' },
				{ folder: '29034_1981_POR', file: 'page_0077_fig_01.png', col: 2, span: 'full' }
			]
		},
		{
			title: 'THE RELIGIONS WE FOLLOW',
			body: 'Ours is a land of many faiths, yet we all live in harmony. Religion, considered a basic cultural characteristic of our population, is recorded in the census in 1971, it appeared as the tenth question on the individual slip. Enumerators were instructed to record those with no religion accordingly, and to not confuse religion with caste...',
			figures: [
				{ folder: '40830_1971_POR', file: 'page_0290_fig_01.png', col: 0, span: 'full' },
				{ folder: '29594_1981_POR', file: 'page_0199_fig_01.png', col: 0, span: 'full' },
				{ folder: '47552_1971_POR', file: 'page_0162_fig_01.png', col: 1, span: 'full' },
				{ folder: '40830_1971_POR', file: 'page_0296_fig_01.png', col: 2, span: 'half' },
				{ folder: '52043_1971_POR', file: 'page_0128_fig_01.png', col: 2, span: 'half' }
			]
		},
		{
			title: 'HOW MANY OF US CAN READ?',
			body: 'A literate is a person who can both read and write with understanding in any language, without necessarily having formal education. Children up to age four were treated as illiterate regardless of ability. Those who could only read or could only sign their name were not considered literate.',
			figures: [
				{ folder: '51680_1971_POR', file: 'page_0101_fig_01.png', col: 0, span: 'full' },
				{ folder: '40830_1971_POR', file: 'page_0210_fig_01.png', col: 0, span: 'full' },
				{ folder: '26782_1971_POR', file: 'page_0076_fig_01.png', col: 1, span: 'half' },
				{ folder: '26782_1971_POR', file: 'page_0071_fig_01.png', col: 2, span: 'half' }
			]
		},
		{
			title: 'POPULATION\nGROWTH',
			body: 'The natural increase of a population is the annual difference between the number of births and deaths in a specific area. The rate at which that population expands over a given period is known as the growth rate.',
			figures: [
				{ folder: '29248_1981_POR', file: 'page_0029_fig_01.png', col: 0, span: 'half' },
				{ folder: '48837_1971_POR', file: 'page_0026_fig_01.png', col: 2, span: 'full' },
				{ folder: '40830_1971_POR', file: 'page_0040_fig_01.png', col: 2, span: 'half' },
				{ folder: '28774_1981_POR', file: 'page_0043_fig_01.png', col: 1, span: 'full' }
			]
		}
	];

	const allFigureMeta = comparisons.topics.flatMap((t) => t.figures);

	function resolveFig(fig: Figure): ResolvedFigure {
		const meta = allFigureMeta.find(
			(f: any) => f.folder_id === fig.folder && f.filename === fig.file
		);
		return { type: 'img', ...fig, ...meta };
	}

	// Desktop: distribute items into 3 columns.
	// Text cards always go to col 1 (centre); figures go to their assigned col.
	const desktopColumns: ColumnItem[][] = (() => {
		const cols: ColumnItem[][] = [[], [], []];
		for (const topic of topics) {
			cols[1].push({ type: 'text', title: topic.title, body: topic.body });
			for (const fig of topic.figures) {
				cols[fig.col].push(resolveFig(fig));
			}
		}
		return cols;
	})();

	// Mobile: topics rendered sequentially, each as text card + figure grid.
	const mobileTopics = topics.map((topic) => ({
		text: { type: 'text' as const, title: topic.title, body: topic.body },
		figures: topic.figures.map((fig) => ({ ...resolveFig(fig), span: fig.span }))
	}));
</script>

{#snippet textCard(item: TextCard)}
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

{#snippet figureCard(item: ResolvedFigure)}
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
		{#each mobileTopics as topic}
			<div class="flex flex-col gap-4">
				{@render textCard(topic.text)}
				{#if topic.figures.length}
					<div class="grid grid-cols-2 gap-4">
						{#each topic.figures as fig}
							<div class={fig.span === 'full' ? 'col-span-2' : 'col-span-1'}>
								{@render figureCard(fig)}
							</div>
						{/each}
					</div>
				{/if}
			</div>
		{/each}
	</div>
</div>

<div class=":hiddenlg relative hidden w-full px-4 py-12 md:block">
	<div class="mx-auto flex w-full max-w-[1000px] flex-col gap-12">
		{#each mobileTopics as topic, i}
			<div class="grid grid-cols-5 gap-4 {i % 2 ? 'direction-rtl' : ''}">
				<div class="col-span-2">
					<div class="sticky top-1/3">
						{@render textCard(topic.text)}
					</div>
				</div>
				<div class="col-span-3 grid grid-cols-2 gap-4">
					{#each topic.figures as fig}
						<div class="col-span-2">
							{@render figureCard(fig)}
						</div>
					{/each}
				</div>
			</div>
		{/each}
	</div>
</div>

<div class="relative hidden w-full overflow-hidden px-4 py-12 lg:block">
	<div class="mx-auto grid w-full max-w-[1000px] grid-cols-2 gap-4 md:grid-cols-3">
		{#each desktopColumns as column, i}
			<div class="flex flex-col gap-4 {i === 0 || i === 2 ? 'lg:mt-24' : ''}">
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
	.direction-rtl {
		direction: rtl;
	}
	.direction-rtl > * {
		direction: ltr;
	}
</style>
