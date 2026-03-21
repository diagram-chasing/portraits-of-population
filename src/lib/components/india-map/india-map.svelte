<script lang="ts" module>
	export type {
		StateContext,
		InsetConfig,
		IslandDef,
		Extent,
		InsetBox,
		ConnectorResult
	} from './geo.js';
	import type { GeoPath, GeoPermissibleObjects } from 'd3-geo';

	export type ResolvedRectInset = {
		config: InsetConfig & { shape: 'rect' };
		features: GeoJSON.Feature[];
		items: StateContext[];
		connector: ConnectorResult | null;
	};

	export type ResolvedCircleInset = {
		config: InsetConfig & { shape: 'circle' };
	};

	/** The fully resolved map data passed to the render snippet. */
	export type MapData = {
		mainlandItems: StateContext[];
		rectInsets: ResolvedRectInset[];
		circleInsets: ResolvedCircleInset[];
		pathMain: GeoPath<unknown, GeoPermissibleObjects>;
	};
</script>

<script lang="ts">
	import type { Snippet } from 'svelte';
	import india from '../../data/india.json';
	import {
		stateName,
		createMapProjection,
		computeConnector,
		buildInsetFeatureSet,
		type InsetConfig,
		type StateContext,
		type Extent,
		type ConnectorResult
	} from './geo.js';

	type Props = {
		geojson?: any;
		viewBoxHeight?: number;
		mainlandExtent: Extent;
		insets?: InsetConfig[];
		excludeFromMainland?: ((f: GeoJSON.Feature) => boolean)[];
		children: Snippet<[MapData]>;
		caption?: Snippet;
	};

	let {
		geojson = india,
		viewBoxHeight = 300,
		mainlandExtent,
		insets = [],
		excludeFromMainland = [],
		children,
		caption
	}: Props = $props();

	let validFeatures: GeoJSON.Feature[] = $derived(
		(geojson as any)?.features?.filter((f: any) => f.geometry) ?? []
	);

	let excludeSet = $derived.by(() => {
		const set = new Set<GeoJSON.Feature>();
		for (const f of validFeatures) {
			for (const pred of excludeFromMainland) {
				if (pred(f)) {
					set.add(f);
					break;
				}
			}
		}
		return set;
	});

	let mainlandFeatures = $derived(validFeatures.filter((f) => !excludeSet.has(f)));
	let insetFeatureSet = $derived(buildInsetFeatureSet(validFeatures, insets));
	let pathMain = $derived(createMapProjection(mainlandExtent, mainlandFeatures));

	let mainlandItems: StateContext[] = $derived(
		mainlandFeatures.map((f: any, i: number) => {
			const name = stateName(f.properties.ST_NM);
			const [cx, cy] = pathMain.centroid(f);
			return {
				name,
				feature: f,
				path: pathMain(f),
				centroid: [cx, cy] as [number, number],
				region: 'mainland',
				key: `m-${i}`,
				isInsetSource: insetFeatureSet.has(f)
			};
		})
	);

	let rectInsets: ResolvedRectInset[] = $derived.by(() =>
		insets
			.filter((c): c is InsetConfig & { shape: 'rect' } => c.shape === 'rect')
			.map((config) => {
				const features = validFeatures.filter(config.filter);
				const pad = config.padding ?? {};
				const box = config.box;
				const extent: Extent = [
					[box.x + (pad.left ?? 5), box.y + (pad.top ?? 18)],
					[box.x + box.w - (pad.right ?? 3), box.y + box.h - (pad.bottom ?? 3)]
				];
				const pathGen = createMapProjection(extent, features);
				const items: StateContext[] = features.map((f: any, i: number) => {
					const name = stateName(f.properties.ST_NM);
					const [cx, cy] = pathGen.centroid(f);
					return {
						name,
						feature: f,
						path: pathGen(f),
						centroid: [cx, cy] as [number, number],
						region: config.id,
						key: `inset-${config.id}-${i}`,
						isInsetSource: false
					};
				});

				const connector = computeConnector(pathMain, features, box, config.connector);
				return { config, features, items, connector };
			})
	);

	let circleInsets: ResolvedCircleInset[] = $derived(
		insets
			.filter((c): c is InsetConfig & { shape: 'circle' } => c.shape === 'circle')
			.map((config) => ({ config }))
	);

	let mapData: MapData = $derived({ mainlandItems, rectInsets, circleInsets, pathMain });
</script>

{@render children(mapData)}
{@render caption?.()}
