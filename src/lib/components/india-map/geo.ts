import { geoIdentity, geoPath } from 'd3-geo';
import type { GeoPath, GeoPermissibleObjects } from 'd3-geo';

export const GEOJSON_NAME_MAP: Record<string, string> = {
	Goa: 'Goa, Daman and Diu',
	'NCT of Delhi': 'Delhi',
	'Nct Of Delhi': 'Delhi'
};

/** Normalises GeoJSON `ST_NM` values to the names used in data files. */
export const stateName = (geojsonName: string) => GEOJSON_NAME_MAP[geojsonName] ?? geojsonName;

export type Extent = [[number, number], [number, number]];
export type InsetBox = { x: number; y: number; w: number; h: number };
export type IslandDef = { cx: number; cy: number; r: number; name: string };
export type FeaturePredicate = (f: GeoJSON.Feature) => boolean;

/**
 * Describes how a geographic region is pulled out into an inset panel.
 * Rect insets get their own projected sub-map; circle insets are simple markers.
 */
export type InsetConfig = {
	id: string;
	title: string;
	filter: FeaturePredicate;
	padding?: { top?: number; right?: number; bottom?: number; left?: number };
} & (
	| {
			shape: 'rect';
			box: InsetBox;
			/** Override the auto-generated connector path between source region and inset box. */
			connector?: 'auto' | ((sourceBox: InsetBox, destBox: InsetBox) => string);
	  }
	| {
			shape: 'circle';
			cx: number;
			cy: number;
			r: number;
			name: string;
	  }
);

export type BoxPoint = { x: number; y: number; dir: 'N' | 'S' | 'E' | 'W' };

export type ConnectorResult = {
	sourceBox: InsetBox;
	connPath: string;
};

/** Everything a consumer needs to render a single state on the map. */
export type StateContext = {
	name: string;
	feature: GeoJSON.Feature;
	path: string | null;
	centroid: [number, number];
	/** `'mainland'` or the inset's `id` */
	region: string;
	key: string;
	/** True when this feature appears on the mainland but is rendered in detail inside an inset. */
	isInsetSource: boolean;
};

/** Fit a `geoIdentity` projection (Y-reflected) to the given extent and return a path generator. */
export function createMapProjection(extent: Extent, features: GeoJSON.Feature[]) {
	const proj = geoIdentity()
		.reflectY(true)
		.fitExtent(extent, { type: 'FeatureCollection', features } as any);
	return geoPath(proj);
}

/** Return the midpoints of each side of a box, tagged with cardinal direction. */
export function getBoxPoints(b: InsetBox): BoxPoint[] {
	return [
		{ x: b.x + b.w / 2, y: b.y, dir: 'N' },
		{ x: b.x + b.w / 2, y: b.y + b.h, dir: 'S' },
		{ x: b.x, y: b.y + b.h / 2, dir: 'W' },
		{ x: b.x + b.w, y: b.y + b.h / 2, dir: 'E' }
	];
}

/** Find the pair of cardinal midpoints on two boxes that are closest together. */
export function getOptimalConnection(b1: InsetBox, b2: InsetBox): [BoxPoint, BoxPoint] {
	const pts1 = getBoxPoints(b1);
	const pts2 = getBoxPoints(b2);
	let min = Infinity;
	let best: [BoxPoint, BoxPoint] = [pts1[0], pts2[0]];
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
}

/** Build an axis-aligned (right-angle) SVG path string between two cardinal points. */
export function orthogonalConnector(p1: BoxPoint, p2: BoxPoint): string {
	const isEw1 = p1.dir === 'E' || p1.dir === 'W';
	const isEw2 = p2.dir === 'E' || p2.dir === 'W';
	if (isEw1 && isEw2) {
		const mx = p1.x + (p2.x - p1.x) / 2;
		return `M ${p1.x} ${p1.y} L ${mx} ${p1.y} L ${mx} ${p2.y} L ${p2.x} ${p2.y}`;
	}
	if (!isEw1 && !isEw2) {
		const my = p1.y + (p2.y - p1.y) / 2;
		return `M ${p1.x} ${p1.y} L ${p1.x} ${my} L ${p2.x} ${my} L ${p2.x} ${p2.y}`;
	}
	return `M ${p1.x} ${p1.y} L ${isEw1 ? p2.x : p1.x} ${isEw1 ? p1.y : p2.y} L ${p2.x} ${p2.y}`;
}

/**
 * Compute the dashed connector line between a region's bounding box on the
 * mainland projection and its inset box. Uses a custom path builder when
 * provided, otherwise falls back to the nearest-midpoint orthogonal connector.
 */
export function computeConnector(
	pathGen: GeoPath<unknown, GeoPermissibleObjects>,
	features: GeoJSON.Feature[],
	destBox: InsetBox,
	connectorFn?: 'auto' | ((sourceBox: InsetBox, destBox: InsetBox) => string)
): ConnectorResult | null {
	if (!features.length) return null;
	try {
		const [[x0, y0], [x1, y1]] = pathGen.bounds({
			type: 'FeatureCollection',
			features
		} as any);
		const sourceBox: InsetBox = { x: x0 - 2, y: y0 - 2, w: x1 - x0 + 4, h: y1 - y0 + 4 };

		let connPath: string;
		if (typeof connectorFn === 'function') {
			connPath = connectorFn(sourceBox, destBox);
		} else {
			const [p1, p2] = getOptimalConnection(sourceBox, destBox);
			connPath = orthogonalConnector(p1, p2);
		}

		return { sourceBox, connPath };
	} catch {
		return null;
	}
}

/** Collect every feature that matches at least one inset filter — these get muted on the mainland. */
export function buildInsetFeatureSet(
	features: GeoJSON.Feature[],
	insets: InsetConfig[]
): Set<GeoJSON.Feature> {
	const set = new Set<GeoJSON.Feature>();
	for (const f of features) {
		for (const inset of insets) {
			if (inset.filter(f)) {
				set.add(f);
				break;
			}
		}
	}
	return set;
}
