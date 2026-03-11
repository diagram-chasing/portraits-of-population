<script lang="ts">
	type Props = {
		selected: string | null;
		onselect: (state: string | null) => void;
	};

	let { selected, onselect }: Props = $props();

	const AVAILABLE_STATES = [
		'Meghalaya',
		'Gujarat',
		'Goa',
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
	];

	// Full India Map
	const TILES: [number, number, string, string, boolean?][] = [
		[3, 0, 'LA', 'Ladakh'],
		[2, 1, 'JK', 'Jammu & Kashmir'],
		[3, 1, 'HP', 'Himachal Pradesh'],
		[1, 2, 'PB', 'Punjab'],
		[2, 2, 'CH', 'Chandigarh'],
		[3, 2, 'UK', 'Uttarakhand'],
		[8, 2, 'AR', 'Arunachal Pradesh'],
		[1, 3, 'RJ', 'Rajasthan'],
		[2, 3, 'HR', 'Haryana'],
		[3, 3, 'DL', 'Delhi'],
		[4, 3, 'UP', 'Uttar Pradesh'],
		[5, 3, 'BR', 'Bihar'],
		[6, 3, 'SK', 'Sikkim'],
		[7, 3, 'AS', 'Assam'],
		[8, 3, 'NL', 'Nagaland'],
		[1, 4, 'GJ', 'Gujarat'],
		[2, 4, 'MP', 'Madhya Pradesh'],
		[3, 4, 'CG', 'Chhattisgarh'],
		[4, 4, 'JH', 'Jharkhand'],
		[5, 4, 'WB', 'West Bengal'],
		[7, 4, 'ML', 'Meghalaya'],
		[8, 4, 'MN', 'Manipur'],
		[1.5, 5, 'DN', 'Dadra & Nagar Haveli and Daman & Diu', true],
		[2, 5, 'MH', 'Maharashtra'],
		[3, 5, 'TG', 'Telangana'],
		[4, 5, 'OD', 'Odisha'],
		[7, 5, 'TR', 'Tripura'],
		[8, 5, 'MZ', 'Mizoram'],
		[2.5, 6, 'GA', 'Goa', true],
		[3, 6, 'KA', 'Karnataka'],
		[4, 6, 'AP', 'Andhra Pradesh'],
		[3, 7, 'KL', 'Kerala'],
		[4, 7, 'TN', 'Tamil Nadu'],
		[5, 6.8, 'PY', 'Puducherry', true],
		[0, 8, 'LD', 'Lakshadweep'],
		[8, 8, 'AN', 'Andaman & Nicobar Island']
	];

	const COLS = 9;
	const ROWS = 9;
	const CELL = 28;
	const GAP = 4;
	const totalW = COLS * (CELL + GAP) - GAP;
	const totalH = ROWS * (CELL + GAP) - GAP;

	function toggle(name: string, available: boolean) {
		if (!available) return;
		onselect(selected === name ? null : name);
	}
</script>

<svg
	viewBox="0 0 {totalW} {totalH}"
	class="w-full max-w-[320px]"
	role="img"
	aria-label="India tile map"
>
	{#each TILES as [col, row, abbr, name, isHalf] (abbr)}
		{@const w = isHalf ? CELL / 2 : CELL}
		{@const h = isHalf ? CELL / 2 : CELL}
		{@const x = col * (CELL + GAP)}
		{@const y = row * (CELL + GAP)}

		{@const available = AVAILABLE_STATES.includes(name)}
		{@const active = available && selected === name}
		{@const dimmed = available && selected !== null && !active}

		<g
			role={available ? 'button' : 'presentation'}
			tabindex={available ? '0' : '-1'}
			class="rounded-sm transition-opacity duration-200 outline-none {available
				? 'cursor-pointer focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2'
				: 'cursor-default opacity-40'}"
			onclick={() => toggle(name, available)}
			onkeydown={(e) => e.key === 'Enter' && toggle(name, available)}
		>
			<title>{name}{!available ? ' (No data)' : ''}</title>
			<rect
				{x}
				{y}
				width={w}
				height={h}
				rx={isHalf ? '1' : '2'}
				class="stroke-1 transition-colors duration-20 {active
					? 'fill-foreground stroke-foreground'
					: dimmed || !available
						? 'fill-muted stroke-transparent'
						: 'fill-secondary stroke-black/20'}"
			/>
			<text
				x={x + w / 2}
				y={y + h / 2 + 1}
				text-anchor="middle"
				dominant-baseline="central"
				class="pointer-events-none font-sans font-semibold transition-colors duration-200 select-none {active
					? 'fill-background'
					: dimmed || !available
						? 'fill-muted-foreground'
						: 'fill-foreground'}"
				style="font-size: {isHalf ? '5.5px' : '8px'}"
			>
				{abbr}
			</text>
		</g>
	{/each}
</svg>
