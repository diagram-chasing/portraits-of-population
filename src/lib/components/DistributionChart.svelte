<script lang="ts">
	import rawData from '$lib/data/metadata.csv';
	import { IndiaMap, type InsetConfig, type StateContext, type Extent } from './india-map/index.js';
	import { quadtree } from 'd3';
	import { MediaQuery } from 'svelte/reactivity';

	const mobile = new MediaQuery('(max-width: 639px)', false);
	const isMobile = $derived(mobile.current);
	let svgH = $derived(isMobile ? 600 : 300);

	const MACRO_CATEGORIES = [
		{
			name: 'Illustrations',
			desc: 'Illustrations, Pictograms, Organograms, Photography, Tables',
			color: '#D05A32'
		},
		{
			name: 'Charts',
			desc: 'Bar, Pie, Line, Pyramid, Radial, Bubble, and Waffle charts',
			color: '#4B6577'
		},
		{
			name: 'Maps',
			desc: 'Choropleth, Line, Symbol, Dot, and Dot Density maps',
			color: '#728472'
		}
	];

	const PATTERN_MAP: Record<string, string> = {
		Illustrations: 'url(#hatch-illust)',
		Charts: 'url(#hatch-stats)',
		Maps: 'url(#hatch-maps)'
	};

	const BUCKET_MAP: Record<string, string> = {
		Illustration: 'Illustrations',
		Pictogram: 'Illustrations',
		Organogram: 'Illustrations',
		Photography: 'Illustrations',
		Table: 'Illustrations',
		'Bar Chart': 'Charts',
		'Pie Chart': 'Charts',
		'Line Chart': 'Charts',
		'Stacked Bar Chart': 'Charts',
		'Pyramid Chart': 'Charts',
		'Radial Chart': 'Charts',
		'Bubble Chart': 'Charts',
		'Waffle Chart': 'Charts',
		'Choropleth Map': 'Maps',
		'Line Map': 'Maps',
		'Symbol Map': 'Maps',
		'Dot Map': 'Maps',
		'Dot Density Map': 'Maps'
	};

	const LEFT_LABEL_STATES = new Set([
		'Haryana',
		'Punjab',
		'Assam',
		'Chandigarh',
		'Jammu & Kashmir',
		'Kerala'
	]);

	let LEGEND = $derived(
		isMobile ? { x: 5, baseY: 85, segH: 28 } : { x: 230, baseY: 240, segH: 19.5 }
	);

	// Aggregate per-state figure counts from the raw CSV
	const STATE_DATA: Record<string, { total: number; types: Record<string, number> }> = {};

	for (const row of rawData) {
		if (String(row.remove).toLowerCase() === 'true') continue;
		const st = row.state?.trim(),
			cat = row.category?.trim();
		if (!st || !cat) continue;
		if (!STATE_DATA[st]) STATE_DATA[st] = { total: 0, types: {} };
		STATE_DATA[st].total += 1;
		STATE_DATA[st].types[cat] = (STATE_DATA[st].types[cat] || 0) + 1;
	}

	function getBucketCounts(types: Record<string, number>) {
		const counts: Record<string, number> = {
			Illustrations: 0,
			Charts: 0,
			Maps: 0
		};
		for (const [t, c] of Object.entries(types)) {
			const b = BUCKET_MAP[t];
			if (b) counts[b] += c;
		}
		return counts;
	}

	const maxTotal = Math.max(1, ...Object.values(STATE_DATA).map((d) => d.total));
	let BAR_W = $derived(isMobile ? 15 : 7);
	let BAR_MAX_H = $derived(isMobile ? 50 : 40);

	// Manual nudges to keep bars from overlapping in crowded regions
	let STATE_OFFSETS = $derived<Record<string, { dx: number; dy: number }>>(
		isMobile
			? {
					Haryana: { dx: -14, dy: 8 },
					Punjab: { dx: -16, dy: -6 },
					Chandigarh: { dx: -18, dy: -18 },
					'Himachal Pradesh': { dx: 0, dy: 8 },
					Uttarakhand: { dx: 14, dy: 4 },
					// Delhi: { dx: 0, dy: 16 },
					Sikkim: { dx: 0, dy: -10 },
					Tripura: { dx: -12, dy: 6 },
					'Arunachal Pradesh': { dx: 10, dy: -10 },
					Assam: { dx: -10, dy: -10 },
					Mizoram: { dx: 10, dy: 10 },
					'Goa, Daman and Diu': { dx: -5, dy: 5 }
				}
			: {
					Haryana: { dx: -8, dy: 6 },
					Punjab: { dx: -10, dy: -4 },
					Chandigarh: { dx: -12, dy: -12 },
					'Himachal Pradesh': { dx: 10, dy: -8 },
					Uttarakhand: { dx: 10, dy: 3 },
					Delhi: { dx: 0, dy: 0 },
					Sikkim: { dx: 0, dy: -6 },
					Maharashtra: { dx: 0, dy: -10 },
					Tripura: { dx: -8, dy: 4 }
				}
	);

	function makeBar(cx: number, cy: number, types: Record<string, number>) {
		const counts = getBucketCounts(types);
		let y = cy + 10;
		const items: any[] = [];
		for (const cat of MACRO_CATEGORIES) {
			const c = counts[cat.name] || 0;
			if (c > 0) {
				const h = (c / maxTotal) * BAR_MAX_H;
				y -= h;
				items.push({ ...cat, x: cx - BAR_W / 2, y, w: BAR_W, h });
			}
		}
		return items;
	}

	function getBarData(item: StateContext) {
		const offset = STATE_OFFSETS[item.name] || { dx: 0, dy: 0 };
		const cx = item.centroid[0] + offset.dx;
		const cy = item.centroid[1] + offset.dy;
		const data = STATE_DATA[item.name];
		return {
			cx,
			cy,
			baseCx: item.centroid[0],
			baseCy: item.centroid[1],
			blocks: data ? makeBar(cx, cy, data.types) : [],
			total: data?.total ?? 0,
			hasData: !!data,
			hasOffset: offset.dx !== 0 || offset.dy !== 0
		};
	}

	const isAN = (f: any) => f.properties.ST_ID === 'IN-AN';
	const isLD = (f: any) => f.properties.ST_ID === 'IN-LD';
	const isGA = (f: any) => f.properties.ST_ID === 'IN-GA';
	const isDL = (f: any) => f.properties.ST_ID === 'IN-DL';
	const isNE = (f: any) =>
		['IN-AR', 'IN-AS', 'IN-ML', 'IN-NL', 'IN-MN', 'IN-MZ', 'IN-TR', 'IN-SK'].includes(
			f.properties.ST_ID
		);

	let mainlandExtent = $derived<Extent>(
		isMobile
			? [
					[0, 80],
					[420, svgH - 10]
				]
			: [
					[5, 0],
					[275, 285]
				]
	);

	let INSETS = $derived<InsetConfig[]>([
		{
			id: 'ne',
			title: 'Northeast',
			shape: 'rect',
			filter: isNE,
			box: isMobile ? { x: 119, y: 1, w: 180, h: 180 } : { x: 159, y: 1, w: 140, h: 140 },
			connector: !isMobile
				? (src, dest) => `
				M ${src.x} ${src.y + src.h}
				L ${dest.x} ${dest.y + dest.h}
				M ${src.x + src.w} ${src.y + src.h}
				L ${dest.x + dest.w} ${dest.y + dest.h}
			`
				: 'auto'
		},
		{
			id: 'ga',
			title: 'Goa',
			shape: 'rect',
			filter: isGA,
			box: isMobile ? { x: 5, y: 420, w: 45, h: 60 } : { x: 1, y: 165, w: 40, h: 55 }
		},
		{
			id: 'dl',
			title: 'Delhi',
			shape: 'rect',
			filter: isDL,
			box: isMobile ? { x: 5, y: 190, w: 45, h: 65 } : { x: 1, y: 55, w: 35, h: 40 }
		},
		{
			id: 'an',
			title: 'A & N',
			shape: 'circle',
			filter: isAN,
			name: 'Andaman & Nicobar Island',
			cx: isMobile ? 250 : 180,
			cy: isMobile ? svgH - 40 : 250,
			r: 8
		},
		{
			id: 'ld',
			title: 'Lakshadweep',
			shape: 'circle',
			filter: isLD,
			name: 'Lakshadweep',
			cx: 40,
			cy: isMobile ? svgH - 40 : 260,
			r: 8
		}
	]);

	let hoveredState = $state<string | null>(null);
	let tipX = $state(0),
		tipY = $state(0);

	let svgEl = $state<SVGSVGElement | null>(null);

	// Quadtree for nearest-bar hover detection
	type BarPoint = { name: string; cx: number; cy: number };

	function buildQuadtree(items: StateContext[]) {
		const points: BarPoint[] = [];
		for (const item of items) {
			if (!STATE_DATA[item.name]) continue;
			const { cx, cy } = getBarData(item);
			points.push({ name: item.name, cx, cy });
		}
		return quadtree<BarPoint>()
			.x((d) => d.cx)
			.y((d) => d.cy)
			.addAll(points);
	}

	// Convert a client-space pointer position to SVG viewBox coordinates
	function clientToSvg(el: SVGSVGElement, clientX: number, clientY: number) {
		const ctm = el.getScreenCTM();
		if (!ctm) return null;
		const inv = ctm.inverse();
		const pt = new DOMPoint(clientX, clientY).matrixTransform(inv);
		return { x: pt.x, y: pt.y };
	}

	// Search radius in SVG units — large enough to snap comfortably across the gap
	const SNAP_RADIUS = $derived(isMobile ? 22 : 14);

	let qt: ReturnType<typeof buildQuadtree> | null = null;

	function initQuadtree(items: StateContext[]): true {
		qt = buildQuadtree(items);
		return true;
	}

	function onSvgMove(e: PointerEvent, qtInstance: ReturnType<typeof buildQuadtree>) {
		if (e.pointerType === 'touch' || !svgEl || !qtInstance) return;

		tipX = e.clientX;
		tipY = e.clientY;

		const svgPt = clientToSvg(svgEl, e.clientX, e.clientY);
		if (!svgPt) return;

		const nearest = qtInstance.find(svgPt.x, svgPt.y, SNAP_RADIUS);
		hoveredState = nearest?.name ?? null;
	}

	function onSvgLeave(e: PointerEvent) {
		if (e.pointerType === 'touch') return;
		hoveredState = null;
	}

	let hoveredData = $derived(hoveredState ? STATE_DATA[hoveredState] : null);
</script>

{#snippet barGroup(item: StateContext, hideLabel: boolean)}
	{@const bar = getBarData(item)}
	{#if bar.blocks.length > 0}
		{@const labelLeft = LEFT_LABEL_STATES.has(item.name)}
		{@const dx = labelLeft ? -1.5 : 1.5}
		{@const dy =
			isMobile && item.name === 'Chandigarh' ? -7 : isMobile && item.name === 'Delhi' ? 5 : 0}
		{@const labelX = bar.cx + (labelLeft ? -BAR_W / 2 : BAR_W / 2) + dx}
		{@const labelY = bar.blocks[0].y + dy}
		{@const anchor = labelLeft ? 'end' : 'start'}

		{#if bar.hasData && bar.hasOffset}
			<line
				x1={bar.baseCx}
				y1={bar.baseCy}
				x2={bar.cx}
				y2={bar.cy}
				class="pointer-events-none stroke-foreground/40 stroke-[0.4px] [stroke-dasharray:1_1]"
			/>
		{/if}

		<g class="pointer-events-none" role="img" aria-label={item.name}>
			{#each bar.blocks as b}
				<rect
					x={b.x}
					y={b.y}
					width={b.w}
					height={b.h}
					fill={b.color}
					stroke="var(--foreground)"
					stroke-width="0.2"
				/>
				<rect
					x={b.x}
					y={b.y}
					width={b.w}
					height={b.h}
					fill={PATTERN_MAP[b.name]}
					class="pointer-events-none"
				/>
			{/each}
			<g class="pointer-events-none">
				<text
					x={labelX}
					y={labelY}
					text-anchor={anchor}
					dominant-baseline="auto"
					font-size={isMobile ? 10 : 6.5}
					stroke="var(--background)"
					stroke-width={isMobile ? 1.5 : 1}
					class="fill-foreground font-sans font-bold [paint-order:stroke_fill]">{bar.total}</text
				>
				{#if item.name && !hideLabel}
					<text
						x={bar.cx}
						y={bar.cy + 12}
						text-anchor="middle"
						dominant-baseline="hanging"
						font-size={isMobile ? 8.5 : 5}
						stroke="var(--background)"
						stroke-width={isMobile ? 1.2 : 0.9}
						class="fill-foreground/90 font-sans font-bold tracking-tighter [paint-order:stroke_fill]"
						>{item.name}</text
					>
				{/if}
			</g>
		</g>
	{/if}
{/snippet}

<div class="relative mx-auto w-full max-w-3xl px-4">
	<header class="content-width mx-auto mb-10 text-center">
		<h2
			class="font-heading-rough text-2xl font-bold tracking-tight text-balance uppercase sm:text-3xl"
			style="line-height: 1.1;"
		>
			States and their visuals
		</h2>
		<p class="mx-auto mt-4 max-w-md font-sans text-sm leading-relaxed text-muted-foreground">
			The count of illustrations, charts, and maps used in that state's Portrait of Population
			booklet (1971 and 1981)
		</p>
	</header>

	<IndiaMap
		{mainlandExtent}
		viewBoxHeight={svgH}
		insets={INSETS}
		excludeFromMainland={[isAN, isLD]}
	>
		{#snippet children(map)}
			{@const currentQt = buildQuadtree([
				...map.mainlandItems.filter((item) => !item.isInsetSource),
				...map.rectInsets.flatMap((inset) => inset.items),
				...map.circleInsets.map((inset) => ({
					name: inset.config.name,
					feature: {} as any,
					path: null,
					centroid: [inset.config.cx, inset.config.cy] as [number, number],
					region: inset.config.id,
					key: inset.config.id,
					isInsetSource: false
				}))
			])}

			<svg
				bind:this={svgEl}
				class="block w-full"
				viewBox="0 0 300 {svgH}"
				preserveAspectRatio="xMidYMid meet"
				role="img"
				aria-label="Map of India showing visualization types..."
				onpointermove={(e) => onSvgMove(e, currentQt)}
				onpointerleave={onSvgLeave}
			>
				<defs>
					{#each map.rectInsets as inset}
						<clipPath id="ctm-clip-{inset.config.id}">
							<rect
								x={inset.config.box.x}
								y={inset.config.box.y}
								width={inset.config.box.w}
								height={inset.config.box.h}
							/>
						</clipPath>
					{/each}

					<pattern
						id="hatch-illust"
						width="1"
						height="1"
						patternUnits="userSpaceOnUse"
						patternTransform="rotate(45)"
					>
						<line x1="0" y1="0" x2="0" y2="4" stroke="white" stroke-width="1" opacity="0.4" />
					</pattern>
					<pattern id="hatch-stats" width="2" height="2" patternUnits="userSpaceOnUse">
						<path d="M 4 0 L 0 0 0 4" fill="none" stroke="white" stroke-width="0.4" opacity="0.4" />
					</pattern>
					<pattern id="hatch-maps" width="1" height="1" patternUnits="userSpaceOnUse">
						<circle cx="1" cy="1" r="0.5" fill="white" opacity="0.5" />
					</pattern>
				</defs>

				<!-- State outlines — inset sources are dimmed since they're shown in detail elsewhere -->
				<g class="pointer-events-none">
					{#each map.mainlandItems as item (item.key)}
						<path
							d={item.path}
							class={item.isInsetSource
								? 'fill-foreground/[0.03] stroke-foreground/40 stroke-[0.8px]'
								: STATE_DATA[item.name]
									? hoveredState === item.name
										? 'fill-foreground/35 stroke-foreground/70 stroke-[0.3px]'
										: 'fill-foreground/20 stroke-foreground/60 stroke-[0.2px]'
									: 'fill-foreground/[0.04] stroke-foreground/30 stroke-[0.6px]'}
							stroke-linejoin="round"
							stroke-linecap="round"
						/>
					{/each}
				</g>

				<!-- Stacked bars on each mainland state centroid -->
				{#each map.mainlandItems as item (item.key)}
					{#if !item.isInsetSource}
						{@render barGroup(item, false)}
					{/if}
				{/each}
				{#if map.mainlandItems.length >= 0}
					{@const _qtInit = initQuadtree([
						...map.mainlandItems.filter((item) => !item.isInsetSource),
						...map.rectInsets.flatMap((inset) => inset.items),
						...map.circleInsets.map((inset) => ({
							name: inset.config.name,
							feature: {} as any,
							path: null,
							centroid: [inset.config.cx, inset.config.cy] as [number, number],
							region: inset.config.id,
							key: inset.config.id,
							isInsetSource: false
						}))
					])}
				{/if}

				<!-- Zoomed-in inset panels for small regions -->
				{#each map.rectInsets as inset (inset.config.id)}
					{@const box = inset.config.box}

					{#if inset.connector}
						<rect
							x={inset.connector.sourceBox.x}
							y={inset.connector.sourceBox.y}
							width={inset.connector.sourceBox.w}
							height={inset.connector.sourceBox.h}
							class="pointer-events-none fill-none stroke-foreground stroke-[0.4px] [stroke-dasharray:1_1]"
						/>
						<path
							d={inset.connector.connPath}
							class="pointer-events-none fill-none stroke-foreground/85 stroke-[0.4px] [stroke-dasharray:1.5_1] [stroke-linecap:round] [stroke-linejoin:round]"
						/>
					{/if}

					<rect
						x={box.x}
						y={box.y}
						width={box.w}
						height={box.h}
						class="pointer-events-none fill-[#E6DECE] stroke-foreground stroke-[0.2px]"
					/>
					<text
						x={box.x + box.w / 2}
						y={box.y + 8}
						text-anchor="middle"
						dominant-baseline="middle"
						font-size={isMobile ? 8 : 6}
						stroke="var(--background)"
						stroke-width="1.5"
						class="pointer-events-none fill-foreground font-sans font-extrabold tracking-wide uppercase [paint-order:stroke_fill]"
					>
						{inset.config.title}
					</text>

					<g clip-path="url(#ctm-clip-{inset.config.id})" class="pointer-events-none">
						{#each inset.items as item (item.key)}
							<path
								d={item.path}
								class={hoveredState === item.name
									? 'fill-foreground/35 stroke-foreground/50 stroke-[0.5px]'
									: 'fill-foreground/25 stroke-foreground/25 stroke-[0.5px]'}
							/>
						{/each}
					</g>

					<g clip-path="url(#ctm-clip-{inset.config.id})">
						{#each inset.items as item (item.key)}
							{@render barGroup(item, inset.config.id !== 'ne')}
						{/each}
					</g>
				{/each}

				<!-- Island territories shown as simple circles -->
				{#each map.circleInsets as inset (inset.config.id)}
					<circle
						cx={inset.config.cx}
						cy={inset.config.cy}
						r={inset.config.r}
						class="pointer-events-none fill-[#E6DECE] stroke-foreground/30 stroke-[0.5px]"
					/>
					{@render barGroup(
						{
							name: inset.config.name,
							feature: {} as any,
							path: null,
							centroid: [inset.config.cx, inset.config.cy],
							region: inset.config.id,
							key: inset.config.id,
							isInsetSource: false
						},
						false
					)}
				{/each}

				{#each MACRO_CATEGORIES as cat, i}
					{@const segY = LEGEND.baseY - (MACRO_CATEGORIES.length - i) * LEGEND.segH}
					<rect x={LEGEND.x} y={segY} width={BAR_W} height={LEGEND.segH} fill={cat.color} />
					<rect
						x={LEGEND.x}
						y={segY}
						width={BAR_W}
						height={LEGEND.segH}
						stroke="var(--color-background)"
						stroke-width={0.3}
						fill={PATTERN_MAP[cat.name]}
					/>
					<foreignObject
						x={LEGEND.x + BAR_W + 3}
						y={segY - LEGEND.segH / 2}
						width={isMobile ? 100 : 50}
						height={LEGEND.segH * 2}
						class="pointer-events-none"
					>
						<div
							xmlns="http://www.w3.org/1999/xhtml"
							class="flex h-full flex-col justify-center font-sans"
						>
							<span class="leading-royal text-[9px] text-foreground md:text-[5px]">
								{cat.name}
							</span>
						</div>
					</foreignObject>
				{/each}
			</svg>
		{/snippet}
	</IndiaMap>
</div>

{#if hoveredState && hoveredData}
	{@const counts = getBucketCounts(hoveredData.types)}
	<div
		class="pointer-events-none fixed z-50 border border-foreground/55 bg-background px-3 pt-2.5 pb-3 shadow-sm"
		style="left: {tipX + 14}px; top: {tipY - 36}px; min-width: 148px;"
	>
		<p class="text-[10px]text-foreground mb-0.5 font-heading uppercase">
			{hoveredState}
		</p>
		<p class="mb-2.5 font-sans text-xs text-foreground/80">
			{hoveredData.total} figures
		</p>
		<div class="space-y-1">
			{#each MACRO_CATEGORIES as cat}
				{#if counts[cat.name] > 0}
					<div class="flex items-baseline gap-1.5">
						<div class="mt-px size-2 shrink-0 self-center" style="background:{cat.color}"></div>
						<span
							class="tip-dotleader min-w-0 flex-1 overflow-hidden font-sans text-[10px] whitespace-nowrap"
							aria-hidden="true">{cat.name}</span
						>
						<span class="font-sans text-[10px] text-foreground tabular-nums"
							>{counts[cat.name]}</span
						>
					</div>
				{/if}
			{/each}
		</div>
	</div>
{/if}
