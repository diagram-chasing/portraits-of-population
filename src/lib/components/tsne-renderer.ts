/**
 * PixiJS + pixi-viewport renderer for the TsneExplorer.
 * All imperative WebGL logic lives here; the Svelte component
 * communicates via method calls.
 */

export type Mode = 'grid' | 'map';

export interface FigureEntry {
	folder_id: string;
	filename: string;
	title: string;
	category: string;
	tags: string;
	vx: number;
	vy: number;
	tx: number;
	ty: number;
	mx: number;
	my: number;
	grid_col: number;
	grid_row: number;
	state: string;
}

export interface StateLabel {
	name: string;
	abbr: string;
	x: number;
	y: number;
	side: 'above' | 'below' | 'left' | 'right';
	tier: 1 | 2 | 3;
}

export interface RendererOpts {
	canvas: HTMLCanvasElement;
	figures: FigureEntry[];
	atlasUrl: string;
	fullResUrls: Record<string, string>;
	stateLabels: StateLabel[];
	indiaOutline: { polygons: [number, number][][][] };
	catColor: (cat: string) => string;
	cellSize: number;
	gridCols: number;
	gridRows: number;
	mapCols: number;
	mapRows: number;
	width: number;
	height: number;
	initialMode: Mode;
	onSpriteClick: (fig: FigureEntry) => void;
	onSpriteHover: (fig: FigureEntry | null, screenX: number, screenY: number) => void;
}

interface SpriteRecord {
	fig: FigureEntry;
	sprite: import('pixi.js').Sprite;
	startX: number;
	startY: number;
	targetX: number;
	targetY: number;
}

const CANVAS_THEME = {
	canvasBg: 0x1e1e1e,
	mapOutlineFill: 0x333333,
	mapOutlineAlpha: 0.7,
	labelTextFill: 0x1e1e1e,
	labelBoxFill: 0xf1ead9,
	labelBoxAlpha: 0.85,
	missingTextureTint: 0x555555,
	defaultDotTint: 0x888888,
} as const;

// LOD tier thresholds: viewport scale at which each tier becomes visible
const TIER_THRESHOLDS: Record<number, number> = { 1: 0, 2: 0, 3: 0 };
const TIER_THRESHOLDS_MOBILE: Record<number, number> = { 1: 0, 2: 0.06, 3: 0.15 };
const LABEL_MAX_SCALE = 4.5;
const LABEL_MIN_SCALE = 0.8;
const LABEL_SIDE_OFFSET = 0; // pipeline handles positioning at cluster edges
// Mobile: switch from abbr to full name when inverse-scale drops below this
const MOBILE_FULLNAME_INV_SCALE = 1.8;

interface LabelRecord {
	container: import('pixi.js').Container;
	text: import('pixi.js').Text;
	bg: import('pixi.js').Graphics;
	label: StateLabel;
	targetAlpha: number;
}

export class TsneRenderer {
	private app: import('pixi.js').Application | null = null;
	private viewport: import('pixi-viewport').Viewport | null = null;
	private records: SpriteRecord[] = [];
	private animStart = 0;
	private animDuration = 1050;
	private animating = false;
	private labelFadeStart = 0;
	private labelFadeDuration = 400;
	private labelFading = false;
	private labelFadeTarget = 0;
	private mode: Mode = 'grid';
	private opts: RendererOpts | null = null;
	private tickerFn: (() => void) | null = null;
	private wheelHandler: ((e: WheelEvent) => void) | null = null;
	private canvasEl: HTMLCanvasElement | null = null;

	// State boundary overlay (map mode)
	private mapOverlay: import('pixi.js').Container | null = null;
	private mapBg: import('pixi.js').Container | null = null;

	// Label LOD state
	private labelRecords: LabelRecord[] = [];
	private isMobile = false;

	// Full-res on-demand loading state
	private fullResLoaded = new Set<string>();
	private fullResLoading = new Set<string>();
	private spriteByKey = new Map<string, import('pixi.js').Sprite>();
	private PIXI: typeof import('pixi.js') | null = null;
	private fullResDebounce: ReturnType<typeof setTimeout> | null = null;
	private pointerDownPos: { x: number; y: number } | null = null;
	private pointerHeld = false;

	async init(opts: RendererOpts) {
		this.opts = opts;
		this.mode = opts.initialMode;

		const PIXI = await import('pixi.js');
		this.PIXI = PIXI;
		const { Viewport } = await import('pixi-viewport');

		// High-quality texture sampling: linear filtering + mipmaps
		PIXI.TextureSource.defaultOptions.scaleMode = 'linear';
		PIXI.TextureSource.defaultOptions.autoGenerateMipmaps = true;

		const app = new PIXI.Application();
		await app.init({
			canvas: opts.canvas,
			width: opts.width,
			height: opts.height,
			autoDensity: true,
			resolution: typeof devicePixelRatio !== 'undefined' ? devicePixelRatio : 1,
			background: CANVAS_THEME.canvasBg,
			antialias: true,
			preferWebGLVersion: 2
		});
		this.app = app;

		// Prevent wheel events from scrolling the page
		this.canvasEl = opts.canvas;
		this.wheelHandler = (e) => e.preventDefault();
		opts.canvas.addEventListener('wheel', this.wheelHandler, { passive: false });
		opts.canvas.addEventListener('pointerdown', () => {
			this.pointerHeld = true;
			opts.onSpriteHover(null, 0, 0);
		});
		opts.canvas.addEventListener('pointerup', () => { this.pointerHeld = false; });
		opts.canvas.addEventListener('pointercancel', () => { this.pointerHeld = false; });

		const viewport = new Viewport({
			screenWidth: opts.width,
			screenHeight: opts.height,
			worldWidth: opts.gridCols * opts.cellSize,
			worldHeight: opts.gridRows * opts.cellSize,
			events: app.renderer.events
		});

		app.stage.addChild(viewport);

		viewport
			.drag()
			.pinch()
			.wheel()
			.decelerate({ friction: 0.93 })
			.clampZoom({ minScale: 0.1, maxScale: 4 });

		this.viewport = viewport;

		const imgSize = opts.cellSize - 4;

		// Load sprite atlas
		const sheet = await PIXI.Assets.load(opts.atlasUrl);

		// Create a shared dot texture (1 draw call for all dots instead of N Graphics objects)
		const dotCanvas = document.createElement('canvas');
		dotCanvas.width = 8;
		dotCanvas.height = 8;
		const dotCtx = dotCanvas.getContext('2d')!;
		dotCtx.beginPath();
		dotCtx.arc(4, 4, 3, 0, Math.PI * 2);
		dotCtx.fillStyle = '#ffffff';
		dotCtx.globalAlpha = 0.8;
		dotCtx.fill();
		const dotTexture = PIXI.Texture.from(dotCanvas);

		// Pre-compute category colors as hex numbers
		const catColorNums = new Map<string, number>();
		for (const fig of opts.figures) {
			if (!catColorNums.has(fig.category)) {
				const hex = opts.catColor(fig.category);
				catColorNums.set(fig.category, parseInt(hex.slice(1), 16));
			}
		}

		const cell = opts.cellSize;
		this.isMobile = opts.width < 600;

		// Draw India silhouette BEHIND sprites (added to viewport first)
		if (opts.indiaOutline) {
			const bgContainer = new PIXI.Container();
			bgContainer.alpha = this.mode === 'map' ? 1 : 0;
			viewport.addChild(bgContainer);
			this.mapBg = bgContainer;

			const silhouette = new PIXI.Graphics();
			for (const rings of opts.indiaOutline.polygons) {
				const ring = rings[0]; // outer ring only
				if (ring.length < 2) continue;
				silhouette.moveTo(ring[0][0] * cell, ring[0][1] * cell);
				for (let i = 1; i < ring.length; i++) {
					silhouette.lineTo(ring[i][0] * cell, ring[i][1] * cell);
				}
				silhouette.closePath();
			}
			silhouette.fill({ color: CANVAS_THEME.mapOutlineFill, alpha: CANVAS_THEME.mapOutlineAlpha });
			bgContainer.addChild(silhouette);
		}

		// Create sprites from atlas textures
		for (const fig of opts.figures) {
			const frameKey = `${fig.folder_id}/${fig.filename}`;
			const tex = sheet.textures?.[frameKey] ?? PIXI.Texture.WHITE;

			const sprite = new PIXI.Sprite(tex);
			sprite.width = imgSize;
			sprite.height = imgSize;
			sprite.cullable = true;
			sprite.eventMode = 'static';
			sprite.cursor = 'pointer';
			if (tex === PIXI.Texture.WHITE) sprite.tint = CANVAS_THEME.missingTextureTint;

			// Category dot as a tinted sprite (shares 1 texture across all figures)
			const dot = new PIXI.Sprite(dotTexture);
			dot.width = 6;
			dot.height = 6;
			dot.x = imgSize - 8;
			dot.y = 2;
			dot.tint = catColorNums.get(fig.category) ?? CANVAS_THEME.defaultDotTint;
			sprite.addChild(dot);

			const { x, y } = this.getPosition(fig);
			sprite.x = x;
			sprite.y = y;

			sprite.on('pointerdown', (e: import('pixi.js').FederatedPointerEvent) => {
				this.pointerDownPos = { x: e.global.x, y: e.global.y };
			});
			sprite.on('pointerup', (e: import('pixi.js').FederatedPointerEvent) => {
				if (!this.pointerDownPos) return;
				const dx = e.global.x - this.pointerDownPos.x;
				const dy = e.global.y - this.pointerDownPos.y;
				this.pointerDownPos = null;
				if (dx * dx + dy * dy < 36) opts.onSpriteClick(fig);
			});

			sprite.on('pointerover', (e: import('pixi.js').FederatedPointerEvent) => {
				if (e.pointerType !== 'touch' && !this.pointerHeld)
					opts.onSpriteHover(fig, e.global.x, e.global.y);
			});

			sprite.on('pointerout', (e: import('pixi.js').FederatedPointerEvent) => {
				if (e.pointerType !== 'touch') opts.onSpriteHover(null, 0, 0);
			});

			viewport.addChild(sprite);
			this.spriteByKey.set(frameKey, sprite);

			this.records.push({
				fig,
				sprite,
				startX: x,
				startY: y,
				targetX: x,
				targetY: y
			});
		}

		// Create state label overlay ON TOP of sprites (added after sprites)
		const mapOverlay = new PIXI.Container();
		mapOverlay.alpha = this.mode === 'map' ? 1 : 0;
		viewport.addChild(mapOverlay);
		this.mapOverlay = mapOverlay;

		// Wait for custom font to be ready before creating labels
		await document.fonts.ready;

		const sideOffsets: Record<string, [number, number]> = {
			above: [0, -LABEL_SIDE_OFFSET],
			below: [0, LABEL_SIDE_OFFSET],
			left: [-LABEL_SIDE_OFFSET, 0],
			right: [LABEL_SIDE_OFFSET, 0]
		};

		for (const label of opts.stateLabels) {
			const displayText = this.isMobile ? label.abbr : label.name;
			const container = new PIXI.Container();
			const [ox, oy] = sideOffsets[label.side] ?? [0, 0];
			container.x = (label.x + ox) * cell;
			container.y = (label.y + oy) * cell;
			container.alpha = 0;

			const text = new PIXI.Text({
				text: displayText,
				style: {
					fontFamily: '"Captain Edward", serif',
					fontSize: 20,
					fill: CANVAS_THEME.labelTextFill,
					align: 'center',
					fontWeight: '400',
					letterSpacing: 1
				}
			});
			// Anchor text so it aligns relative to the label point
			const anchors: Record<string, [number, number]> = {
				above: [0.5, 1],
				below: [0.5, 0],
				right: [0, 0.5],
				left: [1, 0.5]
			};
			const [ax, ay] = anchors[label.side] ?? [0.5, 1];
			text.anchor.set(ax, ay);

			const bg = new PIXI.Graphics();
			container.addChild(bg);
			container.addChild(text);
			mapOverlay.addChild(container);
			this.labelRecords.push({ container, text, bg, label, targetAlpha: 0 });
		}
		// Draw backgrounds after text is measured
		this.updateLabelBackgrounds();

		// Animation ticker
		this.tickerFn = () => this.onTick();
		app.ticker.add(this.tickerFn as any);

		// Scale labels inversely with zoom (clamped) and control LOD visibility
		const updateLabels = () => {
			if (!this.mapOverlay || !this.viewport) return;
			const vpScale = this.viewport.scale.x;
			const invScale = Math.min(LABEL_MAX_SCALE, Math.max(LABEL_MIN_SCALE, 1 / vpScale));
			const thresholds = this.isMobile ? TIER_THRESHOLDS_MOBILE : TIER_THRESHOLDS;

			for (const rec of this.labelRecords) {
				rec.container.scale.set(invScale, invScale);
				const visible = vpScale >= thresholds[rec.label.tier];
				rec.targetAlpha = visible ? 1 : 0;

				// Mobile: swap to full name when zoomed in enough
				if (this.isMobile) {
					const useFullName = invScale < MOBILE_FULLNAME_INV_SCALE;
					const desired = useFullName ? rec.label.name : rec.label.abbr;
					if (rec.text.text !== desired) {
						rec.text.text = desired;
						this.updateSingleLabelBg(rec);
					}
				}
			}
		};
		viewport.on('zoomed', updateLabels);
		updateLabels();

		// Load full-res textures when zoomed in
		viewport.on('zoomed-end', () => this.scheduleFullResLoad());
		viewport.on('moved-end', () => this.scheduleFullResLoad());

		// Fit initial view
		this.fitToMode();
	}

	private scheduleFullResLoad() {
		if (this.fullResDebounce) clearTimeout(this.fullResDebounce);
		this.fullResDebounce = setTimeout(() => this.loadVisibleFullRes(), 200);
	}

	private loadVisibleFullRes() {
		const vp = this.viewport;
		if (!vp || !this.opts || !this.PIXI) return;

		// Only load full-res when zoomed in very close (3x+)
		if (vp.scale.x < 3) return;

		const bounds = vp.getVisibleBounds();
		const imgSize = this.opts.cellSize - 4;

		for (const rec of this.records) {
			const sx = rec.sprite.x;
			const sy = rec.sprite.y;

			// Check if sprite is within viewport bounds
			if (
				sx + imgSize < bounds.x ||
				sx > bounds.x + bounds.width ||
				sy + imgSize < bounds.y ||
				sy > bounds.y + bounds.height
			) {
				continue;
			}

			const frameKey = `${rec.fig.folder_id}/${rec.fig.filename}`;
			if (this.fullResLoaded.has(frameKey) || this.fullResLoading.has(frameKey)) continue;

			this.loadFullRes(rec.fig, frameKey);
		}
	}

	private async loadFullRes(fig: FigureEntry, frameKey: string) {
		if (!this.opts || !this.PIXI) return;

		const urlKey = `/src/lib/assets/figures/${fig.folder_id}/images/${fig.filename}`;
		const url = this.opts.fullResUrls[urlKey];
		if (!url) return;

		this.fullResLoading.add(frameKey);

		try {
			const tex = await this.PIXI.Assets.load(url);
			const sprite = this.spriteByKey.get(frameKey);
			if (sprite && tex) {
				// Crop to a centered square region so it matches the atlas thumbnail framing
				const src = tex.source;
				const w = src.width;
				const h = src.height;
				const side = Math.min(w, h);
				const ox = Math.floor((w - side) / 2);
				const oy = Math.floor((h - side) / 2);
				const cropped = new this.PIXI!.Texture({
					source: src,
					frame: new this.PIXI!.Rectangle(ox, oy, side, side)
				});
				sprite.texture = cropped;
			}
			this.fullResLoaded.add(frameKey);
		} catch {
			// skip failed loads
		} finally {
			this.fullResLoading.delete(frameKey);
		}
	}

	private updateLabelBackgrounds() {
		for (const rec of this.labelRecords) {
			this.updateSingleLabelBg(rec);
		}
	}

	private updateSingleLabelBg(rec: LabelRecord) {
		const text = rec.text;
		const bg = rec.bg;
		const pad = 4;
		// text.width/.height include scale, but within the container text is at scale 1
		const w = text.width;
		const h = text.height;
		const ax = text.anchor.x;
		const ay = text.anchor.y;

		bg.clear();
		bg.roundRect(
			-ax * w - pad,
			-ay * h - pad,
			w + pad * 2,
			h + pad * 2,
			3
		);
		bg.fill({ color: CANVAS_THEME.labelBoxFill, alpha: CANVAS_THEME.labelBoxAlpha });
	}

	getFullResUrl(fig: FigureEntry): string {
		if (!this.opts) return '';
		const urlKey = `/src/lib/assets/figures/${fig.folder_id}/images/${fig.filename}`;
		return this.opts.fullResUrls[urlKey] ?? '';
	}

	private getPosition(fig: FigureEntry): { x: number; y: number } {
		const cell = this.opts!.cellSize;
		if (this.mode === 'grid') {
			return { x: fig.grid_col * cell, y: fig.grid_row * cell };
		}
		return { x: fig.mx * cell, y: fig.my * cell };
	}

	private onTick() {
		// Label container fade (map ↔ grid transition)
		if (this.labelFading && this.mapOverlay) {
			const lt = Math.min(1, (performance.now() - this.labelFadeStart) / this.labelFadeDuration);
			const alpha = this.labelFadeTarget === 1 ? lt : 1 - lt;
			this.mapOverlay.alpha = alpha;
			if (this.mapBg) this.mapBg.alpha = alpha;
			if (lt >= 1) this.labelFading = false;
		}

		// Per-label LOD fade: smoothly approach targetAlpha via container
		if (this.mapOverlay && this.mapOverlay.alpha > 0) {
			const fadeSpeed = 0.07;
			for (const rec of this.labelRecords) {
				const diff = rec.targetAlpha - rec.container.alpha;
				if (Math.abs(diff) > 0.01) {
					const step = diff * fadeSpeed + Math.sign(diff) * 0.005;
					rec.container.alpha = Math.max(0, Math.min(1, rec.container.alpha + step));
				} else {
					rec.container.alpha = rec.targetAlpha;
				}
			}
		}

		if (!this.animating) return;

		const now = performance.now();
		const elapsed = now - this.animStart;
		let t = Math.min(1, elapsed / this.animDuration);

		// ease-out cubic
		t = 1 - Math.pow(1 - t, 3);

		for (const rec of this.records) {
			rec.sprite.x = rec.startX + (rec.targetX - rec.startX) * t;
			rec.sprite.y = rec.startY + (rec.targetY - rec.startY) * t;
		}

		if (t >= 1) {
			this.animating = false;
			if (this.mode === 'map') {
				this.labelFadeStart = performance.now();
				this.labelFading = true;
				this.labelFadeTarget = 1;
			}
		}
	}

	setMode(newMode: Mode) {
		if (newMode === this.mode && !this.animating) return;
		this.mode = newMode;

		for (const rec of this.records) {
			rec.startX = rec.sprite.x;
			rec.startY = rec.sprite.y;
			const target = this.getPosition(rec.fig);
			rec.targetX = target.x;
			rec.targetY = target.y;
		}

		this.animStart = performance.now();
		this.animating = true;

		// Hide labels and bg instantly when leaving map mode
		if (newMode !== 'map' && this.mapOverlay) {
			this.mapOverlay.alpha = 0;
			if (this.mapBg) this.mapBg.alpha = 0;
			this.labelFading = false;
			for (const rec of this.labelRecords) {
				rec.container.alpha = 0;
				rec.targetAlpha = 0;
			}
		}

		// Fit viewport to the new layout's world size
		this.fitToMode();
	}

	private fitToMode() {
		const vp = this.viewport;
		const opts = this.opts;
		if (!vp || !opts) return;

		const cell = opts.cellSize;
		const worldW = this.mode === 'map' ? opts.mapCols * cell : opts.gridCols * cell;
		const worldH = this.mode === 'map' ? opts.mapRows * cell : opts.gridRows * cell;

		const screenW = vp.screenWidth;
		const screenH = vp.screenHeight;
		const scale = Math.min(screenW / worldW, screenH / worldH) * 0.95;

		vp.animate({
			time: this.animDuration,
			position: new (this.PIXI!.Point)(worldW / 2, worldH / 2),
			scale,
			ease: 'easeOutCubic',
			callbackOnComplete: () => this.scheduleFullResLoad()
		});
	}

	zoomIn() {
		if (!this.viewport || !this.PIXI) return;
		const vp = this.viewport;
		const center = vp.center;
		vp.animate({
			time: 300,
			scale: vp.scale.x * 1.5,
			position: new (this.PIXI.Point)(center.x, center.y),
			ease: 'easeOutCubic',
			callbackOnComplete: () => this.scheduleFullResLoad()
		});
	}

	zoomOut() {
		if (!this.viewport || !this.PIXI) return;
		const vp = this.viewport;
		const center = vp.center;
		vp.animate({
			time: 300,
			scale: vp.scale.x / 1.5,
			position: new (this.PIXI.Point)(center.x, center.y),
			ease: 'easeOutCubic'
		});
	}

	resetZoom() {
		this.fitToMode();
	}

	zoomToFigures(matchSet: Set<string> | null) {
		const vp = this.viewport;
		if (!vp || !this.opts || !this.PIXI || !matchSet || matchSet.size === 0) {
			this.fitToMode();
			return;
		}

		const imgSize = this.opts.cellSize - 4;
		let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;

		for (const rec of this.records) {
			const key = `${rec.fig.folder_id}/${rec.fig.filename}`;
			if (!matchSet.has(key)) continue;
			// Use target positions (not current sprite positions) so zoom
			// works correctly even when sprites are mid-animation
			const px = rec.targetX;
			const py = rec.targetY;
			minX = Math.min(minX, px);
			minY = Math.min(minY, py);
			maxX = Math.max(maxX, px + imgSize);
			maxY = Math.max(maxY, py + imgSize);
		}

		if (!isFinite(minX)) { this.fitToMode(); return; }

		const pad = imgSize * 2;
		const bw = maxX - minX + pad * 2;
		const bh = maxY - minY + pad * 2;
		const scale = Math.min(vp.screenWidth / bw, vp.screenHeight / bh);

		vp.animate({
			time: 900,
			position: new (this.PIXI.Point)(minX + (maxX - minX) / 2, minY + (maxY - minY) / 2),
			scale,
			ease: 'easeOutCubic',
			callbackOnComplete: () => this.scheduleFullResLoad()
		});
	}

	resize(width: number, height: number) {
		if (!this.app || !this.viewport) return;
		this.app.renderer.resize(width, height);
		this.viewport.resize(width, height);

		// Swap between abbreviations and full names on mobile threshold crossing
		const wasMobile = this.isMobile;
		this.isMobile = width < 600;
		if (wasMobile !== this.isMobile) {
			for (const rec of this.labelRecords) {
				rec.text.text = this.isMobile ? rec.label.abbr : rec.label.name;
				this.updateSingleLabelBg(rec);
			}
		}
	}

	/** Dim all sprites except those in the match set. Pass null to reset. */
	highlightFigures(matchSet: Set<string> | null) {
		for (const rec of this.records) {
			const key = `${rec.fig.folder_id}/${rec.fig.filename}`;
			if (!matchSet) {
				rec.sprite.alpha = 1;
			} else {
				rec.sprite.alpha = matchSet.has(key) ? 1 : 0.08;
			}
		}
	}

	destroy() {
		if (this.fullResDebounce) clearTimeout(this.fullResDebounce);
		if (this.canvasEl && this.wheelHandler) {
			this.canvasEl.removeEventListener('wheel', this.wheelHandler);
		}
		if (this.app) {
			if (this.tickerFn) {
				this.app.ticker.remove(this.tickerFn as any);
			}
			this.app.destroy(true, { children: true, texture: true });
			this.app = null;
		}
		this.viewport = null;
		this.mapOverlay = null;
		this.mapBg = null;
		this.records = [];
		this.labelRecords = [];
		this.opts = null;
		this.canvasEl = null;
		this.wheelHandler = null;
		this.spriteByKey.clear();
		this.fullResLoaded.clear();
		this.fullResLoading.clear();
		this.PIXI = null;
	}
}
