const {
  Presentation,
  PresentationFile,
  column,
  row,
  grid,
  text,
  image,
  chart,
  rule,
  fill,
  hug,
  wrap,
  fr,
  auto,
} = await import("@oai/artifact-tool");
const { mkdir, readFile, writeFile } = await import("node:fs/promises");

const asset = async (file) => `data:image/png;base64,${(await readFile(`/Users/stellenshun.li/Desktop/Harvard/Thesis/src/sing_burst_presentation/scratch/assets/sing-burst/${file}`)).toString("base64")}`;
const baselineFigure = await asset("participant_baseline_analysis.png");
const learningFigure = await asset("learning_effect_analysis.png");
const completionFigure = await asset("completion_by_form.png");
const residualFigure = await asset("active_model_residual_diagnostics.png");
const itemProfileFigure = await asset("within_person_item_profile_examples.png");
const acrossInstanceFigure = await asset("across_instance_speed_change_screen.png");
const withinSurveyFigure = await asset("within_survey_acceleration_screen.png");
const activeTailResultFigure = await asset("active_tail_probability_result.png");
const activeTailTrajectoriesFigure = await asset("active_tail_probability_trajectories.png");
const activeTailCaseAuditFigure = await asset("active_tail_probability_case_audit.png");
const flaggedCaseOverviewFigure = await asset("flagged_case_audit_overview_p_le_010.png");
const flaggedCdfTrajectoriesFigure = await asset("selected_cdf_probability_trajectories_p_le_010.png");

const presentation = Presentation.create({ slideSize: { width: 1920, height: 1080 } });
const C = { ink: "#000000", muted: "#5B5B5B", blue: "#2A6F97", teal: "#8AA6A3", orange: "#BB3E03", lightRule: "#C9C9C9" };
const FONT = "Aptos";
const DISPLAY = "Aptos Display";
const SLIDE = { width: 1920, height: 1080 };
const SAFE = { x: 128, y: 86 };
const allSlides = [];

function p(value, name, style = {}, width = fill) {
  return text(value, { name, width, height: hug, style: { typeface: FONT, fontSize: 28, color: C.ink, ...style } });
}
function titleStack(title, subtitle = "") {
  const children = [p(title, "slide-title", { typeface: DISPLAY, fontSize: 44, bold: true }, fill)];
  if (subtitle) children.push(p(subtitle, "slide-subtitle", { fontSize: 23, color: C.muted }, fill));
  return column({ name: "title-stack", width: fill, height: hug, gap: 10 }, children);
}
function footer(index) {
  return row(
    { name: "footer", width: fill, height: hug, justify: "between", align: "end" },
    [p("SMART 2.0 ALSFRS-R | single-burst timing validity feasibility", "footer-source", { fontSize: 14, color: C.muted }, wrap(1300)), p(String(index), "footer-page", { fontSize: 14, color: C.muted, alignment: "right" }, wrap(80))],
  );
}
function addContentSlide(index, title, subtitle, body) {
  const slide = presentation.slides.add();
  slide.background.fill = "#FFFFFF";
  slide.compose(
    grid({ name: "slide-root", width: fill, height: fill, columns: [fr(1)], rows: [auto, fr(1), auto], rowGap: 28, padding: { x: SAFE.x, y: SAFE.y } }, [titleStack(title, subtitle), body, footer(index)]),
    { frame: { left: 0, top: 0, width: SLIDE.width, height: SLIDE.height }, baseUnit: 8 },
  );
  allSlides.push(slide);
  return slide;
}

// 1. Cover
{
  const slide = presentation.slides.add();
  slide.background.fill = "#FFFFFF";
  slide.compose(
    column({ name: "cover-root", width: fill, height: fill, padding: { x: 250, y: 190 }, align: "center", justify: "center", gap: 18 }, [
      p("Single-burst ALSFRS-R timing", "cover-title", { typeface: DISPLAY, fontSize: 62, bold: true, alignment: "center" }, wrap(1420)),
      rule({ name: "cover-rule", width: 360, stroke: C.blue, weight: 4 }),
      p("From analytic cohort to active-model fast-tail probability", "cover-subtitle", { fontSize: 32, color: C.muted, alignment: "center" }, wrap(1400)),
      p("SMART 2.0 | Android and iOS | July 21, 2026", "cover-context", { fontSize: 21, color: C.muted, alignment: "center" }, wrap(1200)),
    ]),
    { frame: { left: 0, top: 0, width: SLIDE.width, height: SLIDE.height }, baseUnit: 8 },
  );
  allSlides.push(slide);
}

// 2. Analytic cohort
{
  const body = grid({ name: "cohort-body", width: fill, height: fill, columns: [fr(1.18), fr(.82)], columnGap: 62, alignItems: "stretch" }, [
    chart({ name: "participant-attrition-chart", chartType: "bar", width: fill, height: fill, config: {
      title: "Participants retained at each ALSFRS-R analysis stage",
      categories: ["Any answer", "Complete answer", "Matched timing", "All 13 timings", "≥2 timed"],
      series: [{ name: "Participants", values: [122, 98, 94, 93, 74] }],
      legend: { visible: false },
    } }),
    column({ name: "cohort-copy", width: fill, height: fill, justify: "center", gap: 16 }, [
      p("609", "complete-answer-number", { typeface: DISPLAY, fontSize: 70, bold: true, color: C.blue }),
      p("complete ALSFRS-R answer files from 98 participants", "complete-answer-label", { fontSize: 27 }),
      p("475", "timed-instance-number", { typeface: DISPLAY, fontSize: 70, bold: true, color: C.orange }),
      p("complete timed instances from 93 participants", "timed-instance-label", { fontSize: 27 }),
      p("6,175 item timings = 475 instances × 13 required items", "item-observation-label", { fontSize: 22, color: C.muted }),
    ]),
  ]);
  addContentSlide(2, "1. Basic EDA: ALSFRS-R analytic cohort", "Completed response cohort and progressively stricter timing eligibility", body);
}

// 3. Data hierarchy and completeness
{
  const body = grid({ name: "data-hierarchy-body", width: fill, height: fill, columns: [fr(1.05), fr(.95)], columnGap: 58, alignItems: "center" }, [
    image({ name: "completion-by-form-figure", dataUrl: completionFigure, width: fill, height: fill, fit: "contain", alt: "ALSFRS-R completion rates under historical and conditional form rules" }),
    column({ name: "data-hierarchy-copy", width: fill, height: hug, gap: 20 }, [
      p("Item", "item-term", { typeface: DISPLAY, fontSize: 32, bold: true, color: C.blue }),
      p("One scored ALSFRS-R response. A complete current-form instance has 12 unconditional items plus exactly one cutting-food branch: 13 answered items.", "item-definition", { fontSize: 24 }),
      p("Instance", "instance-term", { typeface: DISPLAY, fontSize: 32, bold: true, color: C.blue }),
      p("A participant-specific completed ALSFRS-R occasion. Instance 1 is that participant’s first complete response—not the separate survey named Baseline.", "instance-definition", { fontSize: 24 }),
      p("Complete timed instance", "timed-instance-term", { typeface: DISPLAY, fontSize: 32, bold: true, color: C.blue }),
      p("A complete instance matched to one timing submission with positive durations for all 13 required items.", "timed-instance-definition", { fontSize: 24 }),
      p("Data-quality note: 2,196 raw timing files represent 1,256 unique participant/submission timestamps; duplicate exports do not multiply the 475-instance panel.", "timing-duplicate-note", { fontSize: 19, color: C.muted }),
    ]),
  ]);
  addContentSlide(3, "2. Basic EDA: units and completeness", "Historical form logic is applied before timing eligibility", body);
}

// 4. SMART 1.0 comparison
{
  const body = grid({ name: "comparison-body", width: fill, height: fill, columns: [fr(1.15), fr(.85)], columnGap: 58, alignItems: "stretch" }, [
    chart({ name: "timed-instance-comparison-chart", chartType: "bar", width: fill, height: fill, config: { title: "Complete timed ALSFRS-R instances", categories: ["SMART 1.0", "SMART 2.0"], series: [{ name: "Instances", values: [339, 475] }], legend: { visible: false } } }),
    column({ name: "comparison-copy", width: fill, height: fill, justify: "center", gap: 18 }, [
      p("SMART 2.0 has more analyzable timing data", "comparison-heading", { typeface: DISPLAY, fontSize: 34, bold: true }),
      p("475 vs 339 complete timed instances", "comparison-instances", { fontSize: 31, bold: true, color: C.blue }),
      p("93 vs 24 participants in the complete timing panel", "comparison-people", { fontSize: 28 }),
      p("This is a feasibility comparison, not an effect comparison: the studies and timing instrumentation differ.", "comparison-caveat", { fontSize: 22, color: C.muted }),
    ]),
  ]);
  addContentSlide(4, "SMART 2.0 timing coverage", "Comparison with the initial SMART 1.0 analysis", body);
}

// 5. Active timing reference model
{
  const body = grid({ name: "active-model-body", width: fill, height: fill, columns: [fr(.72), fr(1.28)], columnGap: 72, alignItems: "center" }, [
    column({ name: "active-model-question", width: fill, height: hug, gap: 14 }, [
      p("Reference question", "reference-label", { fontSize: 22, color: C.muted }),
      p("How long should this item take for this participant at this point in their survey history?", "reference-question", { typeface: DISPLAY, fontSize: 36, bold: true, color: C.blue }),
    ]),
    column({ name: "active-model-formula", width: fill, height: hug, gap: 20 }, [
      p("log10(item duration)", "formula-outcome", { typeface: DISPLAY, fontSize: 38, bold: true }),
      p("= participant baseline + item effect + repeated-instance learning + residual", "formula-components", { fontSize: 31, color: C.blue }),
      rule({ name: "formula-rule", width: fill, stroke: C.lightRule, weight: 2 }),
      p("The residual is observed timing minus expected typical timing. Negative residuals are faster than expected; positive residuals are slower.", "residual-definition", { fontSize: 25 }),
      p("Huber weighting reduces the influence of long pauses. No platform term, platform centering, or platform-specific variance is applied.", "robust-platform-note", { fontSize: 22, color: C.muted }),
      p("6,175 item observations | descriptive model R² = 0.417", "active-model-fit", { fontSize: 27, bold: true, color: C.orange }),
    ]),
  ]);
  addContentSlide(5, "3. Active timing reference model", "“Active” means typical timing under the working model—not directly observed attention", body);
}

// 6. Participant baseline analysis
{
  const body = column({ name: "baseline-body", width: fill, height: fill, gap: 14 }, [
    image({ name: "baseline-figure", dataUrl: baselineFigure, width: fill, height: fill, fit: "contain", alt: "Distribution of participant baseline timing effects and their relationship to timed instance count" }),
    p("Participant baseline duration varies by roughly 3× from the 10th to 90th percentile. Raw speed therefore cannot define fast passive responding: a timing shift must be evaluated relative to the participant’s expected timing.", "baseline-caption", { fontSize: 19, color: C.muted }, wrap(1650)),
  ]);
  addContentSlide(6, "4. Participant baseline speed is essential", "Naturally fast participants should not be classified from a population-wide duration cutoff", body);
}

// 7. Learning effect
{
  const body = column({ name: "learning-body", width: fill, height: fill, gap: 14 }, [
    image({ name: "learning-figure", dataUrl: learningFigure, width: fill, height: fill, fit: "contain", alt: "Participant- and item-adjusted response timing across repeated ALSFRS-R instances" }),
    p("The fitted learning term corresponds to approximately 4.1% shorter item duration per doubling of completed instance. Later-instance empirical medians fluctuate because few participants contribute that many observations.", "learning-caption", { fontSize: 19, color: C.muted }, wrap(1650)),
  ]);
  addContentSlide(7, "5. Learning: expected speed-up is modest", "Repeated exposure is modeled separately from an abrupt participant-specific timing shift", body);
}

// 8. Active-model lower-tail probability
{
  const body = column({ name: "tail-definition-body", width: fill, height: fill, justify: "center", gap: 28 }, [
    column({ name: "tail-model-input", width: fill, height: hug, gap: 9 }, [
      p("MODEL INPUT · ONE VALUE PER COMPLETE TIMED INSTANCE", "tail-input-label", { fontSize: 19, bold: true, color: C.muted }),
      p("rᵤₜ = mean of the 13 item residuals after participant baseline, item, and learning adjustment", "tail-input-formula", { typeface: DISPLAY, fontSize: 31, bold: true, color: C.blue }, wrap(1630)),
    ]),
    rule({ name: "tail-method-rule", width: fill, stroke: C.lightRule, weight: 2 }),
    grid({ name: "tail-method-columns", width: fill, height: hug, columns: [fr(1), fr(1)], columnGap: 76, alignItems: "start" }, [
      column({ name: "one-state-explanation", width: fill, height: hug, gap: 14 }, [
        p("One active timing distribution", "one-state-heading", { typeface: DISPLAY, fontSize: 36, bold: true }),
        p("Ractive  ~  Normal(μ, σ²)", "one-state-equation", { fontSize: 28, color: C.blue }),
        p("Fitted mean = 0.015 log10 seconds", "one-state-mean", { fontSize: 25 }),
        p("Common fitted SD = 0.0768 log10 seconds", "one-state-sigma", { fontSize: 25 }),
        p("No second component, state transition, or predetermined fast group is assumed.", "one-state-description", { fontSize: 24, bold: true }),
      ]),
      column({ name: "tail-probability-explanation", width: fill, height: hug, gap: 14 }, [
        p("Lower-tail probability", "tail-probability-heading", { typeface: DISPLAY, fontSize: 36, bold: true }),
        p("ptail,ᵤₜ = P(Ractive ≤ rᵤₜ)", "tail-probability-equation", { fontSize: 29, bold: true, color: C.orange }),
        p("Each instance receives the probability that active-model timing would be this fast or faster.", "tail-probability-description", { fontSize: 25 }),
        p("Smaller probability = more unusual fast timing. For example, p = .01 means only 1% of active-model responses are expected to be this fast or faster.", "tail-probability-example", { fontSize: 24 }),
        p("This is not the probability of inattention or invalid responding.", "tail-probability-interpretation", { fontSize: 24, bold: true, color: C.blue }),
      ]),
    ]),
  ]);
  addContentSlide(8, "6. Active-model lower-tail probability", "One common timing distribution with no platform adjustment", body);
}

// 9. Active-tail probability result
{
  const body = column({ name: "active-tail-result-body", width: fill, height: fill, gap: 14 }, [
    image({ name: "active-tail-result-figure", dataUrl: activeTailResultFigure, width: fill, height: fill, fit: "contain", alt: "Observed adjusted instance residual distribution, one-state active model, and lower-tail probability versus residual" }),
    p("Without platform adjustment, fast-tail counts remain close to nominal expectations: 22 of 475 instances have p ≤ .05 (23.8 expected), and 5 have p ≤ .01 (4.75 expected). There is no cohort-wide excess of unusually fast instances.", "active-tail-result-caption", { fontSize: 19, color: C.muted }, wrap(1670)),
  ]);
  addContentSlide(9, "Result: the observed fast tail is consistent with the active model", "Probability remains continuous; thresholds are descriptive reference points, not classifications", body);
}

// 10. Case-level roster on the direct CDF probability scale
{
  const body = column({ name: "flagged-case-overview-body", width: fill, height: fill, gap: 14 }, [
    image({ name: "flagged-case-overview-figure", dataUrl: flaggedCaseOverviewFigure, width: fill, height: fill, fit: "contain", alt: "CDF probability heatmap and count of flagged instances for every participant with at least one p less than or equal to 0.10" }),
    p("The p ≤ .10 screen identifies 38 instances from 28 participants—not 38 participants. Nineteen participants have one flagged occasion, eight have two, and one has three; this supports instance-level review rather than participant labeling.", "flagged-case-overview-caption", { fontSize: 19, color: C.muted }, wrap(1650)),
  ]);
  addContentSlide(10, "7. Case-level audit roster", "The screen identifies 38 occasions across 28 participants", body);
}

// 11. Direct CDF trajectories
{
  const body = column({ name: "flagged-cdf-trajectory-body", width: fill, height: fill, gap: 14 }, [
    image({ name: "flagged-cdf-trajectories-figure", dataUrl: flaggedCdfTrajectoriesFigure, width: fill, height: fill, fit: "contain", alt: "Direct lower-tail CDF probability trajectories for four participants with the lowest screened probabilities" }),
    p("The vertical scale is the CDF probability itself: 0.05 means only 5% of active-model instances are expected to be this fast or faster. Orange points are screened occasions; the full 28-participant trajectory atlas accompanies the case-audit outputs.", "flagged-cdf-trajectory-caption", { fontSize: 18, color: C.muted }, wrap(1650)),
  ]);
  addContentSlide(11, "8. Direct probability fluctuations by participant", "CDF scale: lower values indicate more unusual fast timing under the reference model", body);
}

// 12. Case-level item audit
{
  const body = column({ name: "active-tail-case-body", width: fill, height: fill, gap: 14 }, [
    image({ name: "active-tail-case-figure", dataUrl: activeTailCaseAuditFigure, width: fill, height: fill, fit: "contain", alt: "Item-level adjusted timing residuals for selected low-tail-probability instances and participant-specific typical comparators" }),
    p("The lowest-probability instance is consistently faster across all 13 items than the same participant’s typical comparator. The second candidate is more mixed, showing why probability should nominate cases for item-level audit rather than determine validity by itself.", "active-tail-case-caption", { fontSize: 19, color: C.muted }, wrap(1650)),
  ]);
  addContentSlide(12, "9. Case-level audit before classification", "A small tail probability should agree with the underlying item-level timing pattern", body);
}

// 13. Executive conclusion
{
  const body = column({ name: "conclusion-body", width: fill, height: fill, justify: "center", gap: 27, padding: { x: 110, y: 0 } }, [
    p("Participant baseline differences are large enough that raw-duration cutoffs would misclassify naturally fast and slow responders.", "conclusion-1", { fontSize: 30 }),
    p("Repeated exposure produces modest expected speed-up, but the cohort does not show progressive speeding after adjustment.", "conclusion-2", { fontSize: 30 }),
    p("Without platform adjustment, fast-tail counts still match one-state expectations: 22 observed versus 23.8 expected at p ≤ .05, and 5 versus 4.75 at p ≤ .01.", "conclusion-3", { fontSize: 30 }),
    p("Active-model tail probabilities should be used for case audit—not exclusion, validity weighting, or claims of inattention.", "conclusion-4", { fontSize: 32, bold: true, color: C.blue }),
  ]);
  addContentSlide(13, "Executive conclusion", "The continuous tail probability is interpretable and avoids imposing an unsupported fast subgroup", body);
}

// 14. Appendix: item profiles
{
  const body = column({ name: "item-profile-body", width: fill, height: fill, gap: 14 }, [
    image({ name: "item-profile-figure", dataUrl: itemProfileFigure, width: fill, height: fill, fit: "contain", alt: "Within-person response-time profiles across ALSFRS-R items and completed instances" }),
    p("Each line is one selected complete timed instance. Values are centered on the overall median for the item, with no platform adjustment, making within-person profile changes visible.", "item-profile-caption", { fontSize: 18, color: C.muted }, wrap(1650)),
  ]);
  addContentSlide(14, "Appendix: within-person item-timing profiles", "Exploratory examples | two highest-coverage participants per platform", body);
}

// 15. Appendix: across-instance timing
{
  const body = column({ name: "across-instance-body", width: fill, height: fill, gap: 14 }, [
    image({ name: "across-instance-figure", dataUrl: acrossInstanceFigure, width: fill, height: fill, fit: "contain", alt: "Adjusted timing trajectories and participant-specific slopes across ALSFRS-R instances" }),
    p("The adjusted cohort median is broadly flat, while participant-specific slopes remain heterogeneous. There is no general downward shift beyond the learning term.", "across-instance-caption", { fontSize: 18, color: C.muted }, wrap(1650)),
  ]);
  addContentSlide(15, "Appendix: timing across instances", "Negative residual slope indicates faster-than-expected later instances", body);
}

// 16. Appendix: within-survey acceleration
{
  const body = column({ name: "within-survey-body", width: fill, height: fill, gap: 14 }, [
    image({ name: "within-survey-figure", dataUrl: withinSurveyFigure, width: fill, height: fill, fit: "contain", alt: "Within-survey item-order acceleration by ALSFRS-R instance" }),
    p("A negative item-order slope means later items were relatively faster within that instance. The cohort does not show a stable trend toward more-negative within-survey slopes.", "within-survey-caption", { fontSize: 18, color: C.muted }, wrap(1650)),
  ]);
  addContentSlide(16, "Appendix: within-survey speed-up", "Exploratory test of increasingly fast responses from early to late items", body);
}

// 17. Appendix: residual diagnostics
{
  const body = grid({ name: "residual-body", width: fill, height: fill, columns: [fr(1.22), fr(.78)], columnGap: 52, alignItems: "center" }, [
    image({ name: "residual-figure", dataUrl: residualFigure, width: fill, height: fill, fit: "contain", alt: "Residual distribution and fitted-versus-residual diagnostics" }),
    column({ name: "residual-copy", width: fill, height: hug, gap: 20 }, [
      p("Residuals are centered but right-tailed", "residual-heading", { typeface: DISPLAY, fontSize: 34, bold: true }),
      p("Occasional long delays remain after participant, item, and learning adjustment.", "residual-long", { fontSize: 27 }),
      p("This motivates robust residuals or a separate interruption component in the next model.", "residual-next", { fontSize: 27, color: C.blue, bold: true }),
    ]),
  ]);
  addContentSlide(17, "Appendix: model residuals", "Fast timing and slow interruption should remain distinct mechanisms", body);
}

const pptx = await PresentationFile.exportPptx(presentation);
await pptx.save("output/output.pptx");
await mkdir("scratch/previews", { recursive: true });
for (const index of [9, 10, 11]) {
  const png = await presentation.export({ slide: allSlides[index], format: "png" });
  await writeFile(`scratch/previews/slide-${index + 1}.png`, Buffer.from(await png.arrayBuffer()));
}
