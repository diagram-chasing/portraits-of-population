<script>
	import { Button } from '$lib/components/ui/button/index.js';
	import { BookOpen } from '@lucide/svelte';
	import TimelineVideo from '$lib/components/TimelineVideo.svelte';
	import DocumentExtract from '$lib/components/DocumentExtract.svelte';
	import Gallery from '$lib/components/Gallery.svelte';
	import Explorer from '$lib/components/Explorer.svelte';
	import SideFloat from '$lib/components/SideFloat.svelte';
	import ImageFrame from '$lib/components/ImageFrame.svelte';
	import TooltipNote from '$lib/components/TooltipNote.svelte';
	import DonateCTA from '$lib/components/DonateCTA.svelte';
	import DistributionChart from '$lib/components/DistributionChart.svelte';
	import ComicPanel from '$lib/components/ComicPanel.svelte';
	import comic1Src from '$lib/assets/comic-1.png';
	import goaSrc from '$lib/assets/images/goa.jpg';
	import ComicScrolly from '$lib/components/ComicScrolly.svelte';
	import DocumentReader from '$lib/components/DocumentReader.svelte';
</script>

The Indian government’s digital census library houses nearly 8,000 documents. Unless you are deeply interested in the subject, these records are precisely what you would expect from Indian bureaucracy. They consist of dry appendixes, endless tables, and granular reports devoid of any narrative element. Officials themselves acknowledged this reality, noting that while the census is a "mine of information," it remains a "distant, uninteresting, even intimidating, corpus" for the common reader.


<div class="my-12">
	<ComicPanel src={comic1Src} alt="Census official buried in stacks of census volumes" >
	"The census knew everything about the people. The people knew almost nothing about the census."
	</ComicPanel>
</div>


For example, here is a quick scroll through nearly 900 pages of the '1961 Census General Report'. Apart from the handful of maps that appear in the first few pages, the document is quite tedious to go through.

<TimelineVideo />

This is a fairly representative sample of what these documents can look like, which is primarily because the intended audience are usually the administration itself, scientists, researchers, economists and other specialists. For this group, the various series of Census documents are a utility and starting points for further analysis.

The 1971 and 1981 Censuses, however, produced something new alongside the usual volumes. Using a more narrative writing style coupled with charts, maps, illustrations, and photographs, the government translated its own data into an entirely different format through the *A Portrait of Population* series, one that was not made for specialists and researchers but for everyday readers.

<DocumentExtract citation="Foreword, A Portrait of Population 1971" authorName="A. Chandra Sekhar" authorTitle="Registrar General, India">

"This attempt to produce a <mark>popular version of the large census data for the general reader is an important innovation</mark>... [...] It is not possible for those who are not specialists to go through [the volumes]. At the same time, the basic information [...] is rich and of significance to a much larger number of the public..."

</DocumentExtract>

<ComicScrolly/>


That answer appears to have included the Portrait of Population publications, which were introduced by Mr. A. Chandra Sekhar, the Census Commissioner for the 1971 Census. The series' purpose, as we know now, was to simplify demographic data so that anyone could understand it. The authors were aware of both the ambition and the difficulty of the task, acknowledging that this was challenging to do. Mostly because, well, how interesting can you make the census for an average person?

<DocumentExtract citation="Foreword, A Portrait of Population 1981" authorName="Vijay S. Verma" authorTitle="Registrar General, India">

"[The] 1971 Census... conceived of bringing the essential <mark>Census information together in handy and readable volumes with such lay and average readers and students in view.</mark> [...] [But] <mark>it is not easy to convert dry facts and statistics into flowing narration.</mark> Very few indeed can be gifted with the talent of a Jawaharlal Nehru [...] for writing in an absorbing, story-telling style."
</DocumentExtract>

Despite this admission, the text in these documents is clear, easy to understand and as interesting as a census document can possibly read.  Each booklet is written at the state level and between each other share a common structure, framed by titles such as 'How Many Are We?' or 'The Religions We Follow' and explain terms like what a village or a <TooltipNote note="An administrative subdivision smaller than a district, roughly equivalent to a county.">taluk</TooltipNote> is, how sex ratios are calculated, and what a <TooltipNote note="A measure of how many people who can't support themselves (children, elderly) exist for every person of working age.">dependency ratio</TooltipNote> means. They also always do so from the perspective of that particular state, which localizes the learning in the reader's familiar environment.


Each state also had its own artists, <TooltipNote note="Technical illustrators who drew charts, maps, and diagrams by hand">draughtsmen</TooltipNote>, and cartographers, who brought their own distinct styles to the same subject. The range is wide, from fairly minimal line charts to pictograms to entirely non-standard illustrations visualizing the same underlying data. Some of the most striking examples are of dependency ratios, where artists quite literally depicted dependents being carried by other demographics.


<div class="breakout max-w-7xl mx-auto">
    <Gallery />
</div>

The books introduce topics within each state in their own unique way, with a mix of facts and some personal takes on local myths and culture. For instance, *Mizoram* touches on tribal spirits and traditional farming, while the *Mysore* booklet highlights local crafts like silver work from Bidar and traditional saris, and *Himachal Pradesh* contrasts the snowy views loved by tourists with the tough reality locals face just to make a living through difficult farming. These accounts should be read with a slightly critical eye, as the authors will naturally emphasize certain perspectives over others, particularly on subjects like religion. Nevertheless, these descriptions provided a useful tool for someone living far away, such as in Haryana, to learn about and discuss regions of the country that they had never even been to.


<div class="my-10">
	<DocumentReader />
</div>


<div class="md:block hidden">
	<SideFloat side="right" width="50%">
		<ImageFrame src={goaSrc} alt="Portrait of Population: Goa page showing India's share in world area and population" caption="Goa, Daman & Diu: A Portrait of Population, 1971" class="max-w-xs md:mx-0 mx-auto" />
	</SideFloat>
</div>

Comparison of individual Indian states to other countries as a way of emphasizing the scale of numbers is a recurring pattern. For example, The Portrait of Population: Goa describes how India supports 15% of the world's population on only 2.4% of the land, with a graphic above it noting that every 7th person in the world is an Indian.

<div class="md:hidden block">
	<SideFloat side="right" width="50%">
		<ImageFrame src={goaSrc} alt="Portrait of Population: Goa page showing India's share in world area and population" caption="Goa, Daman & Diu: A Portrait of Population, 1971" class="max-w-xs md:mx-0 mx-auto" />
	</SideFloat>
</div>

In the same document, <TooltipNote note="Formerly Portuguese colonies on India's west coast, annexed by India in 1961, among the smallest administrative units at the time">Goa and Daman & Diu</TooltipNote>, though 'rather insignificant' compared to other states, are noted to have a collective population still larger than Luxembourg, or the Republic of Congo. There are often remarks at the end of these comparisons to emphasize once again that India's population is growing at an alarming rate and it is important to understand so.



<div class="breakout breakout-xl">
<DistributionChart />
</div>

Half a century later, what makes these documents worth looking at is the tremendous and earnest effort being made to render this data interesting and engaging. This was before data visualization became cheaper to produce digitally, which means every chart, every pictogram, and every illustrated comparison was an expensive decision in terms of time and effort, especially within the already stretched departments of the government. One can imagine the writers, artists, and designers (because that is what they were, even if the bureaucracy had not used those words) who produced these documents thinking about what would land with a reader holding this pamphlet.


When the 1991 census arrived, the approach to map-making and data visualization had begun the shift toward automation. The government recognized that the "traditional way of mapping requires much time for processing of paper originals" and sought to modernize its approach.

<DocumentExtract citation="Proceedings of Workshop on Census Cartography, 1991" authorName="Minati Ghosh" authorTitle="Deputy Registrar General (Map)">

"The present <mark>traditional way of mapping requires much time for processing of paper originals</mark> and getting them printed... The modernisation of cartographic data dissemination will enable the organisation to <mark>bring out the results very quickly</mark> for wide applications... to introduce computer aided mapping which has been envisaged..."

</DocumentExtract>

In December 1991, the Office of the <TooltipNote note="The senior official heading the Census of India and responsible for civil registration of births and deaths">Registrar General of India</TooltipNote> hosted a workshop on 'Census Cartography' specifically to train researchers and cartographers from various states in 'Digital Mapping' and computer-assisted design. Using new tools and GIS software, the goal was to "enhance data dissemination through computer graphics at a much faster speed". While these workshops focused explicitly on maps, it is easy to see how this overarching push for digital efficiency would have entered into all forms of data visualization. It is reasonable to assume that as officials were trained to use the same software tools, the styles and tastes of individual draughtsmen gave way to the defaults of shared programs.

And so what might have begun as an effort in state messaging, originating in the global population panic of the 1970s, has left us with a beautiful and unrepeatable collection of Indian graphical aesthetics from that era, before we had started to move closer and closer to standardized outputs.

We have extracted, categorized, and made nearly 700 visualizations from these documents searchable. You can search, filter, explore and click each image to know more, as well as open to that graphic directly within the census document in our collection on the <a target="_blank" class="link" href="https://archive.org/search?query=subject%3A%22Portrait+of+Population%22">Internet Archive.</a> We'll continue to add to the archive as we discover more, and there are undoubtedly more. Start by clicking 'How to use the archive' to know more, or just explore it yourself below!





<div id="explorer" class="breakout px-4 -mt-6 pb-16 md:pb-20">
<Explorer />
</div>
<div class="my-12 px-4">
	<DonateCTA />
</div>
<div class="methodology  px-4 pt-8 pb-4 mb-6 md:px-0">


## Methodology

Source documents were acquired from the website of the <a href="https://censusindia.gov.in" class="methodology-link">Office of the Registrar General, India</a>. We used Python's <a href="https://layout-parser.github.io" class="methodology-link">LayoutParser</a> to extract tables and figures from the PDF files and run basic OCR. <a href="https://deepmind.google/technologies/gemini/flash/" class="methodology-link">Gemini Flash</a> categorized these visualizations by identifying bar charts, choropleth maps, pie charts, and more, along with generated descriptive titles for the light box gallery views. This process created a collection of around 1,700 valid images. To ensure everything was accurate, we manually reviewed the entire dataset and reclassify, rotate, crop, and re-tag individual images as needed.

The website is built with <a href="https://svelte.dev/docs/kit/introduction" class="methodology-link">SvelteKit</a> and <a href="https://www.shadcn-svelte.com" class="methodology-link">Shadcn-Svelte</a>. For the "similarity" view, a Python script analyses the visual features of the images and uses a <a href="https://scikit-learn.org/stable/modules/generated/sklearn.manifold.TSNE.html" class="methodology-link">t-SNE</a> algorithm to cluster similar images together. We use <a href="https://github.com/Quasimondo/RasterFairy" class="methodology-link">Raster Fairy by Mario Klingemann</a> to force these organic clusters into a structured grid. The "state" view relies on a custom script that uses an Indian states GeoJSON (sourced from <a href="https://indiaviz.org/post/india_states_shapefile/" class="methodology-link">IndiaViz</a>) to organize the images geographically. It generates a cluster of grid squares for each state based on how many images are its, automatically nudging the clusters apart to prevent overlaps while maintaining the rough shape of India's map. <a href="https://pixijs.com" class="methodology-link">PixiJS</a> is used to finally render the interactive explorer.

## AI Declaration

No text (apart from the taxonomy for charts, their titles and tags) in this story was 'generated' or written by AI. The authors wrote and rewrote words, and used <a class="methodology-link" href="https://languagetool.org">LanguageTool</a> only for grammar and spellchecks. The artwork was created using the classical technique of thinking about things and subsequently illustrating them by moving one's hands.

The author did use Claude for coding assistance, meaning internal logic, layout algorithms, and scripting may have been partially LLM-generated.
</div>


