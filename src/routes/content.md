<script>
  import SideFloat from '$lib/components/SideFloat.svelte';
  import TooltipNote from '$lib/components/TooltipNote.svelte';
  import DonateCTA from '$lib/components/DonateCTA.svelte';
  import Chart from '$lib/components/Chart.svelte';
  import Methodology from '$lib/components/Methodology.svelte';
  import Bibliography from '$lib/components/Bibliography.svelte';
  import { Line, BarY, Dot, RuleY } from 'svelteplot';
  import refs from '$lib/data/references.json';

  const population = [
    { city: 'Minas Tirith', pop: 50000 },
    { city: 'Edoras', pop: 3200 },
    { city: 'Hobbiton', pop: 1400 },
    { city: 'Rivendell', pop: 800 },
    { city: 'Osgiliath', pop: 120 },
    { city: 'Bree', pop: 2600 },
    { city: 'Dol Amroth', pop: 12000 },
    { city: 'Laketown', pop: 4500 },
  ];

  const minasTirithOccupancy = [
    { year: 2950, rate: 92 },
    { year: 2960, rate: 88 },
    { year: 2970, rate: 81 },
    { year: 2980, rate: 74 },
    { year: 2990, rate: 65 },
    { year: 3000, rate: 58 },
    { year: 3005, rate: 52 },
    { year: 3010, rate: 47 },
    { year: 3015, rate: 41 },
    { year: 3018, rate: 38 },
    { year: 3019, rate: 34 },
  ];

  const settlements = [
    { name: 'Minas Tirith', density: 420, walkability: 85, type: 'Fortified' },
    { name: 'Hobbiton', density: 35, walkability: 95, type: 'Rural' },
    { name: 'Edoras', density: 180, walkability: 72, type: 'Fortified' },
    { name: 'Rivendell', density: 12, walkability: 98, type: 'Elven' },
    { name: 'Bree', density: 90, walkability: 88, type: 'Market town' },
    { name: 'Osgiliath', density: 5, walkability: 15, type: 'Ruins' },
    { name: 'Laketown', density: 310, walkability: 60, type: 'Market town' },
    { name: 'Dol Amroth', density: 200, walkability: 78, type: 'Fortified' },
    { name: 'Isengard', density: 650, walkability: 10, type: 'Industrial' },
    { name: 'Lothlorien', density: 8, walkability: 99, type: 'Elven' },
    { name: 'Moria', density: 0, walkability: 5, type: 'Ruins' },
  ];
</script>

In the seventy years since Steward Ecthelion II began fortifying the Pelennor Wall, <TooltipNote note="The Rammas Echor was completed in T.A. 2954, the same year Mt. Doom erupted and the last inhabitants of Ithilien fled west across the Anduin.">Minas Tirith</TooltipNote> has lost nearly two-thirds of its occupied housing stock [@stewards-census]. The upper circles stand empty. The lower markets thin out by mid-afternoon. A city built for a hundred thousand now houses fewer than fifty.

This is not a story about a siege. It is a story about what happened before one, slowly, over decades, while nobody was counting.

## A City Emptying From the Top

The decline is not subtle. Using census records maintained by the Steward's archive [@stewards-census] and cross-referenced with Guild of Stonemasons occupancy surveys [@stonemasons-survey], we reconstructed Minas Tirith's residential occupancy rate from 2950 to the present year.

<Chart
  title="Minas Tirith Occupancy Rate"
  subtitle="Share of habitable dwellings with at least one resident, T.A. 2950–3019"
  source="Source: Steward's Census Archive, Guild of Stonemasons quarterly survey"
  note="Excludes military barracks and the Citadel. Occupancy of 100% last recorded in T.A. 2901."
  breakout
>
  <Line data={minasTirithOccupancy} x="year" y="rate" />
  <RuleY data={[50]} strokeDasharray="4 4" strokeOpacity={0.5} />
</Chart>

<SideFloat side="right">

**Why the upper circles emptied first.** The Seventh Circle has been functionally uninhabited since 3005. Rents there are set by the Citadel and have not been adjusted since the reign of Earnil II. The result is a paradox familiar to urban planners: the most desirable addresses in the city are priced for a nobility that no longer exists, while demand concentrates in the First and Second Circles where informal subletting is tolerated.

</SideFloat>

The curve is damning. Occupancy crossed below 50% sometime around T.A. 3012, and the trend shows no sign of reversing. Faramir's office provided us with the underlying data on condition of anonymity [@faramir-ithilien]. "The numbers are not contested," he told us. "They are simply not discussed."

The pattern is classically urban: decline begins at the periphery and works inward. In Minas Tirith's case, "periphery" means the upper circles, the grand townhouses and ceremonial halls built for a court that has been shrinking for centuries. The First and Second Circles, closest to the gates and the <TooltipNote note="The Pelennor farmlands supply roughly 80% of the city's grain and all of its pipe-weed, which is imported from the Shire via Bree and marked up considerably.">Pelennor farmlands</TooltipNote>, remain dense and functional. Everything above the Fourth is increasingly ceremonial. Elrond has written at length about the broader pattern of Numenorean urban decline [@elrond-on-cities].

## Where People Actually Live

Minas Tirith's decline is not happening in isolation. Across Middle-earth, settlement patterns are shifting in ways that the old maps don't capture. We gathered population estimates for eight settlements with enough reliable records to compare.

<Chart
  title="Settlement Populations"
  subtitle="Estimated current residents, T.A. 3019"
  source="Source: Various census records, Faramir's office, Bree-land Registry, Elven councils"
  note="Osgiliath figure reflects garrison only. Civilian population has been zero since T.A. 2975."
>
  <BarY data={population} x="city" y="pop" sort={{ x: "y", order: "descending" }} />
</Chart>

The bar chart tells a familiar story to anyone who has studied post-imperial demographics. The capital is grotesquely oversized relative to everything else. Minas Tirith holds more people than the next four settlements combined, despite operating at a third of its capacity. Dol Amroth, the only other city of real size, functions as Gondor's secondary port and has been growing steadily as merchants reroute around the increasingly dangerous Anduin corridor.

<SideFloat side="left">

**On Osgiliath.** The former capital is listed here with a population of 120, all military. Faramir's Rangers maintained a garrison on the western bank until early 3019 [@faramir-ithilien]. The eastern half has been contested territory for decades. We visited in January. The stonework is extraordinary. The infrastructure is intact. It is, in urban planning terms, a ready-made city waiting for a peace that may never come.

</SideFloat>

Bree is the most interesting case [@bree-registry]. A self-governing market town at the intersection of the Greenway and the East Road, it has maintained a stable population for centuries with minimal fortification and no feudal overlord. Its zoning, if you can call it that, is organic: Men and Hobbits live in mixed neighborhoods, commercial activity is embedded in residential streets, and the Prancing Pony functions as both pub and civic institution. It is, by several measures, the most successful piece of urbanism in Middle-earth, and nobody writes about it because nothing dramatic ever happens there.

## Walkability vs. Density

We scored eleven settlements on two axes: population density (residents per hectare) and a walkability index derived from average travel time to daily necessities, presence of mixed-use zoning, and terrain accessibility [@gamgee-fieldwork].

<Chart
  title="The Urbanism of Middle-earth"
  subtitle="Population density vs. walkability score for major settlements"
  source="Source: Field surveys, Ranger patrol logs, Elven Council geographic records"
  breakout
  maxWidth="800px"
  r={{ range: [5, 20] }}
  color={{ legend: true }}
>
  <Dot data={settlements} x="density" y="walkability" fill="type" r="density" />
</Chart>

The scatter reveals four distinct clusters. The Elven settlements (Rivendell, Lothlorien) sit in the top-left: extremely low density, near-perfect walkability. These are, in essence, luxury nature retreats for immortals with no growth pressure. The fortified cities (Minas Tirith, Edoras, Dol Amroth) form a middle band: dense enough to sustain markets and guilds, walkable enough if you don't mind stairs. Isengard is the dark outlier: the highest density in Middle-earth coupled with the worst walkability, a pure industrial zone with no consideration for residents because it has none, only workers.

And then there are the ruins. Osgiliath and Moria anchor the bottom of the chart, reminders that Middle-earth's urbanism is as much about abandonment as it is about construction. Both were, in their time, the greatest cities of their respective civilizations. Both are now scored in single digits for walkability, not because of bad design but because walking through them will likely get you killed.

## What Comes Next

The war, if it ends, will not solve the housing crisis. It may, in fact, worsen it. A victorious Gondor would face an immediate refugee resettlement challenge, returning populations of Ithilien displaced to the Pelennor and beyond. Osgiliath could be rebuilt, but the cost would be staggering and the political will is untested. The Shire will remain exclusionary. Rivendell will empty as the Elves depart. Bree will continue to be Bree.

The real question is whether anyone in a position of power is thinking about this. We asked Gandalf. He said he was "rather occupied at the moment" but conceded that "the matter of where people live after the Shadow passes is not one that should be left to chance." We are not optimistic.

<Methodology>

Population estimates for Minas Tirith are drawn from the Steward's Census Archive, which has maintained continuous records since T.A. 2900. We cross-referenced these with the Guild of Stonemasons' quarterly occupancy surveys, which track structural habitability at the building level across all seven circles.

For settlements outside Gondor, we relied on a combination of the Bree-land Registry, Elven Council demographic records (provided by Rivendell), and field estimates gathered by Rangers of Ithilien. Rohan figures were supplied by Edoras municipal records; the Shire figures are extrapolated from Hobbiton ward counts and may understate true population by 10–15%.

The walkability index is a composite score (0–100) based on three equally weighted factors: average walking time to daily necessities (market, water, smithy), presence of mixed-use zoning within a 5-minute walk, and terrain accessibility (penalizing steep grades, fortification chokepoints, and active combat zones). Field surveys were conducted between T.A. 3017 and 3019. Isengard and Moria were scored from external observation only, for obvious reasons.

All data and methodology notes are available in the accompanying field report.

</Methodology>

<Bibliography entries={refs} />

<DonateCTA />
