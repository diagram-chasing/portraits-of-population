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

interface LabelRecord {
	container: import('pixi.js').Container;
	text: import('pixi.js').Text;
	bg: import('pixi.js').Graphics;
	label: StateLabel;
	targetAlpha: number;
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
const LABEL_SIDE_OFFSET = 0;
const MOBILE_FULLNAME_INV_SCALE = 1.3;
const MOBILE_BREAKPOINT = 600;

export class TsneRenderer {
	private PIXI: typeof import('pixi.js') | null = null;
	private app: import('pixi.js').Application | null = null;
	private viewport: import('pixi-viewport').Viewport | null = null;
	private canvasEl: HTMLCanvasElement | null = null;
	private opts: RendererOpts | null = null;

	// Containers & Records
	private mapOverlay: import('pixi.js').Container | null = null;
	private mapBg: import('pixi.js').Container | null = null;
	private records: SpriteRecord[] = [];
	private labelRecords: LabelRecord[] = [];
	private spriteByKey = new Map<string, import('pixi.js').Sprite>();

	// State
	private mode: Mode = 'grid';
	private isMobile = false;
	private pointerDownPos: { x: number; y: number } | null = null;
	private pointerHeld = false;

	// Animation & Fading State
	private animStart = 0;
	private animDuration = 1050;
	private animating = false;
	private labelFadeStart = 0;
	private labelFadeDuration = 400;
	private labelFading = false;
	private labelFadeTarget = 0;

	// Async Loading State
	private fullResLoaded = new Set<string>();
	private fullResLoading = new Set<string>();
	private fullResDebounce: ReturnType<typeof setTimeout> | null = null;

	// Handlers
	private tickerFn: (() => void) | null = null;
	private wheelHandler: ((e: WheelEvent) => void) | null = null;

	// ==========================================================================
	// INITIALIZATION
	// ==========================================================================

	async init(opts: RendererOpts) {
		this.opts = opts;
		this.mode = opts.initialMode;
		this.isMobile = opts.width < MOBILE_BREAKPOINT;

		const PIXI = await import('pixi.js');
		this.PIXI = PIXI;
		const { Viewport } = await import('pixi-viewport');

		PIXI.TextureSource.defaultOptions.scaleMode = 'linear';
		PIXI.TextureSource.defaultOptions.autoGenerateMipmaps = true;

		await this.initApp(PIXI, opts);
		this.setupViewport(Viewport, opts);
		this.setupCanvasEvents(opts);

		if (opts.indiaOutline) {
			this.buildMapOutline(opts);
		}

		await this.buildSprites(PIXI, opts);
		await this.buildLabels(PIXI, opts);

		this.setupViewportEvents();

		// Start render loop
		this.tickerFn = () => this.onTick();
		this.app!.ticker.add(this.tickerFn as any);

		this.fitToMode();
	}

	private async initApp(PIXI: typeof import('pixi.js'), opts: RendererOpts) {
		this.app = new PIXI.Application();
		await this.app.init({
			canvas: opts.canvas,
			width: opts.width,
			height: opts.height,
			autoDensity: true,
			resolution: typeof devicePixelRatio !== 'undefined' ? devicePixelRatio : 1,
			background: CANVAS_THEME.canvasBg,
			antialias: true,
			preferWebGLVersion: 2
		});
	}

	private setupViewport(Viewport: any, opts: RendererOpts) {
		this.viewport = new Viewport({
			screenWidth: opts.width,
			screenHeight: opts.height,
			worldWidth: opts.gridCols * opts.cellSize,
			worldHeight: opts.gridRows * opts.cellSize,
			events: this.app!.renderer.events
		});

		this.viewport!
			.drag()
			.pinch()
			.wheel()
			.decelerate({ friction: 0.93 })
			.clampZoom({ minScale: 0.1, maxScale: 4 });

		this.app!.stage.addChild(this.viewport!);
	}

	private setupCanvasEvents(opts: RendererOpts) {
		this.canvasEl = opts.canvas;
		this.wheelHandler = (e) => e.preventDefault();

		this.canvasEl.addEventListener('wheel', this.wheelHandler, { passive: false });
		this.canvasEl.addEventListener('pointerdown', () => {
			this.pointerHeld = true;
			opts.onSpriteHover(null, 0, 0);
		});
		this.canvasEl.addEventListener('pointerup', () => { this.pointerHeld = false; });
		this.canvasEl.addEventListener('pointercancel', () => { this.pointerHeld = false; });
	}

	private setupViewportEvents() {
		this.viewport!.on('zoomed', () => this.updateLabelsLOD());
		this.viewport!.on('zoomed-end', () => this.scheduleFullResLoad());
		this.viewport!.on('moved-end', () => this.scheduleFullResLoad());
		this.updateLabelsLOD(); // Init LOD
	}

	// ==========================================================================
	// VIEW BUILDERS
	// ==========================================================================

	private buildMapOutline(opts: RendererOpts) {
		const bgContainer = new this.PIXI!.Container();
		bgContainer.alpha = this.mode === 'map' ? 1 : 0;
		this.viewport!.addChild(bgContainer);
		this.mapBg = bgContainer;

		const silhouette = new this.PIXI!.Graphics();
		for (const rings of opts.indiaOutline.polygons) {
			const ring = rings[0]; // outer ring only
			if (ring.length < 2) continue;

			silhouette.moveTo(ring[0][0] * opts.cellSize, ring[0][1] * opts.cellSize);
			for (let i = 1; i < ring.length; i++) {
				silhouette.lineTo(ring[i][0] * opts.cellSize, ring[i][1] * opts.cellSize);
			}
			silhouette.closePath();
		}
		silhouette.fill({ color: CANVAS_THEME.mapOutlineFill, alpha: CANVAS_THEME.mapOutlineAlpha });
		bgContainer.addChild(silhouette);
	}

	private async buildSprites(PIXI: typeof import('pixi.js'), opts: RendererOpts) {
		const sheet = await PIXI.Assets.load(opts.atlasUrl);
		const dotTexture = this.createDotTexture(PIXI);
		const catColorNums = this.getCategoryColors(opts);
		const imgSize = this.getImgSize();

		for (const fig of opts.figures) {
			const frameKey = this.getFrameKey(fig);
			const tex = sheet.textures?.[frameKey] ?? PIXI.Texture.WHITE;

			const sprite = new PIXI.Sprite(tex);
			sprite.width = imgSize;
			sprite.height = imgSize;
			sprite.cullable = true;
			sprite.eventMode = 'static';
			sprite.cursor = 'pointer';

			if (tex === PIXI.Texture.WHITE) sprite.tint = CANVAS_THEME.missingTextureTint;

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

			this.attachSpriteEvents(sprite, fig, opts);

			this.viewport!.addChild(sprite);
			this.spriteByKey.set(frameKey, sprite);

			this.records.push({ fig, sprite, startX: x, startY: y, targetX: x, targetY: y });
		}
	}

	private attachSpriteEvents(sprite: import('pixi.js').Sprite, fig: FigureEntry, opts: RendererOpts) {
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
			if (e.pointerType !== 'touch' && !this.pointerHeld) {
				opts.onSpriteHover(fig, e.global.x, e.global.y);
			}
		});

		sprite.on('pointerout', (e: import('pixi.js').FederatedPointerEvent) => {
			if (e.pointerType !== 'touch') opts.onSpriteHover(null, 0, 0);
		});
	}

	private async buildLabels(PIXI: typeof import('pixi.js'), opts: RendererOpts) {
		this.mapOverlay = new PIXI.Container();
		this.mapOverlay.alpha = this.mode === 'map' ? 1 : 0;
		this.viewport!.addChild(this.mapOverlay);

		await document.fonts.ready;

		const sideOffsets: Record<string, [number, number]> = {
			above: [0, -LABEL_SIDE_OFFSET],
			below: [0, LABEL_SIDE_OFFSET],
			left: [-LABEL_SIDE_OFFSET, 0],
			right: [LABEL_SIDE_OFFSET, 0]
		};

		const anchors: Record<string, [number, number]> = {
			above: [0.5, 1],
			below: [0.5, 0],
			right: [0, 0.5],
			left: [1, 0.5]
		};

		for (const label of opts.stateLabels) {
			const container = new PIXI.Container();
			const [ox, oy] = sideOffsets[label.side] ?? [0, 0];

			container.x = (label.x + ox) * opts.cellSize;
			container.y = (label.y + oy) * opts.cellSize;
			container.alpha = 0;

			const text = new PIXI.Text({
				text: this.isMobile ? label.abbr : label.name,
				style: {
					fontFamily: '"Captain Edward", serif',
					fontSize: 20,
					fill: CANVAS_THEME.labelTextFill,
					align: 'center',
					fontWeight: '400',
					letterSpacing: 1
				}
			});

			const [ax, ay] = anchors[label.side] ?? [0.5, 1];
			text.anchor.set(ax, ay);

			const bg = new PIXI.Graphics();
			container.addChild(bg);
			container.addChild(text);
			this.mapOverlay.addChild(container);

			this.labelRecords.push({ container, text, bg, label, targetAlpha: 0 });
		}

		this.updateAllLabelBackgrounds();
	}

	// ==========================================================================
	// FACTORIES & HELPERS
	// ==========================================================================

	private createDotTexture(PIXI: typeof import('pixi.js')): import('pixi.js').Texture {
		const dotCanvas = document.createElement('canvas');
		dotCanvas.width = 8;
		dotCanvas.height = 8;
		const dotCtx = dotCanvas.getContext('2d')!;
		dotCtx.beginPath();
		dotCtx.arc(4, 4, 3, 0, Math.PI * 2);
		dotCtx.fillStyle = '#ffffff';
		dotCtx.globalAlpha = 0.8;
		dotCtx.fill();
		return PIXI.Texture.from(dotCanvas);
	}

	private getCategoryColors(opts: RendererOpts): Map<string, number> {
		const catColorNums = new Map<string, number>();
		for (const fig of opts.figures) {
			if (!catColorNums.has(fig.category)) {
				const hex = opts.catColor(fig.category);
				catColorNums.set(fig.category, parseInt(hex.slice(1), 16));
			}
		}
		return catColorNums;
	}

	private getImgSize() { return this.opts!.cellSize - 4; }
	private getFrameKey(fig: FigureEntry) { return `${fig.folder_id}/${fig.filename}`; }
	private getFullResUrlKey(fig: FigureEntry) { return `/src/lib/assets/figures/${fig.folder_id}/images/${fig.filename}`; }
	private easeOutCubic(t: number) { return 1 - Math.pow(1 - t, 3); }

	private getPosition(fig: FigureEntry): { x: number; y: number } {
		const cell = this.opts!.cellSize;
		return this.mode === 'grid'
			? { x: fig.grid_col * cell, y: fig.grid_row * cell }
			: { x: fig.mx * cell, y: fig.my * cell };
	}

	// ==========================================================================
	// UPDATES & LOOP LOGIC
	// ==========================================================================

	private onTick() {
		this.updateLabelFades();
		this.updateSpriteAnimations();
	}

	private updateLabelFades() {
		if (this.labelFading && this.mapOverlay) {
			const lt = Math.min(1, (performance.now() - this.labelFadeStart) / this.labelFadeDuration);
			const alpha = this.labelFadeTarget === 1 ? lt : 1 - lt;
			this.mapOverlay.alpha = alpha;
			if (this.mapBg) this.mapBg.alpha = alpha;
			if (lt >= 1) this.labelFading = false;
		}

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
	}

	private updateSpriteAnimations() {
		if (!this.animating) return;

		let t = Math.min(1, (performance.now() - this.animStart) / this.animDuration);
		t = this.easeOutCubic(t);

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

	private updateLabelsLOD() {
		if (!this.mapOverlay || !this.viewport) return;

		const vpScale = this.viewport.scale.x;
		const invScale = Math.min(LABEL_MAX_SCALE, Math.max(LABEL_MIN_SCALE, 1 / vpScale));
		const thresholds = this.isMobile ? TIER_THRESHOLDS_MOBILE : TIER_THRESHOLDS;

		for (const rec of this.labelRecords) {
			rec.container.scale.set(invScale, invScale);
			rec.targetAlpha = vpScale >= thresholds[rec.label.tier] ? 1 : 0;

			if (this.isMobile) {
				const useFullName = invScale < MOBILE_FULLNAME_INV_SCALE;
				const desired = useFullName ? rec.label.name : rec.label.abbr;
				if (rec.text.text !== desired) {
					rec.text.text = desired;
					this.updateSingleLabelBg(rec);
				}
			}
		}
	}

	private updateAllLabelBackgrounds() {
		for (const rec of this.labelRecords) this.updateSingleLabelBg(rec);
	}

	private updateSingleLabelBg(rec: LabelRecord) {
		const { text, bg } = rec;
		const pad = 4;
		const w = text.width;
		const h = text.height;

		bg.clear();
		bg.roundRect(-text.anchor.x * w - pad, -text.anchor.y * h - pad, w + pad * 2, h + pad * 2, 3);
		bg.fill({ color: CANVAS_THEME.labelBoxFill, alpha: CANVAS_THEME.labelBoxAlpha });
	}

	// ==========================================================================
	// TEXTURE LOADING
	// ==========================================================================

	private scheduleFullResLoad() {
		if (this.fullResDebounce) clearTimeout(this.fullResDebounce);
		this.fullResDebounce = setTimeout(() => this.loadVisibleFullRes(), 200);
	}

	private loadVisibleFullRes() {
		const vp = this.viewport;
		if (!vp || !this.opts || !this.PIXI || vp.scale.x < 3) return;

		const bounds = vp.getVisibleBounds();
		const imgSize = this.getImgSize();

		for (const rec of this.records) {
			const { x: sx, y: sy } = rec.sprite;

			if (
				sx + imgSize < bounds.x || sx > bounds.x + bounds.width ||
				sy + imgSize < bounds.y || sy > bounds.y + bounds.height
			) {
				continue;
			}

			const frameKey = this.getFrameKey(rec.fig);
			if (!this.fullResLoaded.has(frameKey) && !this.fullResLoading.has(frameKey)) {
				this.loadFullRes(rec.fig, frameKey);
			}
		}
	}

	private async loadFullRes(fig: FigureEntry, frameKey: string) {
		if (!this.opts || !this.PIXI) return;

		const url = this.opts.fullResUrls[this.getFullResUrlKey(fig)];
		if (!url) return;

		this.fullResLoading.add(frameKey);

		try {
			const tex = await this.PIXI.Assets.load(url);
			const sprite = this.spriteByKey.get(frameKey);

			if (sprite && tex) {
				const src = tex.source;
				const side = Math.min(src.width, src.height);
				const ox = Math.floor((src.width - side) / 2);
				const oy = Math.floor((src.height - side) / 2);

				sprite.texture = new this.PIXI.Texture({
					source: src,
					frame: new this.PIXI.Rectangle(ox, oy, side, side)
				});
			}
			this.fullResLoaded.add(frameKey);
		} catch {
			// Skip failed loads silently
		} finally {
			this.fullResLoading.delete(frameKey);
		}
	}

	// ==========================================================================
	// VIEWPORT CONTROLS & PUBLIC API
	// ==========================================================================

	private animateViewport(config: { scale: number, position: { x: number, y: number }, time: number, callback?: () => void }) {
		if (!this.viewport || !this.PIXI) return;
		this.viewport.animate({
			time: config.time,
			position: new this.PIXI.Point(config.position.x, config.position.y),
			scale: config.scale,
			ease: 'easeOutCubic',
			callbackOnComplete: config.callback
		});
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

		if (newMode !== 'map' && this.mapOverlay) {
			this.mapOverlay.alpha = 0;
			if (this.mapBg) this.mapBg.alpha = 0;
			this.labelFading = false;
			for (const rec of this.labelRecords) {
				rec.container.alpha = 0;
				rec.targetAlpha = 0;
			}
		}

		this.fitToMode();
	}

	private fitToMode() {
		if (!this.viewport || !this.opts) return;

		const cell = this.opts.cellSize;
		const isMap = this.mode === 'map';
		const worldW = (isMap ? this.opts.mapCols : this.opts.gridCols) * cell;
		const worldH = (isMap ? this.opts.mapRows : this.opts.gridRows) * cell;

		const scale = Math.min(this.viewport.screenWidth / worldW, this.viewport.screenHeight / worldH) * 0.95;

		this.animateViewport({
			time: this.animDuration,
			position: { x: worldW / 2, y: worldH / 2 },
			scale,
			callback: () => this.scheduleFullResLoad()
		});
	}

	zoomIn() {
		if (!this.viewport) return;
		this.animateViewport({
			time: 300,
			scale: this.viewport.scale.x * 1.5,
			position: this.viewport.center,
			callback: () => this.scheduleFullResLoad()
		});
	}

	zoomOut() {
		if (!this.viewport) return;
		this.animateViewport({
			time: 300,
			scale: this.viewport.scale.x / 1.5,
			position: this.viewport.center
		});
	}

	resetZoom() { this.fitToMode(); }

	zoomToFigures(matchSet: Set<string> | null) {
		if (!this.viewport || !this.opts || !matchSet || matchSet.size === 0) {
			this.fitToMode();
			return;
		}

		const imgSize = this.getImgSize();
		let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;

		for (const rec of this.records) {
			if (!matchSet.has(this.getFrameKey(rec.fig))) continue;

			const px = rec.targetX;
			const py = rec.targetY;
			minX = Math.min(minX, px);
			minY = Math.min(minY, py);
			maxX = Math.max(maxX, px + imgSize);
			maxY = Math.max(maxY, py + imgSize);
		}

		if (!isFinite(minX)) {
			this.fitToMode();
			return;
		}

		const pad = imgSize * 2;
		const bw = maxX - minX + pad * 2;
		const bh = maxY - minY + pad * 2;
		const scale = Math.min(this.viewport.screenWidth / bw, this.viewport.screenHeight / bh);

		this.animateViewport({
			time: 900,
			position: { x: minX + (maxX - minX) / 2, y: minY + (maxY - minY) / 2 },
			scale,
			callback: () => this.scheduleFullResLoad()
		});
	}

	resize(width: number, height: number) {
		if (!this.app || !this.viewport) return;

		this.app.renderer.resize(width, height);
		this.viewport.resize(width, height);

		const wasMobile = this.isMobile;
		this.isMobile = width < MOBILE_BREAKPOINT;

		if (wasMobile !== this.isMobile) {
			for (const rec of this.labelRecords) {
				rec.text.text = this.isMobile ? rec.label.abbr : rec.label.name;
				this.updateSingleLabelBg(rec);
			}
		}
	}

	highlightFigures(matchSet: Set<string> | null) {
		for (const rec of this.records) {
			if (!matchSet) {
				rec.sprite.alpha = 1;
			} else {
				rec.sprite.alpha = matchSet.has(this.getFrameKey(rec.fig)) ? 1 : 0.08;
			}
		}
	}

	getFullResUrl(fig: FigureEntry): string {
		if (!this.opts) return '';
		return this.opts.fullResUrls[this.getFullResUrlKey(fig)] ?? '';
	}

	destroy() {
		if (this.fullResDebounce) clearTimeout(this.fullResDebounce);
		if (this.canvasEl && this.wheelHandler) {
			this.canvasEl.removeEventListener('wheel', this.wheelHandler);
		}
		if (this.app) {
			if (this.tickerFn) this.app.ticker.remove(this.tickerFn as any);
			this.app.destroy(true, { children: true, texture: true });
		}

		this.app = null;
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