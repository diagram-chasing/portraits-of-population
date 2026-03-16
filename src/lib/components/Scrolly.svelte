<script lang="ts">
	import { onMount } from 'svelte';
	import type { Snippet } from 'svelte';

	interface Props {
		root?: HTMLElement | null;
		top?: number;
		bottom?: number;
		increments?: number;
		value?: number | undefined;
		children?: Snippet;
	}

	let {
		root = null,
		top = 0,
		bottom = 0,
		increments = 100,
		value = $bindable(undefined),
		children
	}: Props = $props();

	let steps: number[] = [];
	let threshold: number[] = [];
	let nodes: HTMLElement[] = [];
	let intersectionObservers: IntersectionObserver[] = [];
	let container: HTMLElement;

	const mostInView = () => {
		let maxRatio = 0;
		let maxIndex = 0;
		for (let i = 0; i < steps.length; i++) {
			if (steps[i] > maxRatio) {
				maxRatio = steps[i];
				maxIndex = i;
			}
		}
		value = maxRatio > 0 ? maxIndex : undefined;
	};

	const createObserver = (node: HTMLElement, index: number) => {
		const handleIntersect = (e: IntersectionObserverEntry[]) => {
			steps[index] = e[0].intersectionRatio;
			mostInView();
		};

		const marginTop = top ? top * -1 : 0;
		const marginBottom = bottom ? bottom * -1 : 0;
		const rootMargin = `${marginTop}px 0px ${marginBottom}px 0px`;
		const options = { root, rootMargin, threshold };

		if (intersectionObservers[index]) intersectionObservers[index].disconnect();

		const io = new IntersectionObserver(handleIntersect, options);
		io.observe(node);
		intersectionObservers[index] = io;
	};

	const update = () => {
		if (!nodes.length) return;
		nodes.forEach(createObserver);
	};

	$effect(() => {
		// Re-run update if top or bottom changes
		top;
		bottom;
		update();
	});

	onMount(() => {
		for (let i = 0; i < increments + 1; i++) {
			threshold.push(i / increments);
		}
		nodes = Array.from(container.querySelectorAll(':scope > *'));
		update();
	});
</script>

<div bind:this={container}>
	{@render children?.()}
</div>
