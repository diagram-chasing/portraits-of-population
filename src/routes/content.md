<script>
	import Video from '$lib/components/Video.svelte';
	import DocExtract from '$lib/components/DocExtract.svelte';
	import Marimekko from '$lib/components/charts/Marimekko.svelte';
	import ComparisonWall from '$lib/components/ComparisonWall.svelte';
	import TsneExplorer from '$lib/components/TsneExplorer.svelte';
</script>

The Indian government's digital census library houses nearly 8,000 documents. Unless you are deeply interested in the subject, these records are precisely what you would expect from Indian bureaucracy. They consist of dry appendixes, endless tables, and granular reports devoid of any narrative element, primarily because the intended audience was the administration itself, scientists, researchers, economists and other specialists. Officials themselves acknowledged this reality, noting that while the census is a "mine of information," it remains a "distant, uninteresting, even intimidating, corpus" for the common reader.

For example, here is a quick scroll through nearly 900 pages of the '1961 Census General Report'. Apart from the handful of maps that appear in the first few pages, the document is quite monotonous to read.

<Video />

Each decade of the Census improved upon the one before it. The 1971 and 1981 Censuses, however, produced something new alongside the usual volumes. Using charts, maps, illustrations, and photographs, the government translated its own data into an entirely different format through the *A Portrait of Population* series, one that was not made for specialists and researchers but for everyday readers.

Before we look at the documents themselves, we should consider what changed to make this seem necessary. This move toward telling stories about population and demographics didn't happen by itself, and it's best to look at it in the context of world history at the time.

In the 1960s and 1970s, conversations surrounding population growth, resource depletion, and family planning took on a newfound urgency worldwide. In 1968, the publication of the bestselling book *The Population Bomb* by American biologist Paul Ehrlich sparked a global anxiety regarding unchecked population growth, warning of mass starvation and societal upheaval. A report published a few years later called *The Limits to Growth* used "futuristic computer modeling" to show that unchecked population and economic growth would destroy the world's economic and ecological systems. These conversations in intellectual circles found their way into international development policy. The World Bank and the United Nations began to promote this global awareness actively, dedicating significant institutional resources to 'population education'. The UN would even go on to declare 1974 as the 'World Population Year', and therefore among member countries, this was the defining agenda of the times.

The consequences of this agenda played out very differently depending on where you were. In China, control measures would eventually lead to the brutally enforced one-child policy. In India, the 1970s saw the government push mass forced-sterilization programs. People had to get sterilized to get ration cards, electricity, and to go to school. In 1975, more than eight million men and women in India were sterilized, which is a dark time in the history of this issue.

A softer (saner?) voice was used in the same campaign through public awareness campaigns, educational films, and slogans about family planning. The youth, it was decided, must also be educated about population growth at a foundational level, before they became the population problem themselves. In 1969, the Ministry of Education organized the first national seminar on population education, with the objective of defining a plan of action for curriculum at different stages of schooling.

It was in this same year that Home Minister Y.B. Chavan addressed the Census Conference in August 1969, speaking to the superintendents and officials preparing for the upcoming 1971 Census. Towards the end of his speech, he set down his expectations for those who were in the room: how might census data be made interesting and educational to the common man? How might it be made attractive enough to actually read?

The *Portrait of Population* publications seem to have been the answer. The series' purpose was to simplify demographic data so that high school and college students could understand it. It took data that would have filled hundreds of specialized volumes and turned it into something that a casual reader could easily understand. The creators were aware of both the ambition and the difficulty of the task:

<DocExtract citation="Census of India, 1971 — Introduction">

"This attempt to produce a <mark>popular version of the large census data for the general reader</mark> is an important innovation of the 1971 Indian census. Census publications concerning even a State run into a number of volumes. It is not possible for those who are not specialists to go through them all. At the same time, the basic information contained in the hundreds of census tables is rich and of significance to a much larger number of the public than is likely to consult the census series."

</DocExtract>

<DocExtract citation="Census of India, 1981">

"At the time of the 1971 Census was therefore, conceived of bringing the essential Census information together in handy and readable volumes with such lay and average readers and students in view. [...] It will be realized that it is not easy to convert dry facts and statistics into flowing narration. Very few indeed can be gifted with the talent of a Jawaharlal Nehru or a C. Rajagopalachari or a Hendrik van Loon or a Minoo Masani for writing about history or mythology or economics in an absorbing, story-telling style."

</DocExtract>

Despite this, the text is clear and easy to understand, and each main idea is supported by illustrations. The documents, written at the state level, share a common template in terms of structure framed by titles such as 'How Many Are We?' or 'The Religions We Follow' and explain terms like what a 'village' or a 'taluk' is, how sex ratios are calculated, and what a dependency ratio means. They also always do so from the perspective of that particular state, which localizes the learning in the reader's surrounding environment.

Each state also had its own artists, draughtsmen, and cartographers, who brought their own distinct styles to the same subject. The range is wide, from fairly minimal line charts to pictograms to entirely non-standard illustrations visualizing the same underlying data. Some of the most striking examples are of dependency ratios, where artists quite literally depicted dependents being carried by other demographics.


<div class="breakout max-w-7xl mx-auto">
	<ComparisonWall />
</div>


Half a century later, what makes these documents worth looking at is the tremendous and earnest effort being made to render this data interesting and engaging. This was before data visualization became cheaper to produce digitally, which means every chart, every pictogram, and every illustrated comparison was an expensive decision in terms of time and effort. One can imagine the writers, artists, and designers who produced these documents thinking about what would actually land with a reader holding this pamphlet.

<Marimekko />

When the 1991 census arrived, this kind of effort would have become harder to justify. Digital data was now being created and could be visualized through consistent, repeatable software that was easier to make, faster to produce, and not as reliant on the personal taste of a state-level draughtsman. Although the *Portrait of Population* series technically continued into the 1990s and beyond, the visual character that had previously been present in these census documents generally did not.

And so what began as an effort in state messaging, originating in the global population panic of the 1970s, has left us with a beautiful and unrepeatable collection of Indian graphical aesthetics from that era.

We have extracted, categorized, and made searchable nearly 700 visualizations from public documents. We'll continue to add to the archive as we discover more. You can explore it below.

<div class="breakout px-4 pb-16 md:pb-20">
<TsneExplorer />
</div>
