<script lang="ts">
	import type { Snippet } from 'svelte';
	import { setPlotDefaults } from 'svelteplot';
	import { dcThemeDefaults } from '$lib/chart';

	let { children }: { children: Snippet } = $props();

	setPlotDefaults(dcThemeDefaults);
</script>

{@render children()}
