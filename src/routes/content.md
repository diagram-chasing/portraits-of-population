<script>
  import SideFloat from '$lib/components/SideFloat.svelte';
  import TooltipNote from '$lib/components/TooltipNote.svelte';
  import DonateCTA from '$lib/components/DonateCTA.svelte';
</script>

Opening paragraph. Use <TooltipNote note="This text appears in a popover on click">annotated terms</TooltipNote> for inline references to sources, definitions, or asides.

Inline Svelte components must stay on the same line as surrounding text — a newline before or after the tag breaks the paragraph into a separate block. This is an mdsvex constraint.

## Section Heading

Body text goes here. Paragraphs are automatically constrained to `--content-width` (600px) with comfortable reading line-height.

<SideFloat side="right">

**Pull quote or sidebar.** This floats right of the prose on wider screens and stacks below on mobile.

</SideFloat>

More body text continues here. The `SideFloat` component needs blank lines inside for its children to be processed as markdown. Story-specific visual treatment goes in `story.css`.

<DonateCTA />
