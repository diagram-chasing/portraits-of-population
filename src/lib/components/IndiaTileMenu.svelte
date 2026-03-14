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

	// GeoJSON ST_NM → figure state name (where they differ)
	const GEOJSON_NAME_MAP: Record<string, string> = {
		Goa: 'Goa, Daman and Diu',
		'NCT of Delhi': 'Delhi',
		'Nct Of Delhi': 'Delhi'
	};
	const stateName = (geojsonName: string) => GEOJSON_NAME_MAP[geojsonName] ?? geojsonName;

	const isAN = (f: any) => f.properties.ST_ID === 'IN-AN';
	const isLD = (f: any) => f.properties.ST_ID === 'IN-LD';
	const isGA = (f: any) => f.properties.ST_ID === 'IN-GA';
	const isDL = (f: any) => f.properties.ST_ID === 'IN-DL';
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
			best = [pts1[0], pts2[0]];
		for (const p1 of pts1) {
			for (const p2 of pts2) {
				const d = Math.hypot(p2.x - p1.x, p2.y - p1.y);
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
					[5, 0],
					[275, 285]
				],
				{ type: 'FeatureCollection', features: mainlandFeatures } as any
			)
	);
	let pathMain = $derived(d3.geoPath(projMain));

	let mainPaths = $derived(
		mainlandFeatures.map((f: any, i: number) => ({
			id: f.properties.ST_ID || f.properties.ST_NM,
			name: stateName(f.properties.ST_NM),
			path: pathMain(f),
			key: `main-${i}`,
			available: AVAILABLE_SET.has(stateName(f.properties.ST_NM)),
			isMuted: isNE(f)
		}))
	);

	let insets = $derived(
		[
			{
				id: 'IN-NE',
				title: 'Northeast',
				shape: 'rect',
				features: validFeatures.filter(isNE),
				box: { x: 159, y: 1, w: 140, h: 140 },
				showSourceBox: true
			},
			{
				id: 'IN-DL',
				title: 'Delhi',
				shape: 'rect',
				features: validFeatures.filter(isDL),
				box: { x: 1, y: 30, w: 35, h: 40 },
				showSourceBox: true
			},
			{
				id: 'IN-GA',
				title: 'Goa',
				shape: 'rect',
				features: validFeatures.filter(isGA),
				box: { x: 1, y: 180, w: 40, h: 55 },
				showSourceBox: true
			},
			{
				id: 'IN-AN',
				title: 'A & N',
				name: 'Andaman & Nicobar Island',
				shape: 'circle',
				features: validFeatures.filter(isAN),
				cx: 220,
				cy: 260,
				r: 12
			},
			{
				id: 'IN-LD',
				title: 'Lakshadweep',
				name: 'Lakshadweep',
				shape: 'circle',
				features: validFeatures.filter(isLD),
				cx: 40,
				cy: 260,
				r: 12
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
				paths = inset.features.map((f: any, i: number) => ({
					id: f.properties.ST_ID || f.properties.ST_NM,
					name: stateName(f.properties.ST_NM),
					path: pathGen(f),
					key: `inset-${inset.id}-${i}`,
					isFocus: inset.features.includes(f),
					available: AVAILABLE_SET.has(stateName(f.properties.ST_NM))
				}));
			}

			if (inset.showSourceBox) {
				const [[x0, y0], [x1, y1]] = pathMain.bounds(focusFc as any);
				sourceBox = { x: x0 - 2, y: y0 - 2, w: x1 - x0 + 4, h: y1 - y0 + 4 };
				const targetBox =
					inset.shape === 'circle'
						? { x: inset.cx - inset.r, y: inset.cy - inset.r, w: inset.r * 2, h: inset.r * 2 }
						: inset.box;

				if (inset.id === 'IN-NE') {
					connectorPath = `
            M ${sourceBox.x} ${sourceBox.y + sourceBox.h}
            L ${targetBox.x} ${targetBox.y + targetBox.h}
            M ${sourceBox.x + sourceBox.w} ${sourceBox.y + sourceBox.h}
            L ${targetBox.x + targetBox.w} ${targetBox.y + targetBox.h}
          `;
				} else {
					const [p1, p2] = getOptimalConnection(sourceBox, targetBox);
					connectorPath = orthogonalConnector(p1, p2);
				}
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

	// Tooltip state — only shown for mouse (pointerType !== 'touch')
	let hoveredName = $state<string | null>(null);
	let tipX = $state(0);
	let tipY = $state(0);

	function onEnter(e: PointerEvent, name: string) {
		if (e.pointerType === 'touch') return;
		hoveredName = name;
		tipX = e.clientX;
		tipY = e.clientY;
	}
	function onMove(e: PointerEvent) {
		if (e.pointerType === 'touch' || !hoveredName) return;
		tipX = e.clientX;
		tipY = e.clientY;
	}
	function onLeave(e: PointerEvent) {
		if (e.pointerType === 'touch') return;
		hoveredName = null;
	}
</script>

{#snippet mapPath(item)}
	{@const active = item.available && selected === item.name && !item.isMuted}
	{@const interactive = item.available && !item.isMuted && item.isFocus !== false}

	<path
		d={item.path}
		role={interactive ? 'button' : 'presentation'}
		tabindex={interactive ? 0 : -1}
		class="stroke-[0.5px] transition-colors duration-200 outline-none
      {item.isFocus === false
			? 'pointer-events-none opacity-0'
			: item.isMuted
				? 'pointer-events-none fill-foreground/5 stroke-foreground/20'
				: item.available
					? 'cursor-pointer hover:brightness-95 focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 ' +
						(active ? 'fill-foreground stroke-[1px]' : 'fill-foreground/30 stroke-border/40')
					: 'cursor-default fill-foreground/30 stroke-border/40 opacity-50'}"
		onclick={() => !item.isMuted && toggle(item.name, item.available)}
		onkeydown={(e) => !item.isMuted && e.key === 'Enter' && toggle(item.name, item.available)}
		onpointerenter={(e) => interactive && onEnter(e, item.name)}
		onpointermove={onMove}
		onpointerleave={onLeave}
	>
		<title>{item.name}{!item.available ? ' (No data)' : ''}</title>
	</path>
{/snippet}

<div
	class="relative mx-auto w-full"
	style="max-width: {maxWidth}; height: {height};"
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

		<g class="mainland">
			{#each mainPaths as item (item.key)}
				{@render mapPath({ ...item, isFocus: true })}
			{/each}
		</g>

		{#each insets as inset (inset.id)}
			{#if inset.showSourceBox && inset.sourceBox}
				<rect
					x={inset.sourceBox.x}
					y={inset.sourceBox.y}
					width={inset.sourceBox.w}
					height={inset.sourceBox.h}
					class="pointer-events-none fill-none stroke-foreground/40 stroke-[0.75px] [stroke-dasharray:1.5_1.5]"
				/>
			{/if}
			{#if inset.connectorPath}
				<path
					d={inset.connectorPath}
					class="pointer-events-none fill-none stroke-foreground/50 stroke-[0.75px] [stroke-dasharray:2_2] [stroke-linecap:round] [stroke-linejoin:round]"
				/>
			{/if}
		{/each}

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
						tabindex={inset.available ? 0 : -1}
						class="stroke-[0.5px] transition-colors duration-200 outline-none
                {inset.available
							? 'cursor-pointer hover:brightness-95 focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2'
							: 'cursor-default opacity-40'}
                {active
							? 'fill-foreground stroke-background'
							: dimmed || !inset.available
								? 'fill-[#E6DECE] stroke-foreground'
								: 'fill-[#E6DECE] stroke-foreground'}"
						onclick={() => toggle(inset.name, inset.available)}
						onkeydown={(e) => e.key === 'Enter' && toggle(inset.name, inset.available)}
						onpointerenter={(e) => inset.available && onEnter(e, inset.name)}
						onpointermove={onMove}
						onpointerleave={onLeave}
					>
						<title>{inset.name}{!inset.available ? ' (No data)' : ''}</title>
					</circle>
					<text
						x={inset.cx}
						y={inset.cy + inset.r + 14}
						class="pointer-events-none fill-foreground font-sans text-[9px] font-extrabold tracking-wide uppercase"
						text-anchor="middle">{inset.title}</text
					>
				{:else}
					<rect
						x={inset.box.x}
						y={inset.box.y}
						width={inset.box.w}
						height={inset.box.h}
						class="pointer-events-none fill-[#E6DECE] stroke-foreground stroke-[0.5px]"
					/>
					<text
						x={inset.box.x + inset.box.w / 2}
						y={inset.box.y + 8}
						text-anchor="middle"
						dominant-baseline="middle"
						class="pointer-events-none fill-foreground font-sans text-[9px] font-extrabold tracking-wide uppercase"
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
</div>

{#if hoveredName}
	<div
		class="pointer-events-none fixed z-50 rounded-sm bg-foreground px-2 py-1 font-sans text-[11px] font-semibold text-background shadow-md"
		style="left: {tipX + 12}px; top: {tipY - 28}px;"
	>
		{hoveredName}
	</div>
{/if}
