<script lang="ts">
	const modules = import.meta.glob('../assets/images/thumbnails/*.jpg', {
		eager: true,
		query: '?url',
		import: 'default'
	});
	const thumbnails: string[] = Object.values(modules) as string[];
</script>

<figure class="m-0 border-t border-current">
	<div class="flex items-baseline justify-between border-b border-current/20 py-[0.35rem]">
		<span class="font-sans text-[0.6rem] tracking-[0.08em] uppercase opacity-55"
			>From the archive</span
		>
	</div>
	<div
		class="grid grid-cols-[repeat(auto-fill,minmax(44px,1fr))] gap-0 max-[480px]:grid-cols-[repeat(auto-fill,minmax(32px,1fr))]"
	>
		{#each thumbnails as src, i (i)}
			<div class="aspect-3/4 overflow-hidden outline -outline-offset-[0.5px] outline-current/12">
				<img
					{src}
					alt=""
					draggable="false"
					loading="lazy"
					class="block h-full w-full object-cover object-top opacity-[0.82] saturate-[0.7] select-none"
				/>
			</div>
		{/each}
	</div>
</figure>
