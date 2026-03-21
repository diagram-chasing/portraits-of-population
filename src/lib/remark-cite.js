import { visit } from 'unist-util-visit';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

/**
 * Remark plugin for pandoc-style citations: [@key]
 *
 * Reads a CSL-JSON file exported from Zotero and replaces citation markers
 * with linked inline references like (Gamgee, 3019).
 *
 * Usage in svelte.config.js:
 *   remarkPlugins: [remarkCite]
 *
 * In markdown: [@stewards-census]
 *
 * The markdown parser treats [@key] as a shortcut linkReference node
 * with identifier "@key". This plugin replaces those nodes with HTML
 * citation anchors.
 */
export default function remarkCite(options = {}) {
	const bibPath = options.bibPath ?? 'src/lib/data/references.json';
	const entries = {};

	try {
		const raw = readFileSync(resolve(process.cwd(), bibPath), 'utf-8');
		const parsed = JSON.parse(raw);
		for (const entry of parsed) {
			entries[entry.id] = entry;
		}
	} catch {
		// No bibliography file — citations will render as [@key]
	}

	return (tree) => {
		visit(tree, 'linkReference', (node, index, parent) => {
			if (!parent || index === undefined) return;

			const id = node.identifier;
			if (!id?.startsWith('@')) return;

			const key = id.slice(1);
			const entry = entries[key];
			if (!entry) return;

			const label = formatCite(entry);

			parent.children.splice(index, 1, {
				type: 'html',
				value: `<a href="#ref-${key}" class="cite">${label}</a>`
			});
		});
	};
}

function formatCite(entry) {
	const surname =
		entry.author?.[0]?.family ??
		entry.editor?.[0]?.family ??
		'?';
	const year = entry.issued?.['date-parts']?.[0]?.[0] ?? '';
	const names =
		entry.author?.length > 2
			? `${surname} et al.`
			: entry.author?.length === 2
				? `${surname} & ${entry.author[1].family}`
				: surname;

	return year ? `(${names}, ${year})` : `(${names})`;
}
