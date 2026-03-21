<script>
  import SideFloat from '$lib/components/SideFloat.svelte';
  import TooltipNote from '$lib/components/TooltipNote.svelte';
  import DonateCTA from '$lib/components/DonateCTA.svelte';
  import Chart from '$lib/components/Chart.svelte';
  import { Line, BarY, Dot, ColorLegend, RuleY } from 'svelteplot';

  const wordCount = [
    { book: 'The Fellowship of the Ring', words: 187000 },
    { book: 'The Two Towers', words: 156000 },
    { book: 'The Return of the King', words: 137000 },
    { book: 'The Hobbit', words: 95000 },
    { book: 'The Silmarillion', words: 130000 },
  ];

  const mortalityByChapter = [
    { chapter: 1, deaths: 0 },
    { chapter: 3, deaths: 0 },
    { chapter: 5, deaths: 2 },
    { chapter: 7, deaths: 0 },
    { chapter: 9, deaths: 1 },
    { chapter: 11, deaths: 0 },
    { chapter: 13, deaths: 3 },
    { chapter: 15, deaths: 1 },
    { chapter: 17, deaths: 8 },
    { chapter: 19, deaths: 5 },
    { chapter: 21, deaths: 12 },
    { chapter: 23, deaths: 34 },
    { chapter: 25, deaths: 47 },
    { chapter: 27, deaths: 89 },
    { chapter: 29, deaths: 156 },
    { chapter: 31, deaths: 210 },
    { chapter: 33, deaths: 342 },
    { chapter: 35, deaths: 580 },
    { chapter: 37, deaths: 1200 },
    { chapter: 39, deaths: 2400 },
    { chapter: 41, deaths: 890 },
    { chapter: 43, deaths: 120 },
    { chapter: 45, deaths: 15 },
    { chapter: 47, deaths: 3 },
    { chapter: 50, deaths: 0 },
    { chapter: 52, deaths: 0 },
    { chapter: 55, deaths: 0 },
    { chapter: 58, deaths: 0 },
    { chapter: 62, deaths: 0 },
  ];

  const characters = [
    { name: 'Aragorn', lines: 220, scenes: 78, race: 'Men' },
    { name: 'Gandalf', lines: 340, scenes: 65, race: 'Maiar' },
    { name: 'Frodo', lines: 260, scenes: 88, race: 'Hobbits' },
    { name: 'Sam', lines: 210, scenes: 82, race: 'Hobbits' },
    { name: 'Legolas', lines: 90, scenes: 52, race: 'Elves' },
    { name: 'Gimli', lines: 95, scenes: 50, race: 'Dwarves' },
    { name: 'Pippin', lines: 140, scenes: 58, race: 'Hobbits' },
    { name: 'Merry', lines: 130, scenes: 55, race: 'Hobbits' },
    { name: 'Boromir', lines: 60, scenes: 22, race: 'Men' },
    { name: 'Faramir', lines: 55, scenes: 18, race: 'Men' },
    { name: 'Gollum', lines: 150, scenes: 35, race: 'Hobbits' },
    { name: 'Theoden', lines: 70, scenes: 20, race: 'Men' },
    { name: 'Eowyn', lines: 45, scenes: 15, race: 'Men' },
    { name: 'Treebeard', lines: 40, scenes: 8, race: 'Ents' },
    { name: 'Elrond', lines: 50, scenes: 12, race: 'Elves' },
    { name: 'Galadriel', lines: 35, scenes: 7, race: 'Elves' },
    { name: 'Saruman', lines: 65, scenes: 14, race: 'Maiar' },
    { name: 'Sauron', lines: 5, scenes: 10, race: 'Maiar' },
  ];
</script>

In the sixty-odd years since its publication, Tolkien's <TooltipNote note="J.R.R. Tolkien published The Lord of the Rings in three volumes between 1954 and 1955, though he regarded it as a single work.">*The Lord of the Rings*</TooltipNote> has been translated into at least 38 languages and sold over 150 million copies. But how much do we actually know about the text itself? We ran the numbers.

What follows is a quantitative look at Middle-earth: word counts, body counts, dialogue distributions, and the curious demographics of the Fellowship. None of this is canon-critical scholarship. Think of it as the kind of analysis Saruman might have commissioned if he'd had a data team instead of an army.

## The Weight of Middle-earth

Tolkien was not, by any measure, a concise writer. *The Fellowship of the Ring* alone runs to 187,000 words, roughly three times the length of a typical novel. Across the five major works, the total corpus exceeds 700,000 words, not counting appendices, letters, or posthumous fragments edited by Christopher Tolkien.

<Chart
  title="Word Count by Book"
  subtitle="Tolkien's five major Middle-earth works"
  source="Source: Tolkien Estate, various editions"
  breakout
>
  <BarY data={wordCount} x="book" y="words" sort={{ x: "y", order: "descending" }} />
</Chart>

<SideFloat side="right">

**A note on counting.** These figures use the standard Houghton Mifflin editions. Appendices are excluded, which trims *Return of the King* by roughly 20,000 words. The Silmarillion count includes the Ainulindale and Valaquenta.

</SideFloat>

The disparity is striking. *Fellowship* is nearly twice the length of *The Hobbit*, a book originally written for children. Tolkien himself noted in a letter to his publisher that the story had "grown in the telling," a phrase that now reads as one of literary history's great understatements.

## The Mortality Curve

One of the persistent criticisms of Tolkien is that his world is too gentle, too pastoral. The data suggests otherwise. We tracked named and implied casualties across the narrative arc of *The Lord of the Rings*, using a composite chapter index that spans all three volumes.

<Chart
  title="Cumulative Named & Implied Deaths"
  subtitle="Across the full narrative arc of The Lord of the Rings"
  source="Source: Manual annotation of text, Tolkien Gateway cross-reference"
  note="Chapter index is composite across all three volumes. Battle of Pelennor Fields = ch. 35-39."
  breakout
>
  <Line data={mortalityByChapter} x="chapter" y="deaths" />
  <RuleY data={[0]} />
</Chart>

The curve is exponential through the middle third of the story, peaking sharply at the <TooltipNote note="The Battle of Pelennor Fields, fought on March 15 T.A. 3019, is the largest battle depicted in the narrative. Tolkien's own estimates suggest around 6,000 casualties on the side of Gondor alone.">Battle of Pelennor Fields</TooltipNote> before collapsing back to zero in the Shire chapters. The shape is remarkably similar to a classical epidemic curve, which is perhaps not accidental: Tolkien served in the Battle of the Somme, and the rhythms of mass death were not abstract to him.

## Who Gets to Speak?

Not everyone in the Fellowship gets equal airtime. We counted lines of dialogue attributed to each major character across Peter Jackson's film trilogy, a useful proxy for narrative weight. The results confirm what most readers suspect: this is fundamentally a story about Gandalf, Frodo, and Aragorn, with everyone else in supporting roles.

<Chart
  title="Dialogue & Screen Presence"
  subtitle="Lines of dialogue vs. number of scenes, by race"
  source="Source: Film script analysis, LOTR Project fan database"
  breakout
  maxWidth="800px"
  r={{ range: [3, 24] }}
>
  <Dot data={characters} x="lines" y="scenes" fill="race" r="lines" />
  <ColorLegend />
</Chart>

The scatter reveals a clear hierarchy. Hobbits dominate both axes, which makes sense: this is their story. But note Gandalf's outlier position: more lines than anyone, but fewer scenes than the four hobbits. He speaks with density. Sauron, by contrast, occupies the bottom-left corner: ten scenes, five lines. The Dark Lord is defined by absence.

<SideFloat side="left">

**The Gollum problem.** We classified Gollum as a Hobbit (he was once Smeagol, a Stoor). This is debatable. Reclassifying him as his own category would reduce the Hobbit cluster's apparent dominance, but wouldn't change the overall shape of the distribution.

</SideFloat>

What's most interesting is the racial clustering. Elves form a tight, low-dialogue group. Dwarves are represented by a single data point (Gimli). The Maiar, despite being the most powerful beings in the story, are split between Gandalf's loquacity and Sauron's near-silence. Power, in Middle-earth, is inversely correlated with speech.

## Conclusions

The numbers tell a story that the text alone doesn't quite. Tolkien's world is heavier, bloodier, and more structurally unequal than its reputation suggests. The pastoral Shire chapters that bookend the narrative are not the norm; they are the exception, a brief window of peace in a dataset dominated by escalating violence and concentrated narrative power.

None of which diminishes the work. If anything, the data makes Tolkien's achievement clearer: he built a world with the statistical properties of a real one, complete with power laws, exponential growth curves, and deeply unequal distributions. The fact that it also contains poetry, invented languages, and a consistent lunar calendar is, frankly, showing off.

<DonateCTA />
