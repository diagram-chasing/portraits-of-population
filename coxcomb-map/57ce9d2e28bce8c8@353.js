function _1(md){return(
md`# Coxcomb map`
)}

function _2(md){return(
md`A coxcomb chart (also known as a polar area or rose chart) is a chart in which data values are represented by wedges radiating from the center, with the angle of each wedge fixed and its radius (or area) scaled according to the variable being displayed. When placed on a map, coxcomb charts are positioned at geographic locations to show how a dataset is distributed across categories at each place. 

This method is particularly effective for comparing monthly statistics with strong temporal trends and multiple categories, such as  foreign vs domestic tourism or causes of death. [Popularized by Florence Nightingale](https://www.historyofinformation.com/detail.php?entryid=3815), coxcomb maps highlight both magnitude and composition in a visually striking, radial form.`
)}

function _dataset(Inputs){return(
Inputs.select(
  new Map([
    ["Tourism", "tourism"],
    ["Causes of death", "death"]
  ]),
  {
    label: "Select a theme",
    value: "tourism"
  }
)
)}

function _4(md){return(
md`<svg id=map>`
)}

function _showRings(Inputs){return(
Inputs.toggle({ label: "Show 'total' rings", value: true })
)}

function _nutsLevel(Inputs,dataset){return(
Inputs.radio(
  dataset == "tourism" ? ["0", "1", "2"] : ["0"],
  {
    label: "Select NUTS level",
    value: "0"
  }
)
)}

function _coxcomb(eurostatmap,configs,dataset,nutsLevel,showRings)
{
  const map = eurostatmap
    .map("coxcomb")
    .dorling(true)
    .title(configs[dataset].title)
    .subtitle(configs[dataset].subtitle)
    .scale("60M")
    .zoomButtons(true)
    .nutsLevel(nutsLevel)
    .statCoxcomb(configs[dataset].data["nuts" + nutsLevel])
    .coxcombMinRadius([15, 10][nutsLevel])
    .coxcombMaxRadius([50, 35][nutsLevel])
    // .coxcombStrokeFill("white")
    // .coxcombStrokeWidth(0.1)
    .transitionDuration(2000)
    .coxcombRings(showRings)
    .legend({
      x: 575,
      y: 0,
      //noData: false,
      boxOpacity: 1,
      boxPadding: 8,
      sizeLegend: configs[dataset].sizeLegend,
      colorLegend: configs[dataset].colorLegend,
      timeLegend: { marginTop: -20 }
    });

  if (nutsLevel == 0 && dataset == "tourism") {
    map.annotations({
      editMode: false,
      annotations: [
        {
          note: {
            label:
              "The charts can be read like a clock, with 12 o'clock being the start and end of the year.",
            title: "Like clockwork",
            wrap: 150,
            align: "middle"
          },
          x: 80,
          y: 140
        },
        {
          note: {
            label:
              "In August, 73% of the 89 million nights spent in France were domestic.",
            wrap: 150,
            align: "right"
          },
          //type: "annotationCallout",
          connector: {
            end: "arrow", // 'dot' also available
            type: "curve",
            points: [[-80, -20]]
          },
          x: 193,
          y: 483,
          dy: -10,
          dx: -40,
          color: "#000"
        },
        {
          note: {
            label:
              "Whereas in Croatia, 93% of the 27 million nights spent in August were foreign.",
            wrap: 150,
            align: "left",
            bgPadding: 10
          },
          //bgPadding
          // bgPadding: 20,
          className: "show-bg",
          //type: "annotationCallout",
          connector: {
            end: "arrow", // 'dot' also available
            type: "curve",
            points: [[80, 5]]
          },
          x: 425,
          y: 495,
          dy: -10,
          dx: 160,
          color: "#000"
        }
      ]
    });
  }

  return map.build();
}


function _8(md){return(
md`<style>
    .annotation-note-title {
    font-size: 16px;
  }
  .annotation-note-label {
    font-size: 15px;
    fill: grey !important;
  }
  .show-bg .annotation-note-bg {
    fill-opacity: 0.6;
  }
  .em-zoom-buttons{
    transform:translate(93%,85%)
  }
  
  /*   muted country boundaries */
.em--coxcomb .em-cntbn {
    stroke: grey;
    stroke-width: 0.25px;
}

/* Coastlines should not be drawn for choropleths, however for prop symbol maps with white regions they can be necessary */
.em--ps .em-bn-co,
.em--pie .em-bn-co {
    stroke: grey;
    stroke-width: 0.1px;
}

  .em-tooltip{
  max-width:350px!important
}
.em-nutsrg {
  fill: #e7f6ec !important
}
</style>`
)}

function _configs(nutsLevel){return(
{
  death: {
    title: "Deaths from COVID-19",
    subtitle: "2022",
    nutsLevel: 0,
    sizeLegend: {
      title: "Total deaths",
      titlePadding: 15
      //values: [20000, 700000]
    },
    colorLegend: {
      title: "Cause of death",
      marginTop: 40,
      noData: false
    },
    data: {
      nuts0: {
        stat: {
          eurostatDatasetCode: "hlth_cd_mro",
          filters: { age: "TOTAL", unit: "NR", sex: "T", resid: "TOT_RESID" },
          unitText: "Deaths per 100k"
        },
        timeParameter: "TIME",
        times: [
          "2022-01",
          "2022-02",
          "2022-03",
          "2022-04",
          "2022-05",
          "2022-06",
          "2022-07",
          "2022-08",
          "2022-09",
          "2022-10",
          "2022-11",
          "2022-12"
        ],
        categoryParameter: "ICD10",
        categoryCodes: ["U071", "C", "I"],
        categoryLabels: ["COVID-19", "Cancer", "Circulatory"],
        categoryColors: [
          "#1b9e77",
          "#d95f02",
          "#7570b3",
          "#e7298a",
          "#66a61e",
          "#e6ab02"
        ],
        totalCode: "TOTAL"
      }
    }
  },
  tourism: {
    title: "Tourism",
    subtitle: "Nights spent in tourist accomodation, 2022",
    nutsLevel: 0,
    sizeLegend: {
      title: "Total nights spent",
      titlePadding: 15,
      values: [
        [10000000, 400000000],
        [1000000, 52000000]
      ][nutsLevel]
    },
    colorLegend: {
      title: "Residence of guest",
      marginTop: 40,
      noData: false
    },
    data: {
      nuts0: {
        stat: {
          eurostatDatasetCode: "tour_occ_nim",
          filters: { unit: "NR", c_resid: "TOTAL", nace_r2: "I551-I553" },
          unitText: "Nights spent"
        },
        timeParameter: "TIME",
        times: [
          "2022-01",
          "2022-02",
          "2022-03",
          "2022-04",
          "2022-05",
          "2022-06",
          "2022-07",
          "2022-08",
          "2022-09",
          "2022-10",
          "2022-11",
          "2022-12"
        ],
        categoryParameter: "c_resid",
        categoryCodes: ["DOM", "FOR"],
        categoryLabels: ["Domestic", "Foreign"],
        categoryColors: ["#1b9e77", "#d95f02"],
        totalCode: "TOTAL"
      },
      nuts1: {
        stat: {
          //data/tour_ce_omn12?format=JSON&unit=NR&indic_to=NGT_SP&c_resid=TOTAL&month=M01&lang=EN
          eurostatDatasetCode: "tour_ce_omn12",
          filters: { unit: "NR", indic_to: "NGT_SP", TIME: 2023 }, // shared filters
          unitText: "Nights spent"
        },
        timeParameter: "month",
        times: [
          "M01",
          "M02",
          "M03",
          "M04",
          "M05",
          "M06",
          "M07",
          "M08",
          "M09",
          "M10",
          "M11",
          "M12"
        ],
        timeLabels: [
          "Jan",
          "Feb",
          "Mar",
          "Apr",
          "May",
          "Jun",
          "Jul",
          "Aug",
          "Sept",
          "Oct",
          "Nov",
          "Dec"
        ],
        categoryParameter: "c_resid",
        categoryCodes: ["DOM", "FOR"],
        categoryLabels: ["Domestic", "Foreign"],
        categoryColors: ["#1b9e77", "#d95f02"],
        totalCode: "TOTAL"
      }
    },
    nuts2: {
      stat: {
        //data/tour_ce_omn12?format=JSON&unit=NR&indic_to=NGT_SP&c_resid=TOTAL&month=M01&lang=EN
        eurostatDatasetCode: "tour_ce_omn12",
        filters: { unit: "NR", indic_to: "NGT_SP", TIME: 2023 }, // shared filters
        unitText: "Nights spent"
      },
      timeParameter: "month",
      times: [
        "M01",
        "M02",
        "M03",
        "M04",
        "M05",
        "M06",
        "M07",
        "M08",
        "M09",
        "M10",
        "M11",
        "M12"
      ],
      timeLabels: [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sept",
        "Oct",
        "Nov",
        "Dec"
      ],
      categoryParameter: "c_resid",
      categoryCodes: ["DOM", "FOR"],
      categoryLabels: ["Domestic", "Foreign"],
      categoryColors: ["#1b9e77", "#d95f02"],
      totalCode: "TOTAL"
    }
  }
}
)}

function _eurostatmap(require){return(
require("eurostat-map")
)}

export default function define(runtime, observer) {
  const main = runtime.module();
  main.variable(observer()).define(["md"], _1);
  main.variable(observer()).define(["md"], _2);
  main.variable(observer("viewof dataset")).define("viewof dataset", ["Inputs"], _dataset);
  main.variable(observer("dataset")).define("dataset", ["Generators", "viewof dataset"], (G, _) => G.input(_));
  main.variable(observer()).define(["md"], _4);
  main.variable(observer("viewof showRings")).define("viewof showRings", ["Inputs"], _showRings);
  main.variable(observer("showRings")).define("showRings", ["Generators", "viewof showRings"], (G, _) => G.input(_));
  main.variable(observer("viewof nutsLevel")).define("viewof nutsLevel", ["Inputs","dataset"], _nutsLevel);
  main.variable(observer("nutsLevel")).define("nutsLevel", ["Generators", "viewof nutsLevel"], (G, _) => G.input(_));
  main.variable(observer("coxcomb")).define("coxcomb", ["eurostatmap","configs","dataset","nutsLevel","showRings"], _coxcomb);
  main.variable(observer()).define(["md"], _8);
  main.variable(observer("configs")).define("configs", ["nutsLevel"], _configs);
  main.variable(observer("eurostatmap")).define("eurostatmap", ["require"], _eurostatmap);
  return main;
}
