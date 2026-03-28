<script lang="ts">
	import booksStackSrc from '$lib/assets/books-stack.webp';
</script>

<div
	class="mx-4 my-10 flex max-w-xl items-center gap-5 border border-border bg-white px-6 py-5 sm:mx-auto"
>
	<img
		src={booksStackSrc}
		alt=""
		aria-hidden="true"
		class="h-20 w-auto shrink-0 mix-blend-multiply dark:mix-blend-normal"
		draggable="false"
	/>
	<div>
		<p class="font-serif text-sm leading-relaxed text-foreground/80">
			We've put all the Portrait of Population booklets on the Internet Archive. <a
				href="https://archive.org/details/@diagram_chasing?query=subject%3A%22Portrait+of+Population%22"
				target="_blank"
				rel="noopener noreferrer"
				class="font-sans text-foreground underline underline-offset-2 transition-opacity hover:opacity-60"
			>
				Browse them in full on Archive.org
			</a>
			full, or keep reading to explore the graphics we've extracted from them.
		</p>
	</div>
</div>
