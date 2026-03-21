import adapter from '@sveltejs/adapter-static';
import { mdsvex } from 'mdsvex';
import remarkCite from './src/lib/remark-cite.js';

/** @type {import('@sveltejs/kit').Config} */
const config = {
	extensions: ['.svelte', '.md'],
	preprocess: [
		mdsvex({
			extensions: ['.md'],
			remarkPlugins: [
				remarkCite
			]
		})
	],
	kit: { adapter: adapter() }
};

export default config;
