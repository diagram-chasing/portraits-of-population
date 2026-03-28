<script lang="ts">
	import ChevronDown from '@lucide/svelte/icons/chevron-down';
	import ChevronUp from '@lucide/svelte/icons/chevron-up';
	import { Button } from '$lib/components/ui/button/index.js';
	import { tick } from 'svelte';

	let expanded = $state(false);

	async function collapse() {
		expanded = false;
		await tick();
		galleryEl?.scrollIntoView({ behavior: 'instant', block: 'end' });
	}
	let galleryEl = $state<HTMLElement | null>(null);
	let scrollY = $state(0);

	const showFloatingButton = $derived.by(() => {
		if (!expanded || !galleryEl) return false;
		scrollY;
		const rect = galleryEl.getBoundingClientRect();
		const scrolledPast = Math.max(0, -rect.top);
		const progress = scrolledPast / rect.height;
		return rect.top < window.innerHeight && progress < 0.85;
	});

	const figureImages = import.meta.glob('/src/lib/assets/gallery-figures/*/images/*.png', {
		query: '?url',
		import: 'default',
		eager: true
	}) as Record<string, string>;

	const getImgUrl = (folder: string, filename: string) =>
		figureImages[`/src/lib/assets/gallery-figures/${folder}/images/${filename}`] ?? '';

	type Figure = {
		folder: string;
		file: string;
		col: 0 | 1 | 2;
		span: 'full' | 'half';
		w: number;
		h: number;
		state: string;
		year: number;
	};
	type ResolvedFigure = Figure & { type: 'img' };
	type Topic = { title: string; body: string; citation?: string; figures: Figure[] };
	type TextCard = { type: 'text'; title: string; body: string; citation?: string };
	type ColumnItem = TextCard | ResolvedFigure;

	const topics: Topic[] = [
		{
			title: 'DEPENDENCY RATIO',
			body: 'The dependency ratio of a population closely reflects its age distribution. In developing countries, economic development is directly linked to age composition, since every member of society is a consumer, but only some are producers...',
			citation: 'Census of India, 1971 & 1981 — Portrait of Population',
			figures: [
				{
					folder: '42291_1971_POR-1',
					file: 'page_0151_fig_01.png',
					col: 0,
					span: 'full',
					state: 'Mysore',
					year: 1971,
					w: 607,
					h: 985
				},
				{
					folder: '47552_1971_POR',
					file: 'page_0112_fig_01.png',
					col: 0,
					span: 'half',
					state: 'Tripura',
					year: 1971,
					w: 776,
					h: 1179
				},
				{
					folder: '28809_1981_POR',
					file: 'page_0071_fig_01.png',
					col: 1,
					span: 'half',
					state: 'Nagaland',
					year: 1981,
					w: 583,
					h: 821
				},
				{
					folder: '44930_1971_POR',
					file: 'page_0069_fig_01.png',
					col: 2,
					span: 'full',
					state: 'Nagaland',
					year: 1971,
					w: 641,
					h: 939
				},
				{
					folder: '26592_1971_POR',
					file: 'page_0083_fig_01.png',
					col: 2,
					span: 'full',
					state: 'Assam',
					year: 1971,
					w: 858,
					h: 910
				}
			]
		},
		{
			title: 'ARE THE MEN AND WOMEN BALANCED?',
			body: 'In the Indian census the sex ratio is defined as the number of females per 1,000 males. In many of the countries of the world the sex ratio is expressed as the number of males per hundred females. We will be adopting the Indian concept...',
			citation: 'Census of India, 1971 & 1981 — Portrait of Population',
			figures: [
				{
					folder: '52043_1971_POR',
					file: 'page_0089_fig_01.png',
					col: 0,
					span: 'full',
					state: 'Kerala',
					year: 1971,
					w: 594,
					h: 524
				},
				{
					folder: '52213_1981_POR',
					file: 'page_0064_fig_01.png',
					col: 1,
					span: 'full',
					state: 'Orissa',
					year: 1981,
					w: 991,
					h: 660
				},
				{
					folder: '44930_1971_POR',
					file: 'page_0059_fig_01.png',
					col: 2,
					span: 'full',
					state: 'Nagaland',
					year: 1971,
					w: 964,
					h: 649
				},
				{
					folder: '47965_1971_POR',
					file: 'page_0110_fig_01.png',
					col: 2,
					span: 'full',
					state: 'Andaman & Nicobar',
					year: 1971,
					w: 1046,
					h: 613
				},
				{
					folder: '29034_1981_POR',
					file: 'page_0077_fig_01.png',
					col: 2,
					span: 'full',
					state: 'Andaman & Nicobar',
					year: 1981,
					w: 932,
					h: 462
				}
			]
		},
		{
			title: 'THE RELIGIONS WE FOLLOW',
			body: 'Ours is a land of many faiths, yet we all live in harmony. Religion, considered a basic cultural characteristic of our population, is recorded in the census in 1971, it appeared as the tenth question on the individual slip. Enumerators were instructed to record those with no religion accordingly, and to not confuse religion with caste...',
			citation: 'Census of India, 1971 — Individual Slip, Question 10',
			figures: [
				{
					folder: '40830_1971_POR',
					file: 'page_0290_fig_01.png',
					col: 0,
					span: 'full',
					state: 'Orissa (India overview)',
					year: 1971,
					w: 610,
					h: 706
				},
				{
					folder: '29594_1981_POR',
					file: 'page_0199_fig_01.png',
					col: 0,
					span: 'full',
					state: 'Gujarat',
					year: 1981,
					w: 649,
					h: 952
				},
				{
					folder: '47552_1971_POR',
					file: 'page_0162_fig_01.png',
					col: 1,
					span: 'full',
					state: 'Tripura',
					year: 1971,
					w: 1055,
					h: 799
				},
				{
					folder: '40830_1971_POR',
					file: 'page_0296_fig_01.png',
					col: 2,
					span: 'half',
					state: 'Orissa',
					year: 1971,
					w: 909,
					h: 570
				},
				{
					folder: '52043_1971_POR',
					file: 'page_0128_fig_01.png',
					col: 2,
					span: 'half',
					state: 'Kerala',
					year: 1971,
					w: 553,
					h: 470
				}
			]
		},
		{
			title: 'HOW MANY OF US CAN READ?',
			body: 'A literate is a person who can both read and write with understanding in any language, without necessarily having formal education. Children up to age four were treated as illiterate regardless of ability. Those who could only read or could only sign their name were not considered literate.',
			citation: 'Census of India, 1971 — Portrait of Population',
			figures: [
				{
					folder: '51680_1971_POR',
					file: 'page_0101_fig_01.png',
					col: 0,
					span: 'full',
					state: 'Tamil Nadu',
					year: 1971,
					w: 643,
					h: 937
				},
				{
					folder: '45838_1971_POR',
					file: 'page_0154_fig_01.png',
					col: 0,
					span: 'full',
					state: 'An',
					year: 1971,
					w: 558,
					h: 740
				},
				{
					folder: '26782_1971_POR',
					file: 'page_0076_fig_01.png',
					col: 1,
					span: 'half',
					state: 'Jammu & Kashmir',
					year: 1971,
					w: 712,
					h: 1193
				},
				{
					folder: '26782_1971_POR',
					file: 'page_0071_fig_01.png',
					col: 2,
					span: 'half',
					state: 'Jammu & Kashmir',
					year: 1971,
					w: 732,
					h: 1291
				}
			]
		},
		{
			title: 'POPULATION\nGROWTH',
			body: 'The natural increase of a population is the annual difference between the number of births and deaths in a specific area. The rate at which that population expands over a given period is known as the growth rate.',
			citation: 'Census of India, 1971 & 1981 — Portrait of Population',
			figures: [
				{
					folder: '29248_1981_POR',
					file: 'page_0029_fig_01.png',
					col: 0,
					span: 'half',
					state: 'Delhi',
					year: 1981,
					w: 643,
					h: 865
				},
				{
					folder: '48837_1971_POR',
					file: 'page_0026_fig_01.png',
					col: 2,
					span: 'full',
					state: 'Uttar Pradesh',
					year: 1971,
					w: 804,
					h: 1482
				},
				{
					folder: '40830_1971_POR',
					file: 'page_0040_fig_01.png',
					col: 2,
					span: 'half',
					state: 'Orissa (world overview)',
					year: 1971,
					w: 569,
					h: 728
				},
				{
					folder: '28774_1981_POR',
					file: 'page_0043_fig_01.png',
					col: 1,
					span: 'half',
					state: 'Tamil Nadu',
					year: 1981,
					w: 944,
					h: 645
				},
				{
					folder: '28774_1981_POR',
					file: 'page_0076_fig_01.png',
					col: 1,
					span: 'half',
					state: 'Tamil Nadu',
					year: 1981,
					w: 602,
					h: 876
				}
			]
		}
	];

	const resolveFig = (fig: Figure): ResolvedFigure => ({ type: 'img', ...fig });

	const mobileTopics = topics.map((t) => ({
		text: { type: 'text' as const, title: t.title, body: t.body, citation: t.citation },
		figures: t.figures.map(resolveFig)
	}));

	const desktopColumns = topics.reduce(
		(cols, t) => {
			cols[1].push({ type: 'text', title: t.title, body: t.body, citation: t.citation });
			t.figures.forEach((f) => cols[f.col].push(resolveFig(f)));
			return cols;
		},
		[[], [], []] as ColumnItem[][]
	);
</script>

{#snippet textCard({ title, body, citation }: TextCard)}
	<div
		class="paper-texture relative border border-border/60 p-8 font-serif text-gray-900 shadow-lg sm:p-12"
	>
		<h3
			class="my-2 w-full text-center font-heading-rough text-lg font-bold text-balance whitespace-pre-line text-gray-900 uppercase sm:text-xl"
			style="line-height: 1.1;"
		>
			{title}
		</h3>

		<div class="relative mt-8">
			<p class="font-sans text-sm leading-relaxed text-pretty opacity-90 mix-blend-multiply">
				{body}
			</p>
		</div>
	</div>
{/snippet}

{#snippet figureCard({ w, h, folder, file, state, year }: ResolvedFigure)}
	{#if w}
		<figure class="relative m-0 flex flex-col items-center overflow-hidden">
			<img
				src={getImgUrl(folder, file)}
				alt="{state}, {year}"
				width={w}
				height={h}
				loading="eager"
				fetchpriority="low"
				decoding="async"
				class="block h-auto w-full border border-black bg-white/20 object-cover drop-shadow-xs"
			/>
		</figure>
	{/if}
{/snippet}

<svelte:window bind:scrollY />

<header class="content-width mx-auto text-center md:mb-8">
	<h2
		class="font-heading-rough text-2xl font-bold tracking-tight text-balance uppercase sm:text-3xl"
		style="line-height: 1.1;"
	>
		The Same Data,<br />Drawn Differently
	</h2>
	<p class="mx-auto mt-4 max-w-md font-sans text-sm leading-relaxed text-muted-foreground">
		A selection of graphics from the series, grouped by topic, <br class="hidden md:inline" />with
		definitions from the documents
	</p>
</header>

<div class="wall-collapse" class:expanded bind:this={galleryEl}>
	<div class="relative w-full px-4 py-12 lg:hidden">
		<div class="mx-auto flex w-full max-w-[500px] flex-col gap-8 md:max-w-[800px] md:gap-12">
			{#each mobileTopics as { text, figures }, i}
				<div
					class="flex flex-col gap-4 md:grid md:grid-cols-5 md:gap-4"
					class:direction-rtl={i % 2 !== 0}
				>
					<div class="md:col-span-2">
						<div class="md:sticky md:top-1/3">
							{@render textCard(text)}
						</div>
					</div>
					{#if figures.length}
						<div class="grid grid-flow-dense grid-cols-2 gap-4 md:col-span-3">
							{#each figures as fig}
								<div class="md:col-span-2 {fig.span === 'full' ? 'col-span-2' : 'col-span-1'}">
									{@render figureCard(fig)}
								</div>
							{/each}
						</div>
					{/if}
				</div>
			{/each}
		</div>
	</div>

	<div class="relative hidden w-full overflow-hidden px-4 py-12 lg:block">
		<div class="mx-auto grid w-full max-w-[1000px] grid-cols-3 gap-4">
			{#each desktopColumns as column, i}
				<div class="flex flex-col gap-4 {i !== 1 ? 'lg:mt-24' : ''}">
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
</div>

{#if showFloatingButton}
	<div class="fixed bottom-4 left-1/2 z-40 -translate-x-1/2 lg:hidden">
		<Button variant="outline" class="bg-white shadow-md" onclick={collapse}>
			See less
			<ChevronUp size={14} strokeWidth={1.5} />
		</Button>
	</div>
{/if}

<div class="flex justify-center pb-4 lg:hidden">
	<Button variant="outline" class="bg-white" onclick={() => expanded ? collapse() : (expanded = true)}>
		{#if expanded}
			See less
			<ChevronUp size={14} strokeWidth={1.5} />
		{:else}
			See more
			<ChevronDown size={14} strokeWidth={1.5} />
		{/if}
	</Button>
</div>

<style>
	.wall-collapse {
		position: relative;
	}

	@media (max-width: 1023px) {
		.wall-collapse {
			max-height: 1800px;
			overflow: hidden;
			-webkit-mask-image: linear-gradient(to bottom, black calc(100% - 100px), transparent);
			mask-image: linear-gradient(to bottom, black calc(100% - 100px), transparent);
		}

		.wall-collapse.expanded {
			max-height: none;
			-webkit-mask-image: none;
			mask-image: none;
		}
	}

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
