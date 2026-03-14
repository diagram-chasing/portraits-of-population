<script lang="ts">
	import * as d3 from 'd3';
	import india from './india.json';
	import rawData from '$lib/assets/figures/metadata.csv';

	let windowWidth = $state(1024);
	let isMobile = $derived(windowWidth < 640);
	let svgH = $derived(isMobile ? 600 : 300);

	const MACRO_CATEGORIES = [
		{
			name: 'Illustrations & Diagrams',
			desc: 'Illustrations, Pictograms, Organograms, Photography, Tables',
			color: '#D05A32'
		},
		{
			name: 'Statistical Charts',
			desc: 'Bar, Pie, Line, Pyramid, Radial, Bubble, and Waffle charts',
			color: '#4B6577'
		},
		{
			name: 'Thematic Maps',
			desc: 'Choropleth, Line, Symbol, Dot, and Dot Density maps',
			color: '#728472'
		}
	];

	const BUCKET_MAP: Record<string, string> = {
		Illustration: 'Illustrations & Diagrams',
		Pictogram: 'Illustrations & Diagrams',
		Organogram: 'Illustrations & Diagrams',
		Photography: 'Illustrations & Diagrams',
		Table: 'Illustrations & Diagrams',
		'Bar Chart': 'Statistical Charts',
		'Pie Chart': 'Statistical Charts',
		'Line Chart': 'Statistical Charts',
		'Stacked Bar Chart': 'Statistical Charts',
		'Pyramid Chart': 'Statistical Charts',
		'Radial Chart': 'Statistical Charts',
		'Bubble Chart': 'Statistical Charts',
		'Waffle Chart': 'Statistical Charts',
		'Choropleth Map': 'Thematic Maps',
		'Line Map': 'Thematic Maps',
		'Symbol Map': 'Thematic Maps',
		'Dot Map': 'Thematic Maps',
		'Dot Density Map': 'Thematic Maps'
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
		isMobile ? { x: 15, baseY: 85, segH: 28 } : { x: 230, baseY: 240, segH: 19.5 }
	);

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
			'Illustrations & Diagrams': 0,
			'Statistical Charts': 0,
			'Thematic Maps': 0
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

	function makeItem(name: string, cx: number, cy: number) {
		const data = STATE_DATA[name];
		return {
			name,
			cx,
			cy,
			blocks: data && !isNaN(cx) ? makeBar(cx, cy, data.types) : [],
			total: data?.total ?? 0
		};
	}

	const nameMap: Record<string, string> = {
		Goa: 'Goa, Daman and Diu',
		'NCT of Delhi': 'Delhi',
		'Nct Of Delhi': 'Delhi'
	};

	const STATE_ABBR: Record<string, string> = {
		'Andhra Pradesh': 'AP',
		'Arunachal Pradesh': 'AR',
		Assam: 'AS',
		Bihar: 'BR',
		Chandigarh: 'CH',
		Chhattisgarh: 'CG',
		Delhi: 'DL',
		'Goa, Daman and Diu': 'GA',
		Gujarat: 'GJ',
		Haryana: 'HR',
		'Himachal Pradesh': 'HP',
		'Jammu & Kashmir': 'JK',
		Jharkhand: 'JH',
		Karnataka: 'KA',
		Kerala: 'KL',
		'Madhya Pradesh': 'MP',
		Maharashtra: 'MH',
		Manipur: 'MN',
		Meghalaya: 'ML',
		Mizoram: 'MZ',
		Nagaland: 'NL',
		Odisha: 'OD',
		Orissa: 'OR',
		Pondicherry: 'PY',
		Punjab: 'PB',
		Rajasthan: 'RJ',
		Sikkim: 'SK',
		'Tamil Nadu': 'TN',
		Telangana: 'TS',
		Tripura: 'TR',
		'Uttar Pradesh': 'UP',
		Uttarakhand: 'UK',
		'West Bengal': 'WB',
		'Andaman & Nicobar Island': 'AN',
		Lakshadweep: 'LD'
	};
	const stateName = (n: string) => nameMap[n] ?? n;

	const isAN = (f: any) => f.properties.ST_ID === 'IN-AN';
	const isLD = (f: any) => f.properties.ST_ID === 'IN-LD';
	const isGA = (f: any) => f.properties.ST_ID === 'IN-GA';
	const isDL = (f: any) => f.properties.ST_ID === 'IN-DL';
	const isNE = (f: any) =>
		['IN-AR', 'IN-AS', 'IN-ML', 'IN-NL', 'IN-MN', 'IN-MZ', 'IN-TR', 'IN-SK'].includes(
			f.properties.ST_ID
		);

	// Geographic Regions
	let validFeatures = $derived((india as any).features.filter((f: any) => f.geometry));
	let mainlandFeatures = $derived(validFeatures.filter((f: any) => !isAN(f) && !isLD(f)));
	let neFeatures = $derived(validFeatures.filter(isNE));
	let gaFeatures = $derived(validFeatures.filter(isGA));
	let dlFeatures = $derived(validFeatures.filter(isDL));

	// Layout Boxes
	let NE_BOX = $derived(
		isMobile ? { x: 130, y: 5, w: 170, h: 170 } : { x: 159, y: 1, w: 140, h: 140 }
	);
	let GA_BOX = $derived(isMobile ? { x: 5, y: 420, w: 45, h: 60 } : { x: 1, y: 165, w: 40, h: 55 });
	let DL_BOX = $derived(isMobile ? { x: 5, y: 120, w: 45, h: 65 } : { x: 1, y: 25, w: 35, h: 40 });

	let AN = $derived(
		isMobile
			? { cx: 250, cy: svgH - 40, r: 8, name: 'Andaman & Nicobar Island', label: 'A & N' }
			: { cx: 180, cy: 250, r: 8, name: 'Andaman & Nicobar Island', label: 'A & N' }
	);
	let LD = $derived(
		isMobile
			? { cx: 40, cy: svgH - 40, r: 8, name: 'Lakshadweep', label: 'LD' }
			: { cx: 40, cy: 260, r: 8, name: 'Lakshadweep', label: 'LD' }
	);

	// --- DRY Helpers ---
	function createMapProj(extent: [[number, number], [number, number]], features: any[]) {
		const proj = d3
			.geoIdentity()
			.reflectY(true)
			.fitExtent(extent, { type: 'FeatureCollection', features } as any);
		return d3.geoPath(proj);
	}

	function createConn(features: any[], destBox: any, pathFn: (sb: any, box: any) => string) {
		if (!features.length) return null;
		try {
			const [[x0, y0], [x1, y1]] = pathMain.bounds({ type: 'FeatureCollection', features } as any);
			const sb = { x: x0 - 2, y: y0 - 2, w: x1 - x0 + 4, h: y1 - y0 + 4 };
			return { sourceBox: sb, connPath: pathFn(sb, destBox) };
		} catch {
			return null;
		}
	}

	// Paths & Projects
	let pathMain = $derived(
		createMapProj(
			isMobile
				? [
						[0, 80],
						[420, svgH - 10]
					]
				: [
						[5, 0],
						[275, 285]
					],
			mainlandFeatures
		)
	);
	let nePathGen = $derived(
		createMapProj(
			[
				[NE_BOX.x + 5, NE_BOX.y + 18],
				[NE_BOX.x + NE_BOX.w - 3, NE_BOX.y + NE_BOX.h - 3]
			],
			neFeatures
		)
	);
	let gaPathGen = $derived(
		createMapProj(
			[
				[GA_BOX.x + 4, GA_BOX.y + 16],
				[GA_BOX.x + GA_BOX.w - 3, GA_BOX.y + GA_BOX.h - 3]
			],
			gaFeatures
		)
	);
	let dlPathGen = $derived(
		createMapProj(
			[
				[DL_BOX.x + 4, DL_BOX.y + 16],
				[DL_BOX.x + DL_BOX.w - 3, DL_BOX.y + DL_BOX.h - 3]
			],
			dlFeatures
		)
	);

	// Items Generation
	let mainlandItems = $derived(
		mainlandFeatures.map((f: any, i: number) => {
			const name = stateName(f.properties.ST_NM);
			const ne = isNE(f);
			const ga = isGA(f);
			const dl = isDL(f);
			const [cx, cy] = pathMain.centroid(f as any);
			return {
				...makeItem(ne || ga || dl ? '' : name, cx, cy),
				name,
				path: pathMain(f as any),
				key: `m-${i}`,
				isNE: ne,
				isDL: dl,
				hasData: !!STATE_DATA[name]
			};
		})
	);

	let neItems = $derived(
		neFeatures.map((f: any, i: number) => {
			const name = stateName(f.properties.ST_NM);
			const [cx, cy] = nePathGen.centroid(f as any);
			return { ...makeItem(name, cx, cy), path: nePathGen(f as any), key: `ne-${i}` };
		})
	);

	let gaPaths = $derived(
		gaFeatures.map((f: any, i: number) => ({ path: gaPathGen(f as any), key: `ga-${i}` }))
	);
	let goaItem = $derived(
		makeItem('Goa, Daman and Diu', GA_BOX.x + GA_BOX.w / 2, GA_BOX.y + GA_BOX.h / 2 + 7)
	);
	let dlPaths = $derived(
		dlFeatures.map((f: any, i: number) => ({ path: dlPathGen(f as any), key: `dl-${i}` }))
	);
	let delhiItem = $derived(makeItem('Delhi', DL_BOX.x + DL_BOX.w / 2, DL_BOX.y + DL_BOX.h / 2 + 7));

	let anItem = $derived(makeItem(AN.name, AN.cx, AN.cy));
	let ldItem = $derived(makeItem(LD.name, LD.cx, LD.cy));

	// Connectors
	let neConnector = $derived(
		createConn(
			neFeatures,
			NE_BOX,
			(sb, box) =>
				`M ${sb.x} ${sb.y + sb.h} L ${box.x} ${box.y + box.h} M ${sb.x + sb.w} ${sb.y + sb.h} L ${box.x + box.w} ${box.y + box.h}`
		)
	);
	let gaConnector = $derived(
		createConn(
			gaFeatures,
			GA_BOX,
			(sb, box) =>
				`M ${sb.x + sb.w / 2} ${sb.y} L ${sb.x + sb.w / 2} ${box.y + box.h + 2} L ${box.x + box.w / 2} ${box.y + box.h + 2} L ${box.x + box.w / 2} ${box.y + box.h}`
		)
	);
	let dlConnector = $derived(
		createConn(
			dlFeatures,
			DL_BOX,
			(sb, box) =>
				`M ${sb.x} ${sb.y} L ${box.x + box.w} ${box.y} M ${sb.x} ${sb.y + sb.h} L ${box.x + box.w} ${box.y + box.h}`
		)
	);

	// Interactivity
	let hoveredState = $state<string | null>(null);
	let tipX = $state(0),
		tipY = $state(0);

	function onEnter(e: PointerEvent, name: string) {
		if (e.pointerType === 'touch' || !STATE_DATA[name]) return;
		hoveredState = name;
		tipX = e.clientX;
		tipY = e.clientY;
	}
	function onMove(e: PointerEvent) {
		if (e.pointerType === 'touch' || !hoveredState) return;
		tipX = e.clientX;
		tipY = e.clientY;
	}
	function onLeave(e: PointerEvent) {
		if (e.pointerType === 'touch') return;
		hoveredState = null;
	}

	let hoveredData = $derived(hoveredState ? STATE_DATA[hoveredState] : null);
</script>

<svelte:window bind:innerWidth={windowWidth} />

{#snippet connector(
	conn: { sourceBox: { x: number; y: number; w: number; h: number }; connPath: string } | null
)}
	{#if conn}
		<rect
			x={conn.sourceBox.x}
			y={conn.sourceBox.y}
			width={conn.sourceBox.w}
			height={conn.sourceBox.h}
			class="pointer-events-none fill-none stroke-foreground/60 stroke-[0.6px] [stroke-dasharray:2_2]"
		/>
		<path
			d={conn.connPath}
			class="pointer-events-none fill-none stroke-foreground/65 stroke-[0.6px] [stroke-dasharray:1.5_1.5]"
		/>
	{/if}
{/snippet}

{#snippet barGroup(item: { name: string; cx: number; cy: number; blocks: any[]; total: number })}
	{#if item.blocks.length > 0}
		{@const labelLeft = LEFT_LABEL_STATES.has(item.name)}
		{@const dx = labelLeft ? -1.5 : 1.5}
		{@const abbr = STATE_ABBR[item.name]}
		{@const dy =
			isMobile && item.name === 'Chandigarh' ? -7 : isMobile && item.name === 'Delhi' ? 5 : 0}

		{@const labelX = item.cx + (labelLeft ? -BAR_W / 2 : BAR_W / 2) + dx}
		{@const labelY = item.blocks[0].y + dy}
		{@const anchor = labelLeft ? 'end' : 'start'}
		{@const digits = String(item.total).length}
		{@const txtW = digits * 5.2 + 1.5}
		{@const bgX = anchor === 'start' ? labelX - 0.5 : labelX - txtW + 0.5}
		<g
			onpointerenter={(e) => onEnter(e, item.name)}
			onpointermove={onMove}
			onpointerleave={onLeave}
			class="cursor-default"
			role="img"
			aria-label={item.name}
		>
			{#each item.blocks as b}
				<rect
					x={b.x}
					y={b.y}
					width={b.w}
					height={b.h}
					fill={b.color}
					stroke="var(--background)"
					stroke-width="0.3"
				/>
			{/each}
			<g class="pointer-events-none">
				<text
					x={labelX}
					y={labelY}
					text-anchor={anchor}
					dominant-baseline="auto"
					class="fill-foreground font-sans text-[9px] font-bold md:text-[5px]">{item.total}</text
				>
				{#if abbr}
					<text
						x={item.cx}
						y={item.cy + 12}
						text-anchor="middle"
						dominant-baseline="hanging"
						class="fill-foreground/50 font-sans text-[8px] font-medium md:text-[4px]">{abbr}</text
					>
				{/if}
			</g>
		</g>
	{/if}
{/snippet}

{#snippet insetBox(
	box: any,
	id: string,
	label: string,
	textClass: string,
	paths: any[],
	barItems: any[],
	connData: any
)}
	{@render connector(connData)}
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
		class="pointer-events-none fill-foreground font-sans {textClass} font-extrabold tracking-wide uppercase"
	>
		{label}
	</text>
	<g clip-path="url(#{id})" class="pointer-events-none">
		{#each paths as p (p.key)}
			<path d={p.path} class="fill-foreground/25 stroke-foreground/25 stroke-[0.5px]" />
		{/each}
	</g>
	<g clip-path="url(#{id})">
		{#each barItems as item (item.key || item.name)}
			{@render barGroup(item)}
		{/each}
	</g>
{/snippet}

{#snippet islandMap(island: any, item: any)}
	<circle
		cx={island.cx}
		cy={island.cy}
		r={island.r}
		class="pointer-events-none fill-[#E6DECE] stroke-foreground/30 stroke-[0.5px]"
	/>
	{@render barGroup(item)}
	<text
		x={island.cx}
		y={island.cy + island.r + 8}
		text-anchor="middle"
		class="pointer-events-none fill-foreground font-sans text-[6px] font-extrabold tracking-wide uppercase"
	>
		{island.label}
	</text>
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
			The count of illustrations, statistical charts, and maps used in that state's Portrait of
			Population booklet (1971 and 1981)
		</p>
	</header>

	<svg
		class="block w-full border-2 border-double border-border/30 p-8"
		viewBox="0 0 300 {svgH}"
		preserveAspectRatio="xMidYMid meet"
		role="img"
		aria-label="Map of India showing visualization types used per state in the Portrait of Population series"
	>
		<defs>
			<clipPath id="ctm-clip-ne">
				<rect x={NE_BOX.x} y={NE_BOX.y} width={NE_BOX.w} height={NE_BOX.h} />
			</clipPath>
			<clipPath id="ctm-clip-ga">
				<rect x={GA_BOX.x} y={GA_BOX.y} width={GA_BOX.w} height={GA_BOX.h} />
			</clipPath>
			<clipPath id="ctm-clip-dl">
				<rect x={DL_BOX.x} y={DL_BOX.y} width={DL_BOX.w} height={DL_BOX.h} />
			</clipPath>
		</defs>

		<g class="pointer-events-none">
			{#each mainlandItems as item (item.key)}
				<path
					d={item.path}
					class={item.isNE
						? 'fill-foreground/[0.03] stroke-foreground/25 stroke-[0.5px]'
						: item.hasData
							? 'fill-foreground/25 stroke-foreground/25 stroke-[0.5px]'
							: 'fill-foreground/[0.04] stroke-foreground/15 stroke-[0.5px]'}
				/>
			{/each}
		</g>

		{#each mainlandItems as item (item.key)}
			{@render barGroup(item)}
		{/each}

		{@render insetBox(
			NE_BOX,
			'ctm-clip-ne',
			'Northeast',
			'text-[7px]',
			neItems,
			neItems,
			neConnector
		)}
		{@render insetBox(GA_BOX, 'ctm-clip-ga', 'Goa', 'text-[6px]', gaPaths, [goaItem], gaConnector)}
		{@render insetBox(
			DL_BOX,
			'ctm-clip-dl',
			'Delhi',
			'text-[6px]',
			dlPaths,
			[delhiItem],
			dlConnector
		)}

		{@render islandMap(AN, anItem)}
		{@render islandMap(LD, ldItem)}

		{#each MACRO_CATEGORIES as cat, i}
			{@const segY = LEGEND.baseY - (MACRO_CATEGORIES.length - i) * LEGEND.segH}
			<rect
				x={LEGEND.x}
				y={segY}
				width={BAR_W}
				height={LEGEND.segH}
				fill={cat.color}
				stroke="var(--background)"
				stroke-width="0.3"
			/>
			<foreignObject
				x={LEGEND.x + BAR_W + 3}
				y={segY - LEGEND.segH / 2}
				width={isMobile ? 100 : 60}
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
		<rect
			x={LEGEND.x}
			y={LEGEND.baseY - 0.5}
			width={BAR_W * 2}
			height={0.5}
			class="pointer-events-none fill-foreground"
		/>
	</svg>
</div>

{#if hoveredState && hoveredData}
	{@const counts = getBucketCounts(hoveredData.types)}
	<div
		class="pointer-events-none fixed z-50 rounded-md bg-foreground px-3 py-2.5 font-sans shadow-lg"
		style="left: {tipX + 14}px; top: {tipY - 36}px;"
	>
		<div class="mb-1 text-[12px] font-bold text-background">{hoveredState}</div>
		<div class="mb-2 text-[10px] tracking-wider text-background/60 uppercase">
			{hoveredData.total} Total
		</div>
		<div class="space-y-1">
			{#each MACRO_CATEGORIES as cat}
				{#if counts[cat.name] > 0}
					<div class="flex items-center gap-2 text-[11px] text-background/90">
						<div class="h-2 w-2 shrink-0 rounded-[1px]" style="background:{cat.color}"></div>
						<span class="flex-1">{cat.name}</span>
						<span class="font-semibold">{counts[cat.name]}</span>
					</div>
				{/if}
			{/each}
		</div>
	</div>
{/if}
