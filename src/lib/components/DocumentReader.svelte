<script lang="ts">
	import * as Carousel from '$lib/components/ui/carousel/index.js';
	import type { CarouselAPI } from '$lib/components/ui/carousel/context.js';
	import ChevronLeft from '@lucide/svelte/icons/chevron-left';
	import ChevronRight from '@lucide/svelte/icons/chevron-right';
	import goaSrc from '$lib/assets/images/goa.jpg';
	import worldPictogramSrc from '$lib/assets/gallery-figures/40830_1971_POR/images/page_0040_fig_01.png';
	import sexRatioSrc from '$lib/assets/gallery-figures/44930_1971_POR/images/page_0059_fig_01.png';
	import literacySrc from '$lib/assets/gallery-figures/40830_1971_POR/images/page_0210_fig_01.png';
	import upBarSrc from '$lib/assets/gallery-figures/48837_1971_POR/images/page_0026_fig_01.png';
	import depRatioSrc from '$lib/assets/gallery-figures/47552_1971_POR/images/page_0112_fig_01.png';

	type DocumentPage = {
		src: string;
		state: string;
		year: string;
		vizType: string;
		docUrl: string;
	};

	const pages: DocumentPage[] = [
		{
			src: goaSrc,
			state: 'Goa, Daman & Diu',
			year: '1971',
			vizType: 'Pictogram',
			docUrl: 'https://archive.org/search?query=subject%3A%22Portrait+of+Population%22+goa'
		},
		{
			src: worldPictogramSrc,
			state: 'All India',
			year: '1971',
			vizType: 'Pictogram',
			docUrl: 'https://archive.org/details/40830_1971_POR'
		},
		{
			src: sexRatioSrc,
			state: 'Nagaland',
			year: '1971',
			vizType: 'Illustration',
			docUrl: 'https://archive.org/details/44930_1971_POR'
		},
		{
			src: literacySrc,
			state: 'All India',
			year: '1971',
			vizType: 'Illustrated Bar',
			docUrl: 'https://archive.org/details/40830_1971_POR'
		},
		{
			src: upBarSrc,
			state: 'Uttar Pradesh',
			year: '1971',
			vizType: 'Bar Chart',
			docUrl: 'https://archive.org/details/48837_1971_POR'
		},
		{
			src: depRatioSrc,
			state: 'Tripura',
			year: '1971',
			vizType: 'Pie Chart',
			docUrl: 'https://archive.org/details/47552_1971_POR'
		}
	];

	let mainApi = $state<CarouselAPI | undefined>(undefined);
	let thumbApi = $state<CarouselAPI | undefined>(undefined);
	let selectedIndex = $state(0);

	$effect(() => {
		if (!mainApi) return;
		mainApi.on('select', () => {
			selectedIndex = mainApi!.selectedScrollSnap();
			thumbApi?.scrollTo(selectedIndex);
		});
	});

	function scrollTo(index: number) {
		mainApi?.scrollTo(index);
	}

	let currentPage = $derived(pages[selectedIndex]);
</script>

<div class="mx-auto max-w-md">
	<!-- Main document with flanking nav buttons -->
	<div class="flex items-center gap-3">
		<button
			class="flex h-10 w-10 shrink-0 cursor-pointer items-center justify-center border border-border bg-background transition-colors hover:bg-secondary"
			onclick={() => mainApi?.scrollPrev()}
			aria-label="Previous document"
		>
			<ChevronLeft size={20} strokeWidth={1.5} />
		</button>

		<div class="min-w-0 flex-1">
			<Carousel.Root opts={{ loop: true }} setApi={(a) => (mainApi = a)}>
				<Carousel.Content>
					{#each pages as page}
						<Carousel.Item>
							<img
								src={page.src}
								alt="{page.state} census visualization, {page.year}"
								loading="lazy"
								decoding="async"
								class="block w-full object-contain object-top p-2"
								style="height: clamp(380px, 55vh, 620px);"
							/>
						</Carousel.Item>
					{/each}
				</Carousel.Content>
			</Carousel.Root>
		</div>

		<button
			class="flex h-10 w-10 shrink-0 cursor-pointer items-center justify-center border border-border bg-background transition-colors hover:bg-secondary"
			onclick={() => mainApi?.scrollNext()}
			aria-label="Next document"
		>
			<ChevronRight size={20} strokeWidth={1.5} />
		</button>
	</div>

	<!-- Metadata strip -->
	<div
		class="mx-auto mt-2 flex max-w-md items-baseline justify-between border-y border-foreground py-1.5"
	>
		<div class="flex items-baseline gap-2 overflow-hidden">
			<span class="truncate font-heading-rough text-base font-bold text-foreground uppercase">
				{currentPage.state}
			</span>
			<span class="shrink-0 font-sans text-xs text-muted-foreground">·</span>
			<span class="truncate font-heading-rough text-sm font-bold text-foreground uppercase"
				>{currentPage.year}</span
			>
		</div>
		<a
			href={currentPage.docUrl}
			target="_blank"
			rel="noopener noreferrer"
			class="shrink-0 pl-3 font-sans text-xs text-muted-foreground underline underline-offset-2 transition-colors hover:text-foreground"
			>Source ↗</a
		>
	</div>

	<!-- Filmstrip thumbnails -->
	<div class="py-2">
		<Carousel.Root
			opts={{ containScroll: 'keepSnaps', dragFree: true, align: 'start' }}
			setApi={(a) => (thumbApi = a)}
		>
			<Carousel.Content class="-ms-1.5">
				{#each pages as page, i}
					<Carousel.Item class="basis-auto ps-1.5">
						<button
							onclick={() => scrollTo(i)}
							class="thumb-btn"
							class:thumb-active={i === selectedIndex}
							aria-label="{page.state}, {page.year}"
							aria-current={i === selectedIndex ? 'true' : undefined}
						>
							<img
								src={page.src}
								alt={page.state}
								loading="lazy"
								class="h-full w-full object-cover object-top"
							/>
						</button>
					</Carousel.Item>
				{/each}
			</Carousel.Content>
		</Carousel.Root>
	</div>
</div>

<style>
	.thumb-btn {
		display: block;
		height: 4.5rem;
		width: 3rem;
		cursor: pointer;
		overflow: hidden;
		border: 1px solid var(--border);
		background: var(--muted);
		transition:
			border-color 0.15s ease,
			filter 0.15s ease;
		filter: saturate(0.4) brightness(1.2);
	}

	.thumb-btn:hover {
		filter: saturate(0.7) brightness(1.05);
	}

	.thumb-active {
		filter: none;
	}
</style>
