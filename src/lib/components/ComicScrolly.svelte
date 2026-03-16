<script lang="ts">
	import { fade, fly } from 'svelte/transition';
	import { cubicInOut } from 'svelte/easing';
	import type { Snippet } from 'svelte';
	import ComicPanel from '$lib/components/ComicPanel.svelte';
	import TooltipNote from '$lib/components/TooltipNote.svelte';
	import Scrolly from '$lib/components/Scrolly.svelte';

	import comic1Src from '$lib/assets/comic-1.png';

	let currentStep = $state<number | undefined>(0);
	let lastStep = $state(0);
	let innerHeight = $state(0);

	// When scrolling fast, currentStep briefly becomes undefined (nothing intersecting).
	// lastStep keeps the most recently active step so nothing goes dim mid-scroll.
	$effect(() => {
		if (currentStep !== undefined) lastStep = currentStep;
	});

	const activeStep = $derived(currentStep ?? lastStep);

	const comics = [
		{ src: comic1Src, text: 'The census knew everything about the people...' },
		{ src: comic1Src, text: 'In the 1960s and 1970s, conversations...' },
		{ src: comic1Src, text: 'The consequences of this agenda played out...' },
		{ src: comic1Src, text: 'A softer voice was used in the same campaign...' }
	];

	const getRotation = (index: number) => Math.sin(index * 42) * 6;
</script>

<svelte:window bind:innerHeight />

{#snippet readingBlock(index: number, content: Snippet)}
	<div class="reading-block" class:is-reading={activeStep === index}>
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
		{@render content()}
	</div>
{/snippet}

{#snippet step0()}
	<p>
		This move toward telling stories about population and demographics didn't happen by itself, and
		before we look at the documents themselves, we should consider what changed to make this seem
		necessary. It's best to look at it starting with the context of world history at the time.
	</p>
	<p>
		In the 1960s and 1970s, conversations surrounding population growth, resource depletion, and
		family planning took on a newfound urgency worldwide. In 1968, the publication of the
		bestselling book <em>The Population Bomb</em> by American biologist Paul Ehrlich sparked a
		global anxiety regarding unchecked population growth, warning of mass starvation and societal
		upheaval. A report published a few years later called
		<em>The Limits to Growth</em> used "futuristic computer modelling" to show that unchecked population
		and economic growth would destroy the world's economic and ecological systems.
	</p>
{/snippet}

{#snippet step1()}
	<p>
		The consequences of this agenda played out very differently depending on where you were. In
		China, control measures would eventually lead to the brutally enforced one-child policy. In
		India, the 1970s saw the government push mass forced-sterilization programs. People had to get
		sterilized to get <TooltipNote note="Government-issued documents...">ration cards</TooltipNote>,
		electricity, and to go to school. In 1975, more than <em>eight million</em> men and women in India
		were sterilized, which is a dark time in the history of this issue.
	</p>
{/snippet}

{#snippet step2()}
	<p>
		A softer (and saner?) voice was used in the same campaign through public awareness campaigns,
		educational films, and slogans about family planning. The youth, it was thought, must also be
		educated about population growth at a foundational level, before they became the population
		problem themselves.
	</p>
	<p>
		Several parts of the government worked together to make this happen. In 1966, the
		<TooltipNote note="Ministry of Health and Family Planning">MoHFP</TooltipNote> urged college teachers
		to involve themselves in Family Planning programmes. In 1969, the Ministry of Education and MoHFP
		organized the first national seminar on population education.
	</p>
{/snippet}

{#snippet step3()}
	<p>
		It was in this same year that <TooltipNote note="The cabinet minister..."
			>Home Minister</TooltipNote
		>
		Y.B. Chavan addressed the Census Conference in August 1969, speaking to the superintendents and officials
		preparing for the upcoming 1971 Census. Towards the end of his speech, he set down his expectations
		for those who were in the room: how might census data be made interesting and educational to the common
		man? How might it be made attractive enough to actually read?
	</p>
{/snippet}

{#snippet articleContent()}
	{@render readingBlock(0, step0)}
	{@render readingBlock(1, step1)}
	{@render readingBlock(2, step2)}
	{@render readingBlock(3, step3)}
{/snippet}

<section class="editorial-scrolly">
	<div class="text-column">
		<Scrolly bind:value={currentStep} top={innerHeight * 0.1} bottom={innerHeight * 0.4}>
			{@render articleContent()}
		</Scrolly>
	</div>

	<div class="sticky-column">
		<div class="visual-anchor">
			{#each comics as comic, i}
				{#if i <= activeStep}
					<div
						class="comic-layer"
						// transition:fly={{ y: '100vh', duration: 600, opacity: 1, easing: cubicInOut }}
						in:fade={{ duration: 50 }}
						out:fade={{ duration: 50 }}
						// out:fade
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
		grid-template-columns: 1fr 2fr;
		gap: 4rem;
		max-width: 900px;
		margin: 4rem auto;
		/* padding: 0 0 5vh 0; */
		overflow: clip;
	}

	.sticky-column {
		position: relative;
	}

	.visual-anchor {
		position: sticky;
		top: 25vh;
		height: 58vh;
		display: flex;
		justify-content: center;
	}

	.comic-layer {
		position: absolute;
		width: 100%;
		max-width: 550px;
	}

	.text-column {
		display: flex;
		flex-direction: column;
		gap: 2.5rem;
		max-width: 420px;
	}

	.text-column :global(> div) {
		display: flex;
		flex-direction: column;
		gap: 2.5rem;
	}

	.reading-block {
		display: flex;
		flex-direction: column;
		gap: 1.25rem;
		transition: opacity 0.3s ease-out;
		opacity: 0.4;
	}

	.reading-block.is-reading {
		opacity: 1;
		color: #000;
	}

	.reading-block p {
		padding-inline: 1.25rem;
		font-family: var(--font-sans);
		font-size: 1.05rem;
		line-height: 1.8;
		margin-block: 1.25rem;
		text-wrap: pretty;
		margin: 0;
	}

	.inline-comic {
		display: none;
	}

	@media (max-width: 800px) {
		.editorial-scrolly {
			display: flex;
			flex-direction: column;
			padding: 0rem 1rem;
			overflow: visible;
			-webkit-mask-image: none;
			mask-image: none;
		}

		.sticky-column {
			display: none;
		}

		.text-column {
			max-width: 100%;
		}

		.inline-comic {
			display: flex;
			justify-content: center;
		}

		/* All blocks fully visible on mobile regardless of scroll position */
		.reading-block,
		.reading-block.is-reading {
			opacity: 1;
			color: #000;
		}
	}
</style>
