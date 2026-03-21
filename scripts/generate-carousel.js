/**
 * Extracts 50 thumbnails from the full atlas at build time and packs them into
 * a lean horizontal strip (`carousel.webp` + `carousel.json`), with subtle
 * film grain baked in.
 *
 * Run via:  node scripts/generate-carousel.js
 * Or add to package.json:  "prebuild": "node scripts/generate-carousel.js"
 *
 * Requires:  ImageMagick 7+  (`magick` on PATH)
 *            brew install imagemagick   # macOS
 *            apt install imagemagick    # Debian/Ubuntu
 */

import { execFileSync, execSync } from 'child_process';
import { readFileSync, writeFileSync, mkdirSync } from 'fs';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import os from 'os';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');

const COUNT = 50;
const OUT_SIZE = 100; // final display size in px

// Film grain parameters — tweak to taste
const GRAIN_SIGMA = 15;    // intensity; 4–10 is a natural range
const GRAIN_MONO  = true; // true = luminance-only grain (more filmic)

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

/** Check ImageMagick is available and return the binary name. */
function findMagick() {
	for (const bin of ['magick', 'convert']) {
		try {
			execSync(`${bin} --version`, { stdio: 'pipe' });
			return bin;
		} catch {
			// not found, try next
		}
	}
	throw new Error(
		'ImageMagick not found. Install it:\n  brew install imagemagick\n  apt install imagemagick'
	);
}

/**
 * Run ImageMagick with an array of arguments.
 * Throws with stderr on non-zero exit.
 */
function im(magick, args) {
	execFileSync(magick, args, { stdio: 'pipe' });
}

// ---------------------------------------------------------------------------
// Deterministic shuffle — stable across builds, no extra deps.
// Change SEED to get a different selection of 50.
// ---------------------------------------------------------------------------
const SEED = 0xdeadbeef;

function seededShuffle(arr, seed) {
	const a = [...arr];
	let s = seed >>> 0;
	for (let i = a.length - 1; i > 0; i--) {
		s = Math.imul(s, 1664525) + 1013904223;
		const j = (s >>> 0) % (i + 1);
		[a[i], a[j]] = [a[j], a[i]];
	}
	return a;
}

// ---------------------------------------------------------------------------
// Paths
// ---------------------------------------------------------------------------
const atlasJsonPath  = join(root, 'src/lib/assets/atlas/thumbnails.json');
const atlasImagePath = join(root, 'src/lib/assets/atlas/thumbnails.webp');
const outImage       = join(root, 'src/lib/assets/atlas/carousel.webp');
const outJson        = join(root, 'src/lib/assets/atlas/carousel.json');

const tmp = join(os.tmpdir(), `carousel-${Date.now()}`);
mkdirSync(tmp, { recursive: true });

// ---------------------------------------------------------------------------
// Load atlas manifest
// ---------------------------------------------------------------------------
const atlasJson = JSON.parse(readFileSync(atlasJsonPath, 'utf8'));
const selected  = seededShuffle(Object.keys(atlasJson.frames), SEED).slice(0, COUNT);

const magick = findMagick();
console.log(`Using: ${magick}`);
console.log(`Extracting ${COUNT} frames from atlas…`);

// ---------------------------------------------------------------------------
// 1. Extract + resize each frame to a temp PNG
//    ImageMagick crop syntax:  WxH+X+Y
// ---------------------------------------------------------------------------
const framePaths = selected.map((key, i) => {
	const { frame } = atlasJson.frames[key];
	const dest = join(tmp, `frame-${String(i).padStart(3, '0')}.png`);

	im(magick, [
		atlasImagePath,
		'-crop',    `${frame.w}x${frame.h}+${frame.x}+${frame.y}`,
		'+repage',
		'-resize',  `${OUT_SIZE}x${OUT_SIZE}^`,  // ^ = cover (scale to fill, then crop)
		'-gravity', 'center',
		'-extent',  `${OUT_SIZE}x${OUT_SIZE}`,
		dest,
	]);

	return dest;
});

// ---------------------------------------------------------------------------
// 2. Smash frames into a raw horizontal strip
// ---------------------------------------------------------------------------
console.log('Assembling strip…');

const stripRaw = join(tmp, 'strip-raw.png');
im(magick, [...framePaths, '+append', stripRaw]);

// ---------------------------------------------------------------------------
// 3. Generate a film grain layer the same dimensions as the strip.
//
//    Technique:
//      - Start with a mid-grey canvas (neutral point for Soft-Light blend)
//      - Add Gaussian noise with -attenuate controlling intensity
//      - Optionally desaturate so the noise has no colour cast (more filmic)
//      - Composite over the strip with Soft-Light:
//          pixels brighter than 50% grey subtly lighten the base,
//          pixels darker than 50% grey subtly darken it —
//          mimicking the random silver-halide texture of analogue film.
// ---------------------------------------------------------------------------
console.log('Applying film grain…');

const stripWidth = OUT_SIZE * COUNT;
const grainPath  = join(tmp, 'grain.png');

const grainArgs = [
	'-size',      `${stripWidth}x${OUT_SIZE}`,
	'xc:gray(50%)',
	'-attenuate', String(GRAIN_SIGMA / 10),
	'+noise',     'Gaussian',
];

if (GRAIN_MONO) {
	// Strip colour from the noise so grain is purely luminance
	grainArgs.push('-colorspace', 'Gray', '-colorspace', 'sRGB');
}

grainArgs.push(grainPath);
im(magick, grainArgs);

// Composite grain over strip with Soft-Light blend mode
const stripGrained = join(tmp, 'strip-grained.png');
im(magick, [
	stripRaw,
	grainPath,
	'-compose',    'Soft-Light',
	'-composite',
	stripGrained,
]);

// ---------------------------------------------------------------------------
// 4. Export as WebP
// ---------------------------------------------------------------------------
im(magick, [
	stripGrained,
	'-quality', '82',
	outImage,
]);

// ---------------------------------------------------------------------------
// 5. Write JSON manifest
//    Frames sit at predictable x-offsets: x = i * OUT_SIZE, y = 0
// ---------------------------------------------------------------------------
const carouselJson = {
	meta: { size: { w: stripWidth, h: OUT_SIZE } },
	frames: Object.fromEntries(
		selected.map((key, i) => [
			key,
			{ frame: { x: i * OUT_SIZE, y: 0, w: OUT_SIZE, h: OUT_SIZE } },
		])
	),
};

writeFileSync(outJson, JSON.stringify(carouselJson, null, '\t'));

const kb = (readFileSync(outImage).byteLength / 1024).toFixed(1);
console.log(`✓  carousel.webp  ${kb} KB  (${COUNT} × ${OUT_SIZE}px, grain σ=${GRAIN_SIGMA})`);
console.log(`✓  carousel.json  (${COUNT} frames)`);