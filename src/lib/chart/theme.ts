import type { PlotDefaults } from 'svelteplot/dist/types/index.js';

export const CHART_COLORS = [
	'var(--chart-1)',
	'var(--chart-2)',
	'var(--chart-3)',
	'var(--chart-4)',
	'var(--chart-5)',
	'var(--chart-6)',
	'var(--chart-7)',
	'var(--chart-8)'
] as const;

export const dcThemeDefaults: Partial<PlotDefaults> = {
	height: 320,
	inset: 6,
	locale: 'en-IN',
	categoricalColorScheme: [...CHART_COLORS],
	divergingColorScheme: 'rdbu',
	axis: {
		tickSize: 0,
		tickPadding: 8,
		label: false
	},
	axisX: { anchor: 'bottom', tickSpacing: 80 },
	axisY: { anchor: 'left', tickSpacing: 50 },
	grid: {
		implicit: true,
		stroke: 'var(--border)',
		strokeOpacity: 0.5
	},
	line: { strokeWidth: 2.5, curve: 'catmull-rom' },
	dot: { r: 4, strokeWidth: 1.5 },
	bar: { borderRadius: 2 },
	sortOrdinalDomains: false
};
