export type Mode = 'grid' | 'map';

export interface FigureEntry {
	folder_id: string; filename: string; title: string; category: string; tags: string;
	vx: number; vy: number; tx: number; ty: number; mx: number; my: number;
	grid_col: number; grid_row: number; state: string;
}

export interface StateLabel {
	name: string; abbr: string; x: number; y: number;
	side: 'above' | 'below' | 'left' | 'right';
	tier: 1 | 2 | 3;
}

export interface RendererOpts {
	canvas: HTMLCanvasElement;
	figures: FigureEntry[];
	atlasUrl: string;
	fullResUrls: Record<string, string>;
	stateLabels: StateLabel[];

	catColor: (cat: string) => string;
	cellSize: number; gridCols: number; gridRows: number; mapCols: number; mapRows: number;
	width: number; height: number;
	initialMode: Mode;
	onSpriteClick: (fig: FigureEntry) => void;
	onSpriteHover: (fig: FigureEntry | null, screenX: number, screenY: number) => void;
}

interface SpriteRecord {
	fig: FigureEntry; sprite: import('pixi.js').Sprite;
	startX: number; startY: number; targetX: number; targetY: number;
}

interface LabelRecord {
	container: import('pixi.js').Container;
	text: import('pixi.js').Text;
	bg: import('pixi.js').Graphics;
	label: StateLabel;
	targetAlpha: number;
	isDimmed: boolean;
}

const CANVAS_THEME = {
	canvasBg: 0x1e1e1e, mapOutlineFill: 0x333333, mapOutlineAlpha: 0.7,
	labelTextFill: 0x1e1e1e, labelBoxFill: 0xf1ead9, labelBoxAlpha: 0.85,
	missingTextureTint: 0x555555,
} as const;

const TIER_THRESHOLDS: Record<number, number> = { 1: 0, 2: 0, 3: 0 };
const TIER_THRESHOLDS_MOBILE: Record<number, number> = { 1: 0, 2: 0.06, 3: 0.15 };
const LABEL_MAX_SCALE = 4.5;
const LABEL_MIN_SCALE = 0.8;
const LABEL_SIDE_OFFSET = 0;
const MOBILE_FULLNAME_INV_SCALE = 2.2;
const MOBILE_BREAKPOINT = 600;

export class TsneRenderer {
	private PIXI: typeof import('pixi.js') | null = null;
	private app: import('pixi.js').Application | null = null;
	private viewport: import('pixi-viewport').Viewport | null = null;
	private opts: RendererOpts | null = null;

	private mapOverlay: import('pixi.js').Container | null = null;
	private mapBg: import('pixi.js').Container | null = null;
	private records: SpriteRecord[] = [];
	private labelRecords: LabelRecord[] = [];
	private spriteByKey = new Map<string, import('pixi.js').Sprite>();

	private mode: Mode = 'grid';
	private isMobile = false;
	private pointerDownPos: { x: number; y: number } | null = null;
	private pointerHeld = false;

	private animStart = 0;
	private animDuration = 1050;
	private animating = false;
	private labelFadeStart = 0;
	private labelFadeDuration = 400;
	private labelFading = false;
	private labelFadeTarget = 0;

	private labelsDimmed = false;

	private fullResLoaded = new Set<string>();
	private fullResLoading = new Set<string>();
	private fullResDebounce: ReturnType<typeof setTimeout> | null = null;

	private tickerFn: (() => void) | null = null;
	private wheelHandler: ((e: WheelEvent) => void) | null = null;

	async init(opts: RendererOpts) {
		this.opts = opts;
		this.mode = opts.initialMode;
		this.isMobile = opts.width < MOBILE_BREAKPOINT;

		this.PIXI = await import('pixi.js');
		const { Viewport } = await import('pixi-viewport');

		this.PIXI.TextureSource.defaultOptions.scaleMode = 'linear';
		this.PIXI.TextureSource.defaultOptions.autoGenerateMipmaps = true;

		await this.initApp(opts);
		this.setupViewport(Viewport, opts);
		this.setupCanvasEvents(opts);


		await this.buildSprites(opts);
		await this.buildLabels(opts);

		this.setupViewportEvents();

		this.tickerFn = () => this.onTick();
		this.app!.ticker.add(this.tickerFn as any);

		this.fitToMode();
	}

	private async initApp(opts: RendererOpts) {
		this.app = new this.PIXI!.Application();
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

		this.viewport.drag().pinch().wheel().decelerate({ friction: 0.93 }).clampZoom({ minScale: 0.1, maxScale: 4 });
		this.app!.stage.addChild(this.viewport);
	}

	private setupCanvasEvents(opts: RendererOpts) {
		this.wheelHandler = (e) => e.preventDefault();
		const canvas = opts.canvas;
		canvas.addEventListener('wheel', this.wheelHandler, { passive: false });

		// PixiJS sets touch-action: none during init — override so single-finger
		// vertical swipes scroll the page. Two-finger gestures still reach
		// pixi-viewport's pinch plugin.
		canvas.style.touchAction = 'pan-y';

		// Track active touch pointers so we can distinguish 1-finger vs 2-finger
		const activeTouches = new Set<number>();

		canvas.addEventListener('pointerdown', (e) => {
			if (e.pointerType === 'touch') activeTouches.add(e.pointerId);
			this.pointerHeld = true;
			opts.onSpriteHover(null, 0, 0);
		});
		canvas.addEventListener('pointerup', (e) => {
			activeTouches.delete(e.pointerId);
			this.pointerHeld = false;
		});
		canvas.addEventListener('pointercancel', (e) => {
			activeTouches.delete(e.pointerId);
			this.pointerHeld = false;
		});
		canvas.addEventListener('pointerleave', (e) => {
			activeTouches.delete(e.pointerId);
		});

		// Block single-finger drag from reaching pixi-viewport's drag plugin.
		// This prevents one-finger horizontal panning (which would be inconsistent
		// with vertical being page-scroll). Two-finger moves pass through so
		// pinch + pan works. Single-finger taps (pointerdown/up) still reach pixi
		// for sprite clicks.
		canvas.addEventListener('pointermove', (e) => {
			if (e.pointerType === 'touch' && activeTouches.size <= 1) {
				e.stopImmediatePropagation();
			}
		}, { capture: true });
	}

	private setupViewportEvents() {
		this.viewport!.on('zoomed', () => this.updateLabelsLOD());
		this.viewport!.on('zoomed-end', () => this.scheduleFullResLoad());
		this.viewport!.on('moved-end', () => this.scheduleFullResLoad());
		this.updateLabelsLOD();
	}

	private async buildSprites(opts: RendererOpts) {
		const PIXI = this.PIXI!;
		const sheet = await PIXI.Assets.load(opts.atlasUrl);
		const imgSize = this.getImgSize();

		for (const fig of opts.figures) {
			const frameKey = this.getFrameKey(fig);
			const tex = sheet.textures?.[frameKey] ?? PIXI.Texture.WHITE;
			const sprite = new PIXI.Sprite(tex);

			sprite.width = sprite.height = imgSize;
			sprite.cullable = true;
			sprite.eventMode = 'static';
			sprite.cursor = 'pointer';

			if (tex === PIXI.Texture.WHITE) sprite.tint = CANVAS_THEME.missingTextureTint;



			const { x, y } = this.getPosition(fig);
			sprite.position.set(x, y);

			this.attachSpriteEvents(sprite, fig, opts);
			this.viewport!.addChild(sprite);
			this.spriteByKey.set(frameKey, sprite);
			this.records.push({ fig, sprite, startX: x, startY: y, targetX: x, targetY: y });
		}
	}

	private attachSpriteEvents(sprite: import('pixi.js').Sprite, fig: FigureEntry, opts: RendererOpts) {
		sprite.on('pointerdown', (e: any) => this.pointerDownPos = { x: e.global.x, y: e.global.y });
		sprite.on('pointerup', (e: any) => {
			if (!this.pointerDownPos) return;
			const dx = e.global.x - this.pointerDownPos.x;
			const dy = e.global.y - this.pointerDownPos.y;
			this.pointerDownPos = null;
			// This distance check prevents triggering a click when the user is just panning the viewport
			if (dx * dx + dy * dy < 36) opts.onSpriteClick(fig);
		});
		sprite.on('pointerover', (e: any) => {
			if (e.pointerType !== 'touch' && !this.pointerHeld) opts.onSpriteHover(fig, e.global.x, e.global.y);
		});
		sprite.on('pointerout', (e: any) => {
			if (e.pointerType !== 'touch') opts.onSpriteHover(null, 0, 0);
		});
	}

	private async buildLabels(opts: RendererOpts) {
		const PIXI = this.PIXI!;
		this.mapOverlay = new PIXI.Container();
		this.mapOverlay.alpha = this.mode === 'map' ? 1 : 0;
		this.viewport!.addChild(this.mapOverlay);

		await document.fonts.ready;

		const sideOffsets: Record<string, [number, number]> = {
			above: [0, -LABEL_SIDE_OFFSET], below: [0, LABEL_SIDE_OFFSET],
			left: [-LABEL_SIDE_OFFSET, 0], right: [LABEL_SIDE_OFFSET, 0]
		};

		const anchors: Record<string, [number, number]> = {
			above: [0.5, 1], below: [0.5, 0], right: [0, 0.5], left: [1, 0.5]
		};

		for (const label of opts.stateLabels) {
			const container = new PIXI.Container();
			const [ox, oy] = sideOffsets[label.side] ?? [0, 0];

			container.position.set((label.x + ox) * opts.cellSize, (label.y + oy) * opts.cellSize);
			container.alpha = 0;

			const text = new PIXI.Text({
				text: this.isMobile ? label.abbr : label.name,
				style: {
					fontFamily: '"Captain Edward", serif', fontSize: 20,
					fill: CANVAS_THEME.labelTextFill, align: 'center',
					fontWeight: '400', letterSpacing: 1
				}
			});

			text.anchor.set(...(anchors[label.side] ?? [0.5, 1]));
			const bg = new PIXI.Graphics();

			container.addChild(bg, text);
			this.mapOverlay.addChild(container);
			this.labelRecords.push({ container, text, bg, label, targetAlpha: 0, isDimmed: false });
		}

		this.updateAllLabelBackgrounds();
	}



	private getImgSize() { return this.opts!.cellSize - 4; }
	private getFrameKey(fig: FigureEntry) { return `${fig.folder_id}/${fig.filename}`; }
	private getFullResUrlKey(fig: FigureEntry) { return `/src/lib/assets/figures/${fig.folder_id}/images/${fig.filename}`; }
	private getPosition(fig: FigureEntry) {
		const cell = this.opts!.cellSize;
		return this.mode === 'grid'
			? { x: fig.grid_col * cell, y: fig.grid_row * cell }
			: { x: fig.mx * cell, y: fig.my * cell };
	}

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
			for (const rec of this.labelRecords) {
				const diff = rec.targetAlpha - rec.container.alpha;
				if (Math.abs(diff) > 0.01) {
					rec.container.alpha = Math.max(0, Math.min(1, rec.container.alpha + diff * 0.07 + Math.sign(diff) * 0.005));
				} else {
					rec.container.alpha = rec.targetAlpha;
				}
			}
		}
	}

	private updateSpriteAnimations() {
		if (!this.animating) return;

		let t = Math.min(1, (performance.now() - this.animStart) / this.animDuration);
		t = 1 - Math.pow(1 - t, 3); // easeOutCubic

		for (const rec of this.records) {
			rec.sprite.position.set(
				rec.startX + (rec.targetX - rec.startX) * t,
				rec.startY + (rec.targetY - rec.startY) * t
			);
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

	private readonly LABEL_DIM_ALPHA = 0.25;
	private readonly LABEL_DIM_SCALE_THRESHOLD = 1.8;

	setLabelsDimmed(dimmed: boolean) {
		this.labelsDimmed = dimmed;
		this.updateLabelsLOD();
	}

	private updateLabelsLOD() {
		if (!this.mapOverlay || !this.viewport) return;

		const vpScale = this.viewport.scale.x;
		const invScale = Math.min(LABEL_MAX_SCALE, Math.max(LABEL_MIN_SCALE, 1 / vpScale));
		const thresholds = this.isMobile ? TIER_THRESHOLDS_MOBILE : TIER_THRESHOLDS;
		const dim = this.labelsDimmed && vpScale < this.LABEL_DIM_SCALE_THRESHOLD;

		for (const rec of this.labelRecords) {
			rec.container.scale.set(invScale);
			const visible = vpScale >= thresholds[rec.label.tier];
			rec.targetAlpha = visible ? (dim ? this.LABEL_DIM_ALPHA : 1) : 0;

			// Switch text style and box when dim state changes
			if (rec.isDimmed !== dim) {
				rec.isDimmed = dim;
				rec.text.style.fill = dim ? 0xd4c9a8 : CANVAS_THEME.labelTextFill;
				this.updateSingleLabelBg(rec);
			}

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
		const pad = 4, w = text.width, h = text.height;
		const boxAlpha = rec.isDimmed ? 0.08 : CANVAS_THEME.labelBoxAlpha;
		bg.clear().roundRect(-text.anchor.x * w - pad, -text.anchor.y * h - pad, w + pad * 2, h + pad * 2, 3)
			.fill({ color: CANVAS_THEME.labelBoxFill, alpha: boxAlpha });
	}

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
			const { x, y } = rec.sprite;
			if (x + imgSize < bounds.x || x > bounds.x + bounds.width || y + imgSize < bounds.y || y > bounds.y + bounds.height) continue;

			const frameKey = this.getFrameKey(rec.fig);
			if (!this.fullResLoaded.has(frameKey) && !this.fullResLoading.has(frameKey)) {
				this.loadFullRes(rec.fig, frameKey);
			}
		}
	}

	private async loadFullRes(fig: FigureEntry, frameKey: string) {
		const url = this.opts?.fullResUrls[this.getFullResUrlKey(fig)];
		if (!url || !this.PIXI) return;

		this.fullResLoading.add(frameKey);
		try {
			const tex = await this.PIXI.Assets.load(url);
			const sprite = this.spriteByKey.get(frameKey);

			if (sprite && tex) {
				const src = tex.source;
				const side = Math.min(src.width, src.height);
				sprite.texture = new this.PIXI.Texture({
					source: src,
					frame: new this.PIXI.Rectangle(Math.floor((src.width - side) / 2), Math.floor((src.height - side) / 2), side, side)
				});
			}
			this.fullResLoaded.add(frameKey);
		} catch { } finally {
			this.fullResLoading.delete(frameKey);
		}
	}

	private animateViewport(config: { scale: number, position: { x: number, y: number }, time: number, callback?: () => void }) {
		if (this.viewport && this.PIXI) {
			this.viewport.animate({
				time: config.time,
				position: new this.PIXI.Point(config.position.x, config.position.y),
				scale: config.scale, ease: 'easeOutCubic', callbackOnComplete: config.callback
			});
		}
	}

	setMode(newMode: Mode) {
		if (newMode === this.mode && !this.animating) return;
		this.mode = newMode;

		for (const rec of this.records) {
			rec.startX = rec.sprite.x; rec.startY = rec.sprite.y;
			const target = this.getPosition(rec.fig);
			rec.targetX = target.x; rec.targetY = target.y;
		}

		this.animStart = performance.now();
		this.animating = true;

		if (newMode !== 'map' && this.mapOverlay) {
			this.mapOverlay.alpha = 0;
			if (this.mapBg) this.mapBg.alpha = 0;
			this.labelFading = false;
			for (const rec of this.labelRecords) { rec.container.alpha = rec.targetAlpha = 0; }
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

		this.animateViewport({ time: this.animDuration, position: { x: worldW / 2, y: worldH / 2 }, scale, callback: () => this.scheduleFullResLoad() });
	}

	zoomIn() { if (this.viewport) this.animateViewport({ time: 300, scale: this.viewport.scale.x * 1.5, position: this.viewport.center, callback: () => this.scheduleFullResLoad() }); }
	zoomOut() { if (this.viewport) this.animateViewport({ time: 300, scale: this.viewport.scale.x / 1.5, position: this.viewport.center }); }
	resetZoom() { this.fitToMode(); }

	zoomToFigures(matchSet: Set<string> | null) {
		if (!this.viewport || !this.opts || !matchSet || matchSet.size === 0) return this.fitToMode();

		const imgSize = this.getImgSize();
		let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;

		for (const rec of this.records) {
			if (!matchSet.has(this.getFrameKey(rec.fig))) continue;
			minX = Math.min(minX, rec.targetX); minY = Math.min(minY, rec.targetY);
			maxX = Math.max(maxX, rec.targetX + imgSize); maxY = Math.max(maxY, rec.targetY + imgSize);
		}

		if (!isFinite(minX)) return this.fitToMode();

		const pad = imgSize * 2;
		const bw = maxX - minX + pad * 2, bh = maxY - minY + pad * 2;
		const scale = Math.min(this.viewport.screenWidth / bw, this.viewport.screenHeight / bh);

		this.animateViewport({ time: 900, position: { x: minX + (maxX - minX) / 2, y: minY + (maxY - minY) / 2 }, scale, callback: () => this.scheduleFullResLoad() });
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
			rec.sprite.alpha = !matchSet || matchSet.has(this.getFrameKey(rec.fig)) ? 1 : 0.08;
		}
	}

	getFullResUrl(fig: FigureEntry): string { return this.opts?.fullResUrls[this.getFullResUrlKey(fig)] ?? ''; }

	destroy() {
		if (this.fullResDebounce) clearTimeout(this.fullResDebounce);
		if (this.opts?.canvas && this.wheelHandler) this.opts.canvas.removeEventListener('wheel', this.wheelHandler);
		if (this.app) {
			if (this.tickerFn) this.app.ticker.remove(this.tickerFn as any);
			this.app.destroy(true, { children: true, texture: true });
		}
		this.app = this.viewport = this.mapOverlay = this.mapBg = this.opts = this.wheelHandler = this.PIXI = null;
		this.records = []; this.labelRecords = [];
		this.spriteByKey.clear(); this.fullResLoaded.clear(); this.fullResLoading.clear();
	}
}