// See https://svelte.dev/docs/kit/types#app.d.ts
// for information about these interfaces
declare global {
	namespace App {
		// interface Error {}
		interface Locals {
			analyticsID?: string;
			baseUrl?: string;
		}
		// interface PageData {}
		// interface PageState {}
		// interface Platform {}
	}
}

declare module '*.csv' {
	const data: Record<string, string>[];
	export default data;
}

declare module '*.md' {
	import type { Component } from 'svelte';
	const component: Component;
	export default component;
}

export {};
