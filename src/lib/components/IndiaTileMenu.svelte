<script lang="ts">
	import * as d3 from 'd3';
	import india from './india.json';

	type Props = {
		selected?: string | null;
		onselect: (state: string | null) => void;
		geojson?: any;
		height?: string;
		maxWidth?: string;
	};

	let {
		selected = null,
		onselect,
		geojson = india,
		height = 'auto',
		maxWidth = '100%'
	}: Props = $props();

	const AVAILABLE_SET = new Set([
		'Meghalaya',
		'Gujarat',
		'Goa, Daman and Diu',
		'Assam',
		'Jammu & Kashmir',
		'Tamil Nadu',
		'Himachal Pradesh',
		'Nagaland',
		'Chandigarh',
		'Andaman & Nicobar Island',
		'Lakshadweep',
		'Karnataka',
		'Delhi',
		'Sikkim',
		'Andhra Pradesh',
		'Tripura',
		'Odisha',
		'Arunachal Pradesh',
		'Mizoram',
		'Puducherry',
		'Madhya Pradesh',
		'Uttar Pradesh',
		'Haryana',
		'Manipur',
		'Maharashtra',
		'Kerala',
		'Rajasthan'
	]);

	let hoveredState = $state<{ id: string; name: string } | null>(null);
	let mousePos = $state({ x: 0, y: 0 });

	const isAN = (f: any) => f.properties.ST_ID === 'IN-AN';
	const isLD = (f: any) => f.properties.ST_ID === 'IN-LD';
	const isGA = (f: any) => f.properties.ST_ID === 'IN-GA';
	const isNE = (f: any) =>
		['IN-AR', 'IN-AS', 'IN-ML', 'IN-NL', 'IN-MN', 'IN-MZ', 'IN-TR', 'IN-SK'].includes(
			f.properties.ST_ID
		);

	const toggle = (name: string, available: boolean) =>
		available && onselect(selected === name ? null : name);

	const getBoxPoints = (b: any) => [
		{ x: b.x + b.w / 2, y: b.y, dir: 'N' },
		{ x: b.x + b.w / 2, y: b.y + b.h, dir: 'S' },
		{ x: b.x, y: b.y + b.h / 2, dir: 'W' },
		{ x: b.x + b.w, y: b.y + b.h / 2, dir: 'E' }
	];

	const getOptimalConnection = (b1: any, b2: any) => {
		const pts1 = getBoxPoints(b1);
		const pts2 = getBoxPoints(b2);
		let min = Infinity,
			best = [pts1[0], pts2[0]]; // Restored fallback to prevent undefined

		for (const p1 of pts1) {
			for (const p2 of pts2) {
				const d = Math.hypot(p2.x - p1.x, p2.y - p1.y);
				// Math.hypot returns NaN if bounds are invalid, so this safely skips
				if (d < min) {
					min = d;
					best = [p1, p2];
				}
			}
		}
		return best;
	};

	const orthogonalConnector = (p1: any, p2: any) => {
		const isEw1 = ['E', 'W'].includes(p1.dir),
			isEw2 = ['E', 'W'].includes(p2.dir);
		if (isEw1 && isEw2)
			return `M ${p1.x} ${p1.y} L ${p1.x + (p2.x - p1.x) / 2} ${p1.y} L ${p1.x + (p2.x - p1.x) / 2} ${p2.y} L ${p2.x} ${p2.y}`;
		if (!isEw1 && !isEw2)
			return `M ${p1.x} ${p1.y} L ${p1.x} ${p1.y + (p2.y - p1.y) / 2} L ${p2.x} ${p1.y + (p2.y - p1.y) / 2} L ${p2.x} ${p2.y}`;
		return `M ${p1.x} ${p1.y} L ${isEw1 ? p2.x : p1.x} ${isEw1 ? p1.y : p2.y} L ${p2.x} ${p2.y}`;
	};

	let validFeatures = $derived(geojson?.features?.filter((f: any) => f.geometry) || []);
	let mainlandFeatures = $derived(validFeatures.filter((f: any) => !isAN(f) && !isLD(f)));

	let projMain = $derived(
		d3
			.geoIdentity()
			.reflectY(true)
			.fitExtent(
				[
					[0, 10],
					[245, 285]
				],
				{ type: 'FeatureCollection', features: mainlandFeatures } as any
			)
	);
	let pathMain = $derived(d3.geoPath(projMain));

	let mainPaths = $derived(
		mainlandFeatures.map((f: any, i: number) => ({
			id: f.properties.ST_ID || f.properties.ST_NM,
			name: f.properties.ST_NM,
			path: pathMain(f),
			key: `main-${i}`,
			available: AVAILABLE_SET.has(f.properties.ST_NM)
		}))
	);

	let insets = $derived(
		[
			{
				id: 'IN-NE',
				title: 'Northeast',
				shape: 'rect',
				features: validFeatures.filter(isNE),
				box: { x: 153, y: 1, w: 135, h: 135 },
				showSourceBox: true
			},
			{
				id: 'IN-GA',
				title: 'Goa',
				shape: 'rect',
				features: validFeatures.filter(isGA),
				box: { x: 1, y: 180, w: 32, h: 48 },
				showSourceBox: true
			},
			{
				id: 'IN-AN',
				title: 'A & N',
				name: 'Andaman & Nicobar Island',
				shape: 'circle',
				features: validFeatures.filter(isAN),
				cx: 200,
				cy: 248,
				r: 8,
				showSourceBox: true
			},
			{
				id: 'IN-LD',
				title: 'Lakshadweep',
				name: 'Lakshadweep',
				shape: 'circle',
				features: validFeatures.filter(isLD),
				cx: 40,
				cy: 262,
				r: 8,
				showSourceBox: true
			}
		].map((inset: any) => {
			const focusFc = { type: 'FeatureCollection', features: inset.features };
			let paths: any[] = [],
				sourceBox = null,
				connectorPath = null;

			if (inset.shape === 'rect') {
				const proj = d3
					.geoIdentity()
					.reflectY(true)
					.fitExtent(
						[
							[inset.box.x + 5, inset.box.y + 18],
							[inset.box.x + inset.box.w - 3, inset.box.y + inset.box.h - 3]
						],
						focusFc as any
					);
				const pathGen = d3.geoPath(proj);
				const toRender = inset.features;
				paths = toRender.map((f: any, i: number) => ({
					id: f.properties.ST_ID || f.properties.ST_NM,
					name: f.properties.ST_NM,
					path: pathGen(f),
					key: `inset-${inset.id}-${i}`,
					isFocus: inset.features.includes(f),
					available: AVAILABLE_SET.has(f.properties.ST_NM)
				}));
			}

			if (inset.showSourceBox) {
				const [[x0, y0], [x1, y1]] = pathMain.bounds(focusFc as any);
				sourceBox = { x: x0 - 2, y: y0 - 2, w: x1 - x0 + 4, h: y1 - y0 + 4 };
				const targetBox =
					inset.shape === 'circle'
						? { x: inset.cx - inset.r, y: inset.cy - inset.r, w: inset.r * 2, h: inset.r * 2 }
						: inset.box;
				const [p1, p2] = getOptimalConnection(sourceBox, targetBox);
				connectorPath = orthogonalConnector(p1, p2);
			}

			return {
				...inset,
				paths,
				sourceBox,
				connectorPath,
				available: inset.name ? AVAILABLE_SET.has(inset.name) : false
			};
		})
	);

	const handleMousemove = (e: MouseEvent) => {
		mousePos = { x: e.clientX, y: e.clientY };
	};
</script>

{#snippet mapPath(item)}
	{@const active = item.available && selected === item.name}
	{@const dimmed = item.available && selected !== null && !active}

	<path
		d={item.path}
		role={item.available ? 'button' : 'presentation'}
		tabindex={item.available ? '0' : '-1'}
		class="stroke-[0.5px] transition-colors duration-200 outline-none
      {item.isFocus === false ? 'pointer-events-none fill-muted stroke-border/30 opacity-0' : ''}
      {item.available
			? 'cursor-pointer hover:brightness-95 focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2'
			: 'cursor-default opacity-50'}
      {active
			? 'fill-foreground  stroke-[1px]'
			: dimmed || !item.available
				? 'fill-foreground/30 stroke-border/40'
				: 'fill-foreground/30 stroke-border/40'}"
		onclick={() => toggle(item.name, item.available)}
		onkeydown={(e) => e.key === 'Enter' && toggle(item.name, item.available)}
		onmouseenter={() => {
			if (item.isFocus !== false) hoveredState = { id: item.id, name: item.name };
		}}
		onmouseleave={() => (hoveredState = null)}
	>
		<title>{item.name}{!item.available ? ' (No data)' : ''}</title>
	</path>
{/snippet}

<div
	class="relative mx-auto w-full"
	style="max-width: {maxWidth}; height: {height};"
	onmousemove={handleMousemove}
	role="presentation"
>
	<svg
		class="block h-full w-full"
		viewBox="0 0 300 300"
		preserveAspectRatio="xMidYMid meet"
		role="img"
		aria-label="Interactive India Map"
	>
		<defs>
			{#each insets as inset}
				{#if inset.shape === 'rect'}
					<clipPath id="clip-{inset.id}">
						<rect x={inset.box.x} y={inset.box.y} width={inset.box.w} height={inset.box.h} />
					</clipPath>
				{/if}
			{/each}
		</defs>

		{#each insets as inset (inset.id)}
			{#if inset.connectorPath}
				<path
					d={inset.connectorPath}
					class="pointer-events-none fill-none stroke-muted-foreground stroke-1 [stroke-linecap:round] [stroke-linejoin:round]"
				/>
			{/if}
		{/each}

		<g class="mainland">
			{#each mainPaths as item (item.key)}
				{@render mapPath({ ...item, isFocus: true })}
			{/each}
		</g>

		{#each insets as inset (inset.id)}
			<g class="inset-group">
				{#if inset.shape === 'circle'}
					{@const active = inset.available && selected === inset.name}
					{@const dimmed = inset.available && selected !== null && !active}

					<circle
						cx={inset.cx}
						cy={inset.cy}
						r={inset.r}
						role={inset.available ? 'button' : 'presentation'}
						tabindex={inset.available ? '0' : '-1'}
						class="stroke-1 transition-colors duration-200 outline-none
              {inset.available
							? 'cursor-pointer hover:brightness-95 focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2'
							: 'cursor-default opacity-40'}
              {active
							? 'fill-foreground stroke-background stroke-[1px]'
							: dimmed || !inset.available
								? 'fill-muted stroke-border/40'
								: 'fill-secondary stroke-border/40'}"
						onclick={() => toggle(inset.name, inset.available)}
						onkeydown={(e) => e.key === 'Enter' && toggle(inset.name, inset.available)}
						onmouseenter={() => (hoveredState = { id: inset.id, name: inset.name })}
						onmouseleave={() => (hoveredState = null)}
					>
						<title>{inset.name}{!inset.available ? ' (No data)' : ''}</title>
					</circle>
					<text
						x={inset.cx}
						y={inset.cy + inset.r + 12}
						class="pointer-events-none font-sans text-[8px] font-extrabold tracking-wide uppercase dark:fill-slate-300"
						text-anchor="middle">{inset.title}</text
					>
				{:else}
					<rect
						x={inset.box.x}
						y={inset.box.y}
						width={inset.box.w}
						height={inset.box.h}
						class="pointer-events-none fill-card stroke-foreground stroke-[0.5px]"
					/>
					<text
						x={inset.box.x + inset.box.w / 2}
						y={inset.box.y + 10}
						text-anchor="middle"
						dominant-baseline="middle"
						class="pointer-events-none font-sans text-[8px] font-extrabold tracking-wide uppercase dark:fill-slate-300"
					>
						{inset.title}
					</text>

					<g clip-path="url(#clip-{inset.id})">
						{#each inset.paths as item (item.key)}
							{@render mapPath(item)}
						{/each}
					</g>
				{/if}
			</g>
		{/each}
	</svg>

	{#if hoveredState && AVAILABLE_SET.has(hoveredState.name)}
		<div
			class="pointer-events-none fixed z-10 rounded-sm bg-foreground px-2 py-1 font-sans text-[11px] font-semibold text-background shadow-md"
			style="left: {mousePos.x + 10}px; top: {mousePos.y + 10}px;"
		>
			{hoveredState.name}
		</div>
	{/if}
</div>
