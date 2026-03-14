export { default as IndiaMap } from './india-map.svelte';
export type { MapData, ResolvedRectInset, ResolvedCircleInset } from './india-map.svelte';
export {
	stateName,
	GEOJSON_NAME_MAP,
	createMapProjection,
	getBoxPoints,
	getOptimalConnection,
	orthogonalConnector,
	computeConnector,
	buildInsetFeatureSet,
	type StateContext,
	type InsetConfig,
	type IslandDef,
	type Extent,
	type InsetBox,
	type ConnectorResult,
	type FeaturePredicate,
	type BoxPoint
} from './geo.js';
