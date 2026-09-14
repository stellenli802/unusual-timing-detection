const { Presentation, PresentationFile, chart, fill } = await import("@oai/artifact-tool");

const presentation = Presentation.create({ slideSize: { width: 1920, height: 1080 } });
const slide = presentation.slides.add();
slide.compose(
  chart({
    name: "smoke-chart",
    chartType: "bar",
    width: fill,
    height: fill,
    config: {
      title: { text: "Smoke test" },
      categories: ["A", "B", "C"],
      series: [{ name: "Count", values: [12, 8, 4] }],
    },
  }),
  { frame: { left: 160, top: 160, width: 1600, height: 760 } },
);
const blob = await PresentationFile.exportPptx(presentation);
await blob.save("scratch/chart_smoke.pptx");
const png = await presentation.export({ slide: 0, format: "png" });
await png.save("scratch/chart_smoke.png");
