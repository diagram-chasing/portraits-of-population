<script lang="ts">
	import { fade } from 'svelte/transition';
	import type { Snippet } from 'svelte';
	import ComicPanel from '$lib/components/ComicPanel.svelte';
	import TooltipNote from '$lib/components/TooltipNote.svelte';
	import Scrolly from '$lib/components/Scrolly.svelte';
	import NCERTExtract from '$lib/components/NCERTExtract.svelte';
	import DocumentExtract from '$lib/components/DocumentExtract.svelte';

	import censusSrc from '$lib/assets/comic-1.png';
	import populationBombSrc from '$lib/assets/population-bomb-comic.webp';
	import educationSrc from '$lib/assets/education-comic.webp';
	import chavanComicSrc from '$lib/assets/chavan-comic.webp';
	import chavanSrc from '$lib/assets/chavan.png';
	import booksSrc from '$lib/assets/books.webp';
	import sterilizationSrc from '$lib/assets/sterilization-comic.jpg';
	import overpopulationSrc from '$lib/assets/images/overpopulation.webp';
	import ImageFrame from '$lib/components/ImageFrame.svelte';

	let currentStep = $state<number | undefined>(0);
	let lastStep = $state(0);
	let innerHeight = $state(0);

	$effect(() => {
		if (currentStep !== undefined) lastStep = currentStep;
	});

	const activeStep = $derived(currentStep ?? lastStep);

	const comics = [
		{
			src: populationBombSrc,
			text: '"It appears we have exceeded all our production targets, sir, but only in terms of people..."'
		},
		{
			src: sterilizationSrc,
			text: "\"Splendid turnout! Just five hundred more 'volunteers' and the district will finally meet this month's quota\""
		},
		{
			src: educationSrc,
			text: '"Please open your textbooks to chapter four: \'How to Not Become a Demographic Burden\'"'
		},
		{
			src: chavanComicSrc,
			text: '"Ah yes, nothing will captivate the masses quite like a thousand gripping pages of cross-tabulations..."'
		}
	];

	const getRotation = (index: number) => Math.sin(index * 42) * 2;
</script>

<svelte:window bind:innerHeight />

{#snippet inlineComic(index: number)}
	<div class="inline-comic">
		<ComicPanel
			src={comics[index].src}
			alt="Census official comic {index + 1}"
			side="left"
			width="100%"
		>
			{comics[index].text}
		</ComicPanel>
	</div>
{/snippet}

{#snippet readingBlock(index: number, content: Snippet)}
	<div
		class="reading-block"
		class:is-reading={activeStep === index}
		class:has-read={activeStep > index}
	>
		{@render content()}
	</div>
{/snippet}

{#snippet step0()}
	{@render inlineComic(0)}
	<p>
		This move toward telling stories about population and demographics didn't happen by itself, and
		before we look at the documents themselves, we should consider what changed to make this seem
		necessary. Why would a government that is constantly overworked choose to take time out to
		create work for people for whom the census isn't 'intended'? First, let's look at what was going
		on in the world at the time to find an answer.
	</p>
	<div class="px-5 pb-4">
		<ImageFrame
			src={booksSrc}
			alt="The Population Bomb book cover alongside a page from The Limits to Growth showing a world urban population chart"
			caption="<em>The Population Bomb</em> (1968) by Paul R. Ehrlich, and a World Urban Population chart from <em>The Limits to Growth</em> (1972)"
			stack={false}
		/>
	</div>
	<p>
		In the 1960s and 1970s, conversations surrounding population growth, resource depletion, and
		family planning took on a newfound urgency worldwide. <mark
			>In 1968, the publication of the bestselling book <em>The Population Bomb</em> by American biologist
			Paul Ehrlich sparked a global anxiety regarding unchecked population growth</mark
		>, warning of mass starvation and societal upheaval. A report published a few years later called
		<em>The Limits to Growth</em> used "futuristic computer modelling" to show that unchecked population
		and economic growth would destroy the world's economic and ecological systems. These conversations
		in intellectual circles found their way into international development policy. The World Bank and
		the United Nations began to promote this global awareness actively, dedicating significant institutional
		resources to 'population education'. The UN would even go on to declare 1974 as the 'World Population
		Year', and therefore among member countries, this was the defining agenda of the times.
	</p>
{/snippet}

{#snippet step1()}
	{@render inlineComic(1)}
	<p>
		<mark
			>The consequences of this agenda played out very differently depending on where you were.</mark
		>
		In China, control measures would eventually lead to the brutally enforced one-child policy. In India,
		the 1970s saw the government push mass forced-sterilization programs. People had to get sterilized
		to get <TooltipNote
			note="Government-issued documents entitling households to subsidized food and essential goods from state-run shops"
			>ration cards</TooltipNote
		>, electricity, and their children could be denied schooling if they hadn't. In 1975, more than
		<em>eight million</em> men and women in India were sterilized, which is a dark time in the history
		of this issue.
	</p>
{/snippet}

{#snippet step2()}
	<div class="px-5 pb-4">
		<ImageFrame
			src={overpopulationSrc}
			alt="Still from a documentary film on population growth"
			caption="A still from Chaos (1969), a Films Division of India animated short on unchecked population growth."
			stack={false}
			bordered
		/>
	</div>
	<p>
		A softer (and saner?) voice was used in the same campaign through public awareness campaigns,
		educational films, and slogans about family planning. The youth, it was thought, must also be
		educated about population growth at a foundational level, before they became the population
		problem themselves.
	</p>
	{@render inlineComic(2)}
	<p>
		Several parts of the government worked together to make this happen. In 1966, the <TooltipNote
			note="Ministry of Health and Family Planning">MoHFP</TooltipNote
		> urged college teachers to involve themselves in Family Planning programmes.
		<mark>
			In 1969, the Ministry of Education and MoHFP organized the first national seminar on
			population education, with the objective of defining a plan of action for curriculum at
			different stages of schooling.
		</mark>
		One of its recommendations was that the <TooltipNote
			note="National Council of Educational Research and Training, the central body for school curriculum in India, whose textbooks are used by millions of students and are often the definitive version of a subject"
			>NCERT</TooltipNote
		> establish a 'Population Education Cell' to formulate appropriate curriculum at various levels.
	</p>
	<NCERTExtract />
	<p>
		Giving students a fundamental understanding of demographic concepts such as birth rate, life
		expectancy, and sex ratio, as well as acquainting them with data visualization concepts, were
		among the areas identified.
	</p>
{/snippet}

{#snippet step3()}
	<div class="px-5 pb-4">
		<ImageFrame
			src={chavanSrc}
			alt="Y.B. Chavan inaugurating a Census Conference of Superintendents at Vigyan Bhawan, Delhi, 1969"
			caption="Y.B. Chavan at the Census Conference, Vigyan Bhawan, 1969 (Source: ORGI)"
			bordered
		/>
	</div>
	<p>
		It was also in 1969 that <TooltipNote
			note="The minister responsible for internal affairs and domestic security, equivalent to an Interior Minister in most countries"
		>
			Home Minister</TooltipNote
		>
		<TooltipNote
			note="Yashwantrao Chavan, prominent Congress politician who served as India's first Defence Minister and later Home Minister."
			>Y.B. Chavan</TooltipNote
		> addressed the Census Conference in August 1969, speaking to the superintendents and officials preparing
		for the upcoming 1971 Census.
		<mark
			>Towards the end of his speech, he set down his expectations for those who were in the room:
			how might census data be made interesting and educational to the common man?
		</mark> How might it be made attractive enough to read?
	</p>
	{@render inlineComic(3)}
	<div class="px-5 pt-2 pb-4">
		<DocumentExtract authorName="Y.B. Chavan" authorTitle="Home Minister, Government of India">
			"The Census reports are generally so bulky and so full of figures that one is not readily
			attracted to them. Census data are of great relevance and value to the common man. [...] I
			trust that [...] you will be able to bring out some popular versions of the census analytical
			reports to render them interesting to the common man and at the same time be educative."
		</DocumentExtract>
	</div>
{/snippet}

{#snippet articleContent()}
	{@render readingBlock(0, step0)}
	{@render readingBlock(1, step1)}
	{@render readingBlock(2, step2)}
	{@render readingBlock(3, step3)}
{/snippet}

<section class="editorial-scrolly">
	<div class="text-column">
		<Scrolly bind:value={currentStep} top={innerHeight * 0.3} bottom={12}>
			{@render articleContent()}
		</Scrolly>
	</div>

	<div class="sticky-column">
		<div class="visual-anchor">
			{#each comics as comic, i}
				{#if i <= activeStep}
					<div
						class="comic-layer"
						class:is-past={i < activeStep}
						in:fade={{ duration: 50 }}
						out:fade={{ duration: 50 }}
						style="z-index: {i}; transform: rotate({getRotation(i)}deg);"
					>
						<ComicPanel
							src={comic.src}
							alt="Census official comic {i + 1}"
							side="left"
							width="100%"
						>
							{comic.text}
						</ComicPanel>
					</div>
				{/if}
			{/each}
		</div>
	</div>
</section>

<style>
	.editorial-scrolly {
		display: grid;
		grid-template-columns: 1.2fr 2fr;
		/* gap: 4rem; */
		max-width: 1100px;
		margin: 5rem auto 0 auto;
		padding-bottom: 4rem;
		overflow: clip;
	}

	.sticky-column {
		position: relative;
	}

	.visual-anchor {
		position: sticky;
		top: 20vh;
		height: 70vh;
		display: flex;
		justify-content: center;
	}

	.comic-layer {
		position: absolute;
		width: 100%;
		transition: filter 0.8s cubic-bezier(0.22, 1, 0.36, 1);
	}

	.comic-layer.is-past {
		filter: brightness(1.5) saturate(0.3);
	}

	.text-column {
		display: flex;
		flex-direction: column;
		/* gap: 15vh; */
		max-width: 100%;
		/* padding-bottom: 80vh; */
	}

	.reading-block {
		display: flex;
		flex-direction: column;
	}

	.reading-block p {
		padding-inline: 1.25rem;
		font-family: var(--font-sans);
		font-size: 1.05rem;
		line-height: 1.8;
		/* margin: 0; */
		margin-bottom: 1.5rem;
		text-wrap: pretty;
	}

	mark {
		/* 1. Reset defaults */
		background-color: transparent;
		display: inline;

		/* 2. Create the highlight "ink" */
		background-image: linear-gradient(
			to right,
			color-mix(in srgb, var(--color-chart-3), transparent 40%),
			color-mix(in srgb, var(--color-chart-3), transparent 40%)
		);

		/* 3. Initial state: zero width */
		background-repeat: no-repeat;
		background-size: 0% 100%;

		/* 4. Custom Easing: "Expo" out feels more premium/intentional */
		transition: background-size 1.2s cubic-bezier(0.22, 1, 0.36, 1);
	}

	/* Trigger the animation when the parent block is active */
	.is-reading mark,
	.has-read mark {
		background-size: 100% 100%;
	}

	/* Optional: Add a slight delay so the text appears before the highlight starts */
	.is-reading mark {
		transition-delay: 200ms;
	}

	.inline-comic {
		display: none;
	}

	@media (max-width: 800px) {
		.inline-comic :global(.comic-clipping) {
			padding-inline: 0 !important;
		}
		.editorial-scrolly {
			display: flex;
		padding-bottom: 0rem;

			flex-direction: column;
			margin: 0 auto;
		}
		.sticky-column {
			display: none;
		}
		.inline-comic {
			display: flex;
			justify-content: center;
			margin-bottom: 1.5rem;
			padding-inline: 1.25rem;
		}
		mark {
			background-size: 100% 100%;
		}
		.text-column {
			padding-bottom: 0;
		}
	}
</style>
