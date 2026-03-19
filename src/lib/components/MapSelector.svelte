<script lang="ts">
	import { IndiaMap, type InsetConfig, type StateContext } from './india-map/index.js';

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
		geojson = undefined,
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

	const isAN = (f: any) => f.properties.ST_ID === 'IN-AN';
	const isLD = (f: any) => f.properties.ST_ID === 'IN-LD';
	const isGA = (f: any) => f.properties.ST_ID === 'IN-GA';
	const isDL = (f: any) => f.properties.ST_ID === 'IN-DL';
	const isNE = (f: any) =>
		['IN-AR', 'IN-AS', 'IN-ML', 'IN-NL', 'IN-MN', 'IN-MZ', 'IN-TR', 'IN-SK'].includes(
			f.properties.ST_ID
		);

	const toggle = (name: string) => {
		if (AVAILABLE_SET.has(name)) onselect(selected === name ? null : name);
	};

	const INSETS: InsetConfig[] = [
		{
			id: 'ne',
			title: 'Northeast',
			shape: 'rect',
			filter: isNE,
			box: { x: 159, y: 1, w: 140, h: 140 },
			connector: (src, dest) => `
				M ${src.x} ${src.y + src.h}
				L ${dest.x} ${dest.y + dest.h}
				M ${src.x + src.w} ${src.y + src.h}
				L ${dest.x + dest.w} ${dest.y + dest.h}
			`
		},
		{
			id: 'dl',
			title: 'Delhi',
			shape: 'rect',
			filter: isDL,
			box: { x: 1, y: 30, w: 35, h: 40 }
		},
		{
			id: 'ga',
			title: 'Goa',
			shape: 'rect',
			filter: isGA,
			box: { x: 1, y: 180, w: 40, h: 55 }
		},
		{
			id: 'an',
			title: 'A & N',
			shape: 'circle',
			filter: isAN,
			name: 'Andaman & Nicobar Island',
			cx: 220,
			cy: 260,
			r: 12
		},
		{
			id: 'ld',
			title: 'Lakshadweep',
			shape: 'circle',
			filter: isLD,
			name: 'Lakshadweep',
			cx: 40,
			cy: 260,
			r: 12
		}
	];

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

	function pathClass(item: StateContext, isFocus: boolean) {
		const available = AVAILABLE_SET.has(item.name);
		const active = available && selected === item.name && isFocus;

		if (!isFocus) return 'pointer-events-none opacity-0';
		if (item.isInsetSource) {
			if (isNE(item.feature)) return 'pointer-events-none fill-foreground/5 stroke-foreground/20';
			if (active) return 'pointer-events-none map-path--active fill-foreground stroke-foreground';
			if (available) return 'pointer-events-none fill-foreground/30 stroke-foreground/30';
			return 'pointer-events-none fill-foreground/20 stroke-foreground/20 opacity-50';
		}
		if (available) {
			return (
				'map-path cursor-pointer focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 ' +
				(active
					? 'map-path--active fill-foreground stroke-foreground'
					: 'fill-foreground/30 stroke-foreground/30')
			);
		}
		return 'cursor-default fill-foreground/20 stroke-foreground/20 opacity-50';
	}
</script>

{#snippet statePathSnippet(item: StateContext, isFocus: boolean)}
	{@const available = AVAILABLE_SET.has(item.name)}
	{@const interactive = available && !item.isInsetSource && isFocus}
	<path
		d={item.path}
		role={interactive ? 'button' : 'presentation'}
		tabindex={interactive ? 0 : -1}
		aria-pressed={interactive ? selected === item.name : undefined}
		class="stroke-[0.5px] transition-colors duration-200 outline-none {pathClass(item, isFocus)}"
		onclick={() => !item.isInsetSource && toggle(item.name)}
		onkeydown={(e) => {
			if (!item.isInsetSource && (e.key === 'Enter' || e.key === ' ')) {
				e.preventDefault();
				toggle(item.name);
			}
		}}
		onpointerenter={(e) => interactive && onEnter(e, item.name)}
		onpointermove={onMove}
		onpointerleave={onLeave}
	>
		<title>{item.name}{!available ? ' (No data)' : ''}</title>
	</path>
{/snippet}

<div
	class="relative mx-auto w-full"
	style="max-width: {maxWidth}; height: {height};"
	role="presentation"
>
	<IndiaMap
		{geojson}
		mainlandExtent={[
			[5, 0],
			[275, 285]
		]}
		insets={INSETS}
		excludeFromMainland={[isAN, isLD]}
	>
		{#snippet children(map)}
			<svg
				class="block h-full w-full"
				viewBox="0 0 300 300"
				preserveAspectRatio="xMidYMid meet"
				role="group"
				aria-label="Filter by Indian state. Select a state to filter figures."
			>
				<defs>
					{#each map.rectInsets as inset}
						<clipPath id="clip-{inset.config.id}">
							<rect
								x={inset.config.box.x}
								y={inset.config.box.y}
								width={inset.config.box.w}
								height={inset.config.box.h}
							/>
						</clipPath>
					{/each}
				</defs>

				<g class="mainland">
					{#each map.mainlandItems as item (item.key)}
						{@render statePathSnippet(item, true)}
					{/each}
				</g>

				{#each map.rectInsets as inset (inset.config.id)}
					{#if inset.connector}
						<rect
							x={inset.connector.sourceBox.x}
							y={inset.connector.sourceBox.y}
							width={inset.connector.sourceBox.w}
							height={inset.connector.sourceBox.h}
							class="pointer-events-none fill-none stroke-foreground/40 stroke-[0.75px] [stroke-dasharray:1.5_1.5]"
						/>
						<path
							d={inset.connector.connPath}
							class="pointer-events-none fill-none stroke-foreground/50 stroke-[0.75px] [stroke-dasharray:2_2] [stroke-linecap:round] [stroke-linejoin:round]"
						/>
					{/if}

					<rect
						x={inset.config.box.x}
						y={inset.config.box.y}
						width={inset.config.box.w}
						height={inset.config.box.h}
						class="pointer-events-none fill-[#E6DECE] stroke-foreground stroke-[0.5px]"
					/>
					<text
						x={inset.config.box.x + inset.config.box.w / 2}
						y={inset.config.box.y + 8}
						text-anchor="middle"
						dominant-baseline="middle"
						class="pointer-events-none fill-foreground font-sans text-[9px] font-extrabold tracking-wide uppercase"
					>
						{inset.config.title}
					</text>
					<g clip-path="url(#clip-{inset.config.id})">
						{#each inset.items as item (item.key)}
							{@render statePathSnippet(item, true)}
						{/each}
					</g>
				{/each}

				{#each map.circleInsets as inset (inset.config.id)}
					{@const active = AVAILABLE_SET.has(inset.config.name) && selected === inset.config.name}
					<circle
						cx={inset.config.cx}
						cy={inset.config.cy}
						r={inset.config.r}
						role={AVAILABLE_SET.has(inset.config.name) ? 'button' : 'presentation'}
						tabindex={AVAILABLE_SET.has(inset.config.name) ? 0 : -1}
						class="stroke-[0.5px] transition-[fill,stroke] duration-150 outline-none
							{AVAILABLE_SET.has(inset.config.name)
							? 'map-circle cursor-pointer focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2'
							: 'cursor-default opacity-40'}
							{active
							? 'map-circle--active fill-foreground stroke-foreground'
							: 'fill-foreground/30 stroke-foreground/30'}"
						onclick={() => toggle(inset.config.name)}
						aria-pressed={AVAILABLE_SET.has(inset.config.name)
							? selected === inset.config.name
							: undefined}
						onkeydown={(e) => {
							if (e.key === 'Enter' || e.key === ' ') {
								e.preventDefault();
								toggle(inset.config.name);
							}
						}}
						onpointerenter={(e) =>
							AVAILABLE_SET.has(inset.config.name) && onEnter(e, inset.config.name)}
						onpointermove={onMove}
						onpointerleave={onLeave}
					>
						<title
							>{inset.config.name}{!AVAILABLE_SET.has(inset.config.name) ? ' (No data)' : ''}</title
						>
					</circle>
					<text
						x={inset.config.cx}
						y={inset.config.cy + inset.config.r + 14}
						class="pointer-events-none fill-foreground font-sans text-[9px] font-extrabold tracking-wide uppercase"
						text-anchor="middle">{inset.config.title}</text
					>
				{/each}
			</svg>
		{/snippet}
	</IndiaMap>
</div>

{#if hoveredName}
	<div
		aria-hidden="true"
		class="pointer-events-none fixed z-50 rounded-sm bg-foreground px-2 py-1 font-sans text-[11px] font-semibold text-background shadow-md"
		style="left: {tipX + 12}px; top: {tipY - 28}px;"
	>
		{hoveredName}
	</div>
{/if}

<style>
	/* Map path states — fill/stroke only, no scale */
	.map-path {
		transition:
			fill 150ms ease,
			stroke 150ms ease;
	}
	.map-path:hover {
		fill: color-mix(in oklch, var(--foreground) 48%, transparent);
		stroke: color-mix(in oklch, var(--foreground) 55%, transparent);
	}
	.map-path:active {
		fill: color-mix(in oklch, var(--foreground) 58%, transparent);
		stroke: color-mix(in oklch, var(--foreground) 65%, transparent);
	}
	.map-path--active {
		fill: var(--foreground);
		stroke: var(--foreground);
	}
	.map-path--active:hover {
		fill: color-mix(in oklch, var(--foreground) 82%, transparent);
		stroke: color-mix(in oklch, var(--foreground) 82%, transparent);
	}
	.map-path--active:active {
		fill: color-mix(in oklch, var(--foreground) 68%, transparent);
		stroke: color-mix(in oklch, var(--foreground) 68%, transparent);
	}

	/* Circle inset states */
	.map-circle {
		transition:
			fill 150ms ease,
			stroke 150ms ease;
	}
	.map-circle:hover {
		fill: color-mix(in oklch, var(--foreground) 48%, transparent);
		stroke: color-mix(in oklch, var(--foreground) 55%, transparent);
	}
	.map-circle:active {
		fill: color-mix(in oklch, var(--foreground) 58%, transparent);
		stroke: color-mix(in oklch, var(--foreground) 65%, transparent);
	}
	.map-circle--active {
		fill: var(--foreground);
		stroke: var(--foreground);
	}
	.map-circle--active:hover {
		fill: color-mix(in oklch, var(--foreground) 82%, transparent);
		stroke: color-mix(in oklch, var(--foreground) 82%, transparent);
	}
	.map-circle--active:active {
		fill: color-mix(in oklch, var(--foreground) 68%, transparent);
		stroke: color-mix(in oklch, var(--foreground) 68%, transparent);
	}
</style>
