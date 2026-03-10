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
}

export interface StateLabel {
	name: string;
	x: number;
	y: number;
	side: 'above' | 'below' | 'left' | 'right';
}

export interface RendererOpts {
	canvas: HTMLCanvasElement;
	figures: FigureEntry[];
	atlasUrl: string;
	fullResUrls: Record<string, string>;
	stateLabels: StateLabel[];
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

	// Full-res on-demand loading state
	private fullResLoaded = new Set<string>();
	private fullResLoading = new Set<string>();
	private spriteByKey = new Map<string, import('pixi.js').Sprite>();
	private PIXI: typeof import('pixi.js') | null = null;
	private fullResDebounce: ReturnType<typeof setTimeout> | null = null;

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
			background: 0xf8f5f0,
			antialias: true,
			preferWebGLVersion: 2
		});
		this.app = app;

		// Prevent wheel events from scrolling the page
		this.canvasEl = opts.canvas;
		this.wheelHandler = (e) => e.preventDefault();
		opts.canvas.addEventListener('wheel', this.wheelHandler, { passive: false });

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

		// Create state label overlay (behind sprites, visible in map mode)
		const mapOverlay = new PIXI.Container();
		mapOverlay.alpha = this.mode === 'map' ? 1 : 0;
		viewport.addChild(mapOverlay);
		this.mapOverlay = mapOverlay;

		const cell = opts.cellSize;
		for (const label of opts.stateLabels) {
			const text = new PIXI.Text({
				text: label.name,
				style: {
					fontFamily: '"Captain Edward", serif',
					fontSize: 12,
					fill: 0x000000,
					align: 'center',
					fontWeight: '600',
					letterSpacing: 0.2
				}
			});
			text.alpha = 0.4;
			// Anchor so text sits flush against the cluster edge
			const anchors: Record<string, [number, number]> = {
				above: [0.5, 1],   // bottom-center → text above the point
				below: [0.5, 0],   // top-center → text below the point
				right: [0, 0.5],   // left-center → text right of the point
				left: [1, 0.5],    // right-center → text left of the point
			};
			const [ax, ay] = anchors[label.side] ?? [0.5, 1];
			text.anchor.set(ax, ay);
			text.x = label.x * cell;
			text.y = label.y * cell;
			mapOverlay.addChild(text);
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
			if (tex === PIXI.Texture.WHITE) sprite.tint = 0xdddddd;

			// Category dot as a tinted sprite (shares 1 texture across all figures)
			const dot = new PIXI.Sprite(dotTexture);
			dot.width = 6;
			dot.height = 6;
			dot.x = imgSize - 8;
			dot.y = 2;
			dot.tint = catColorNums.get(fig.category) ?? 0x888888;
			sprite.addChild(dot);

			const { x, y } = this.getPosition(fig);
			sprite.x = x;
			sprite.y = y;

			sprite.on('pointerdown', (e: import('pixi.js').FederatedPointerEvent) => {
				// Only fire click if viewport wasn't dragged
				const vp = this.viewport;
				if (vp && !(vp as any).moving) {
					e.stopPropagation();
					opts.onSpriteClick(fig);
				}
			});

			sprite.on('pointerover', (e: import('pixi.js').FederatedPointerEvent) => {
				opts.onSpriteHover(fig, e.global.x, e.global.y);
			});

			sprite.on('pointerout', () => {
				opts.onSpriteHover(null, 0, 0);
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

		// Animation ticker
		this.tickerFn = () => this.onTick();
		app.ticker.add(this.tickerFn as any);

		// Scale labels inversely with zoom, but never smaller than natural size
		const updateLabelScale = () => {
			if (!this.mapOverlay || !this.viewport) return;
			const s = Math.max(1, 1 / this.viewport.scale.x);
			for (const child of this.mapOverlay.children) {
				child.scale.set(s, s);
			}
		};
		viewport.on('zoomed', updateLabelScale);
		updateLabelScale();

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
		// Label fade (runs independently of sprite animation)
		if (this.labelFading && this.mapOverlay) {
			const lt = Math.min(1, (performance.now() - this.labelFadeStart) / this.labelFadeDuration);
			this.mapOverlay.alpha = this.labelFadeTarget === 1 ? lt : 1 - lt;
			if (lt >= 1) this.labelFading = false;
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

		// Fade labels out immediately when leaving map mode
		if (newMode !== 'map' && this.mapOverlay) {
			this.labelFadeStart = performance.now();
			this.labelFading = true;
			this.labelFadeTarget = 0;
			// Invert: fade from 1 → 0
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

	resize(width: number, height: number) {
		if (!this.app || !this.viewport) return;
		this.app.renderer.resize(width, height);
		this.viewport.resize(width, height);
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
		this.records = [];
		this.opts = null;
		this.canvasEl = null;
		this.wheelHandler = null;
		this.spriteByKey.clear();
		this.fullResLoaded.clear();
		this.fullResLoading.clear();
		this.PIXI = null;
	}
}
