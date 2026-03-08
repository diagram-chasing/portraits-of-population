#!/usr/bin/env node

/**
 * Post-processes ai2svelte .svelte outputs to replace runtime
 * assetsPath URL strings with Vite-compatible static imports.
 *
 * Usage: node scripts/fix-ai2svelte-imports.js
 */

import { readdirSync, readFileSync, writeFileSync } from "fs";
import { join, basename, extname } from "path";

const AI2SVELTE_DIR = new URL(
	"../src/lib/ai2svelte",
	import.meta.url
).pathname;
const ASSETS_PREFIX = "$lib/assets/images/graphics";

// Match the ai2svelte background-image pattern:
// url({ assetsPath.replace(new RegExp('/([^/.]+)$'), '/$1/') || '/' }images/graphics/some-file.png)
const BG_URL_RE =
	/url\(\{\s*assetsPath\.replace\(new RegExp\('[^']+'\),\s*'[^']+'\)\s*\|\|\s*'[^']+'\s*\}images\/graphics\/([^)]+)\)/g;

function filenameToVarName(filename) {
	const name = basename(filename, extname(filename));
	// samples-XL-1200px -> samplesXL1200px
	return name
		.replace(/[^a-zA-Z0-9]+(.)/g, (_, c) => c.toUpperCase())
		.replace(/^(.)/, (_, c) => c.toLowerCase());
}

function processFile(filePath) {
	let content = readFileSync(filePath, "utf-8");

	// Collect all image filenames
	const images = new Map();
	for (const match of content.matchAll(BG_URL_RE)) {
		const filename = match[1];
		if (!images.has(filename)) {
			images.set(filename, filenameToVarName(filename));
		}
	}

	if (images.size === 0) {
		console.log(`  ${basename(filePath)}: no image URLs found, skipping`);
		return;
	}

	// Build import statements
	const imports = [...images.entries()]
		.map(([file, varName]) => `\timport ${varName} from '${ASSETS_PREFIX}/${file}';`)
		.join("\n");

	// Replace background-image URLs with import variables
	content = content.replace(BG_URL_RE, (_, filename) => {
		return `url({${images.get(filename)}})`;
	});

	// Remove assetsPath from props since it's no longer needed
	// Pattern: assetsPath = '/', or assetsPath = '/something/',
	content = content.replace(
		/\s*assetsPath\s*=\s*'[^']*',?\s*/g,
		(match) => {
			// If it was the only prop or last prop, clean up
			return " ";
		}
	);
	// Clean up empty props: let { } = $props();
	content = content.replace(
		/let\s*\{\s*\}\s*=\s*\$props\(\);?\n?/,
		""
	);
	// Clean up trailing comma in remaining props
	content = content.replace(/,\s*\}\s*=\s*\$props\(\)/, " } = $props()");

	// Insert imports after the <script> tag
	content = content.replace(
		/(<script[^>]*>)\n/,
		`$1\n${imports}\n`
	);

	writeFileSync(filePath, content);
	console.log(
		`  ${basename(filePath)}: replaced ${images.size} image(s) with imports`
	);
}

console.log(`Processing ai2svelte files in ${AI2SVELTE_DIR}...`);
const files = readdirSync(AI2SVELTE_DIR).filter((f) => f.endsWith(".svelte"));

if (files.length === 0) {
	console.log("  No .svelte files found.");
} else {
	for (const file of files) {
		processFile(join(AI2SVELTE_DIR, file));
	}
}
console.log("Done.");
