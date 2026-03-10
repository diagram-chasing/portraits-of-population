<script lang="ts">
	type Props = {
		selected: string | null;
		onselect: (state: string | null) => void;
	};

	let { selected, onselect }: Props = $props();

	// Equal-area tile map grid for Indian states/territories
	// Each entry: [col, row, abbreviation, full name]
	const TILES: [number, number, string, string][] = [
		[2, 0, 'JK', 'Jammu & Kashmir'],
		[2, 1, 'HP', 'Himachal Pradesh'],
		[1, 1, 'PB', 'Punjab'],
		[2, 2, 'HR', 'Haryana'],
		[3, 2, 'DL', 'Delhi'],
		[4, 1, 'UK', 'Uttarakhand'],
		[0, 3, 'RJ', 'Rajasthan'],
		[1, 3, 'UP', 'Uttar Pradesh'],
		[3, 3, 'SK', 'Sikkim'],
		[4, 3, 'AR', 'Arunachal Pradesh'],
		[2, 3, 'MP', 'Madhya Pradesh'],
		[3, 4, 'AS', 'Assam'],
		[4, 4, 'NL', 'Nagaland'],
		[5, 4, 'MN', 'Manipur'],
		[5, 3, 'ML', 'Meghalaya'],
		[4, 5, 'MZ', 'Mizoram'],
		[3, 5, 'TR', 'Tripura'],
		[0, 4, 'GJ', 'Gujarat'],
		[1, 4, 'MH', 'Maharashtra'],
		[2, 4, 'OD', 'Odisha'],
		[0, 5, 'GA', 'Goa'],
		[1, 5, 'KA', 'Karnataka'],
		[2, 5, 'AP', 'Andhra Pradesh'],
		[1, 6, 'KL', 'Kerala'],
		[2, 6, 'TN', 'Tamil Nadu'],
		[3, 6, 'PY', 'Puducherry'],
		[0, 6, 'LD', 'Lakshadweep'],
		[3, 7, 'AN', 'Andaman & Nicobar Island'],
		[1, 2, 'CH', 'Chandigarh'],
	];

	const COLS = 6;
	const ROWS = 8;
	const CELL = 28;
	const GAP = 2;
	const totalW = COLS * (CELL + GAP) - GAP;
	const totalH = ROWS * (CELL + GAP) - GAP;

	function toggle(name: string) {
		onselect(selected === name ? null : name);
	}
</script>

<svg
	viewBox="0 0 {totalW} {totalH}"
	class="w-full max-w-[200px]"
	role="img"
	aria-label="India tile map"
>
	{#each TILES as [col, row, abbr, name] (abbr)}
		{@const x = col * (CELL + GAP)}
		{@const y = row * (CELL + GAP)}
		{@const active = selected === name}
		{@const dimmed = selected !== null && !active}
		<g
			role="button"
			tabindex="0"
			class="cursor-pointer"
			onclick={() => toggle(name)}
			onkeydown={(e) => e.key === 'Enter' && toggle(name)}
		>
			<rect
				{x}
				{y}
				width={CELL}
				height={CELL}
				rx="2"
				class="transition-colors"
				fill={active ? '#2a2520' : dimmed ? '#e8e4df' : '#d5cfc8'}
				stroke={active ? '#2a2520' : 'none'}
				stroke-width="1"
			/>
			<text
				x={x + CELL / 2}
				y={y + CELL / 2 + 1}
				text-anchor="middle"
				dominant-baseline="central"
				class="pointer-events-none select-none font-sans"
				font-size="8"
				font-weight="600"
				fill={active ? '#f8f5f0' : dimmed ? '#a09890' : '#5a5550'}
			>
				{abbr}
			</text>
		</g>
	{/each}
</svg>
