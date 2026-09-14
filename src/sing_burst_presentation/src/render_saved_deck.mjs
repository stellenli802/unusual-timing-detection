import { PresentationFile } from "@oai/artifact-tool";
import { mkdir, writeFile } from "node:fs/promises";

const deck = await PresentationFile.importPptx("output/output.pptx");
await mkdir("scratch/rendered-pptx", { recursive: true });
for (const [index, slide] of deck.slides.entries()) {
  const png = await deck.export({ slide, format: "png" });
  await writeFile(`scratch/rendered-pptx/slide-${index + 1}.png`, png);
}
