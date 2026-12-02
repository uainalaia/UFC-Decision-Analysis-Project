import { $, esc, num, pct, pp, planName, plans, table, details, heading, action } from './components.js';

const features = [
  'Significant strikes landed / min', 'Significant strikes absorbed / min',
  'Strike accuracy', 'Strike defense', 'Takedowns / 15 min',
  'Takedown defense', 'Submission attempts / 15 min',
  'Historical win rate', 'Experience (transformed)', 'Inactivity (years)'
];
const responseLabels = {
  'Lower resistance': 'Lower resistance',
  'Expected resistance': 'Expected resistance',
  'Stronger resistance': 'Higher resistance'
};

export function baselineBreakdown(trace, probability) {
  return `<p>The model scales each focal-fighter minus opponent difference, then multiplies it by its coefficient. Missing differences enter as zero.</p>
    ${table(['Metric', 'Difference', 'Scaled', 'Coefficient', 'Contribution'],
      trace.features.map((x, i) => [features[i], num(x.difference, 3), num(x.scaled_difference, 3),
        num(x.coefficient, 3), num(x.contribution, 3)]), 'Logistic regression inputs')}
    <p class="equation">Total score = ${num(trace.score, 4)} &nbsp;→&nbsp; 1 / (1 + exp(−score)) = <strong>${pct(probability, 2)}</strong></p>`;
}

export function scenarioFacts(scenario) {
  return `<dl class="scenario-facts">
    ${[
      ['Striking effect', scenario.striking_effect],
      ['Grappling effect', scenario.grappling_effect],
      ['Resistance', scenario.resistance],
      ['Exposure cost', scenario.counter_cost],
      ['Effect uncertainty', scenario.effect_half_width]
    ].map(([key, value]) => `<div><dt>${key}</dt><dd>${num(value)}</dd></div>`).join('')}
  </dl>`;
}

export function conclusion(result) {
  const rec = result.recommendation;
  if (rec.robust) return `${planName(rec.highest_mean)} meets the robustness criteria`;
  if (rec.mean_leaders.length === 3) return 'All three plans tie';
  if (rec.mean_leaders.length > 1) return 'Two plans share the highest mean';
  return `${planName(rec.highest_mean)} has the highest mean`;
}

function section(id, index, title, intro, body) {
  return `<section class="chapter" id="${id}" aria-labelledby="title-${id}">
    <div class="chapter-intro"><span class="chapter-index" aria-hidden="true">${index}</span>
      <div><h2 id="title-${id}">${title}</h2>${intro ? `<p>${intro}</p>` : ''}</div>
    </div>
    <div class="chapter-body">${body}</div>
  </section>`;
}

function planOptions(current) {
  return Object.keys(plans).map(key =>
    `<option value="${key}" ${key === current ? 'selected' : ''}>${planName(key)}</option>`).join('');
}

function baseline(result) {
  return `<div class="baseline-ticket"><div>
    <h3>${result.baseline_trace ? 'Historical baseline' : 'Manual baseline'}</h3>
    <p>Win probability for ${esc(result.names[0])} before scenario adjustments.</p>
    </div><strong>${pct(result.baseline_probability, 2)}</strong></div>
    ${scenarioFacts(result.scenario)}
    ${result.baseline_trace ? details('Baseline calculation', baselineBreakdown(result.baseline_trace, result.baseline_probability)) : ''}`;
}

function treePanel(result, plan, branchIndex = 1) {
  const scenario = result.scenario;
  const wins = result.tree.filter(r => r.policy === plan && r.outcome === 'Win');
  const row = wins[branchIndex];
  const trace = result.tree_trace.find(r => r.policy === plan && r.response === row.response);
  const loss = result.tree.find(r => r.policy === plan && r.response === row.response && r.outcome === 'Loss');
  const utility = result.deterministic_utilities[Object.keys(plans).indexOf(plan)];
  const terms = wins.map(r => pct(r.response_probability, 0) + ' × ' + pct(r.conditional_outcome_probability, 2));
  const flow = `<div class="tree-root"><small>Selected plan</small><strong>${planName(plan)}</strong></div>
    <div class="tree-branches">${wins.map((r, i) => `<button type="button" data-branch="${i}" aria-pressed="${i === branchIndex}">
      <span>${responseLabels[r.response]}</span><strong>${pct(r.response_probability, 0)}</strong>
    </button>`).join('')}</div>`;
  return `<div class="tree-grid"><div class="tree-flow" aria-label="Opponent response branches">${flow}</div>
    <div class="branch-panel">
      <h3>${responseLabels[row.response]}</h3>
      <p>We convert the baseline to log-odds so the adjustments can be added. Log-odds = log(p / (1 − p)).</p>
      <dl class="branch-terms">
        <div><dt>Baseline log-odds</dt><dd>${num(trace.baseline_log_odds, 4)}</dd></div>
        <div><dt>Striking adjustment</dt><dd>${num(trace.striking_adjustment, 4)}</dd></div>
        <div><dt>Grappling adjustment</dt><dd>${num(trace.grappling_adjustment, 4)}</dd></div>
        <div><dt>Exposure cost (subtracted)</dt><dd>${num(trace.exposure_penalty, 4)}</dd></div>
        <div><dt>Adjusted score</dt><dd>${num(trace.baseline_log_odds + trace.total_adjustment, 4)}</dd></div>
      </dl>
      <p class="equation">Win probability = 1 / (1 + exp(−(${num(trace.baseline_log_odds + trace.total_adjustment, 4)}))) = <strong>${pct(row.conditional_outcome_probability, 2)}</strong></p>
      <div class="outcomes">
        <div><strong>${pct(row.conditional_outcome_probability, 2)}</strong><span>Win · utility 1</span></div>
        <div><strong>${pct(loss.conditional_outcome_probability, 2)}</strong><span>Loss · utility 0</span></div>
      </div>
      <p class="branch-math">Branch contribution: ${pct(row.response_probability, 0)} × ${pct(row.conditional_outcome_probability, 2)} × 1 = <strong>${pp(row.utility_contribution)}</strong></p>
      ${details('How the adjustments are calculated', `<p>Reference allocation: 50% standing, 25% clinch, 25% ground. Resistance in this branch: ${num(trace.resistance_index, 2)}.</p>
      ${table(['Adjustment', 'Calculation', 'Contribution'], [
        ['Striking', `${num(scenario.striking_effect)} × (${num(trace.standing_delta)})`, num(trace.striking_adjustment, 4)],
        ['Grappling', `${num(scenario.grappling_effect)} × (${num(trace.pressure_delta)}) × (1 − 2 × ${num(trace.resistance_index)})`, num(trace.grappling_adjustment, 4)],
        ['Exposure cost', `${num(scenario.counter_cost)} × ${num(Math.abs(trace.pressure_delta))} × ${num(trace.resistance_index)}`, num(trace.exposure_penalty, 4)]
      ], 'Calculation of each adjustment')}
      <p class="calculation-note">Grappling uses the combined change in clinch and ground allocation. Exposure cost is subtracted.</p>`)}
    </div></div>
    <div class="utility-total">
      <span>Expected utility at central inputs</span>
      <strong>${pct(utility, 2)}</strong>
      <p>${terms.join(' + ')} = ${pct(utility, 2)}</p>
      <p>This uses fixed inputs. The Monte Carlo mean averages across draws.</p>
    </div>
    ${details('All six outcomes and contributions', table(
      ['Response', 'Outcome', 'Response weight', 'Conditional probability', 'Joint probability', 'Utility', 'Contribution'],
      result.tree.filter(r => r.policy === plan).map(r => [responseLabels[r.response], r.outcome === 'Win' ? 'Win' : 'Loss',
        pct(r.response_probability, 0), pct(r.conditional_outcome_probability, 2),
        pct(r.joint_probability, 2), r.utility, pp(r.utility_contribution)]), 'Full decision tree for the selected plan'))}`;
}

function simulationPanel(result, plan) {
  const {summary, histogram, sample_draws: samples, convergence} = result.simulation;
  const index = summary.findIndex(r => r.policy === plan);
  const row = summary[index];
  const {edges, counts} = histogram;
  const nonempty = edges.slice(0, -1).map((_, i) => i).filter(i => counts.some(series => series[i] > 0));
  const from = Math.max(0, nonempty[0] - 1);
  const to = Math.min(edges.length - 2, nonempty.at(-1) + 1);
  const max = Math.max(...counts.flat());
  const bars = counts[index].slice(from, to + 1).map((n, j) => {
    const i = from + j;
    return `<span class="hist-column" title="${pct(edges[i])} to ${pct(edges[i + 1])}: ${num(n, 0)} draws">
      <i style="--bar:${n / max * 100}%"></i></span>`;
  }).join('');
  return `<div class="sim-plot ${plans[plan].id}">
    <div class="plot-title"><div><h3>${planName(plan)} distribution</h3></div>
      <div class="plot-mean"><strong>${pct(row.expected_utility, 2)}</strong><span>Simulation mean</span></div>
    </div>
    <div class="histogram" aria-hidden="true">${bars}</div>
    <div class="chart-axis"><span>${pct(edges[from], 1)}</span><span>Expected utility per draw</span><span>${pct(edges[to + 1], 1)}</span></div>
    <p class="chart-caption"><strong>Central 95%:</strong> ${pct(row.lower_95, 2)} to ${pct(row.upper_95, 2)}. Bin width: 2.5 percentage points.</p>
    ${details('Histogram counts', table(
      ['Utility range', 'Draws'],
      counts[index].slice(from, to + 1).map((n, j) => [
        pct(edges[from + j], 1) + ' to ' + pct(edges[from + j + 1], 1), num(n, 0)
      ]), 'Histogram counts'))}
    </div>
    ${details('First five draws', `<p>Seed ${result.context.seed}. The three plans share the same sampled inputs in each draw.</p>${table(
      ['Draw', 'Baseline', 'Striking effect', 'Grappling effect', ...Object.keys(plans).map(planName)],
      samples.map(r => [r.draw, pct(r.baseline, 2), num(r.striking_effect, 3), num(r.grappling_effect, 3),
        ...Object.keys(plans).map(k => pct(r[k], 2))]), 'First Monte Carlo draws')}`)}
    ${details('Convergence', table(
      ['Draw count', 'Mean', 'Monte Carlo standard error'],
      convergence.filter(r => r.policy === plan).map(r => [num(r.draws, 0), pct(r.mean, 2), pp(r.mc_standard_error)]),
      'Convergence for the selected plan'))}`;
}

function gridData(result) {
  const cells = result.two_way;
  const xs = [...new Set(cells.map(row => row.grappling_effect))];
  const ys = [...new Set(cells.map(row => row.resistance))];
  const nearest = (axis, value) => axis.reduce((best, element, i) =>
    Math.abs(element - value) < Math.abs(axis[best] - value) ? i : best, 0);
  return {
    cells, xs, ys, x: nearest(xs, result.scenario.grappling_effect), y: nearest(ys, result.scenario.resistance)
  };
}

function cellSummary(cell, tolerance) {
  const ordered = Object.entries(plans).sort(([a], [b]) => cell[b] - cell[a]);
  return `<p class="grid-answer">${cell.region < 3 ? planName(cell.decision) + ' leads at this point' : 'Within the decision margin'}</p>
    <p>Grappling effect <strong>${num(cell.grappling_effect)}</strong> · Resistance <strong>${num(cell.resistance)}</strong></p>
    <dl class="grid-values">${ordered.map(([key]) =>
      `<div><dt>${planName(key)}</dt><dd>${pct(cell[key], 2)}</dd></div>`).join('')}</dl>
    <small>Top-two gap: ${pp(cell.margin)}. A clear leader requires more than ${pp(tolerance)}.</small>`;
}

function sensitivity(result) {
  const {cells, xs, ys, x, y} = gridData(result);
  const active = y * xs.length + x;
  const approximate = cells[active].grappling_effect !== result.scenario.grappling_effect ||
    cells[active].resistance !== result.scenario.resistance;
  return `<div class="sensitivity-layout">
    <div>
      <p class="map-y">Opponent resistance · ${num(ys.at(-1), 1)} top · ${num(ys[0], 1)} bottom</p>
      <div class="heatmap" id="heatmap" aria-hidden="true" style="--columns:${xs.length}">
        ${cells.map((cell, i) => `<span data-cell="${i}" data-region="${cell.region}"
          style="grid-row:${ys.length - Math.floor(i / xs.length)};grid-column:${i % xs.length + 1}"
          ${i === active ? 'class="marked"' : ''}></span>`).join('')}
      </div>
      <div class="chart-axis"><span>${num(xs[0], 1)}</span><span>Grappling effect</span><span>${num(xs.at(-1), 1)}</span></div>
      <div class="legend">${['Striking', 'Grappling', 'Balanced', 'Within margin'].map((label, i) =>
        `<span><i data-region="${i}"></i>${label}</span>`).join('')}</div>
    </div>
    <div class="map-side">
      <h3>Selected point</h3>
      <p>Click a cell or use the sliders. The marker starts at ${approximate ? 'the nearest point to your scenario' : 'your scenario values'}.</p>
      <label for="grid-x">Grappling effect</label><input type="range" id="grid-x" min="0" max="${xs.length - 1}" value="${x}" aria-valuetext="${num(xs[x])}">
      <label for="grid-y">Opponent resistance</label><input type="range" id="grid-y" min="0" max="${ys.length - 1}" value="${y}" aria-valuetext="${num(ys[y])}">
      <div id="grid-point" aria-live="polite">${cellSummary(cells[active], result.recommendation.tolerance)}</div>
    </div></div>
    ${details('One-way sensitivity table', table(
      ['Grappling effect', 'Striking', 'Grappling', 'Balanced'],
      result.one_way.filter((_, i) => i % 6 === 0).map(r => [num(r.grappling_effect), ...Object.keys(plans).map(p => pct(r[p], 2))]),
      'Sensitivity at fixed resistance'))}`;
}

function comparison(result) {
  const rows = result.simulation.summary;
  const rec = result.recommendation;
  const margin = rec.tolerance + 1.96 * rec.paired_mc_standard_error;
  const checks = [
    [result.baseline_evaluation.supported, 'Baseline support',
      result.baseline_trace ? 'Compared with a 50/50 forecast on held-out bouts.' : 'The baseline comes from the scenario.'],
    [rec.paired_lower_95 > margin, 'Paired advantage',
      `Lowest paired bound: ${pp(rec.paired_lower_95)}. Required: more than ${pp(margin)}.`],
    [rec.stable_across_tested_grid, 'Sensitivity stability',
      'The plan must lead at every tested grid point.']
  ];
  return `<div class="result-summary">
    <div class="result-verdict"><h3>${conclusion(result)}</h3>
      <p>${rec.robust ? 'Conditional preference within the tested range.' : 'No robust preference under these assumptions.'}</p></div>
    <div class="result-rows">${rows.map(r => `<div class="result-row ${plans[r.policy].id}">
      <div><strong>${planName(r.policy)}</strong><strong>${pct(r.expected_utility, 2)}</strong></div>
      <div class="interval-track" aria-hidden="true"><span style="left:${r.lower_95 * 100}%;width:${(r.upper_95 - r.lower_95) * 100}%"></span><i style="left:${r.expected_utility * 100}%"></i></div>
      <small>Central 95% · ${pct(r.lower_95, 2)} to ${pct(r.upper_95, 2)}</small>
    </div>`).join('')}<div class="chart-axis"><span>0%</span><span>100%</span></div></div>
  </div>
  <div class="analysis-details">
  ${details('Robustness checks', `<ul class="checks">${checks.map(([pass, title, text]) => `<li><div><strong>${title}</strong><p>${text}</p></div>
    <span class="check-state ${pass ? 'pass' : 'fail'}">${pass ? 'Pass' : 'Fail'}</span></li>`).join('')}</ul>`)}
  ${details('Expected regret and first-place share', `<p>Regret is the average shortfall from the best plan in each draw. Tied plans split first place.</p>${table(
    ['Plan', 'Expected regret', 'First-place share'],
    rows.map(r => [planName(r.policy), pp(r.expected_regret), pct(r.rank_first_share)]), 'Expected regret and ranking')}`)}
  ${details('Paired differences', table(
    ['Plan A', 'Plan B', 'Difference A − B', '95% lower bound', '95% upper bound'],
    result.simulation.pairwise.map(r => [planName(r.policy_a), planName(r.policy_b), pp(r.mean_difference),
      pp(r.lower_95), pp(r.upper_95)]), 'Paired strategy comparisons'))}
  ${result.baseline_trace ? details('Historical validation',
    `<p>The Brier score difference versus the 50/50 forecast spans zero on validation.</p>${table(
      ['Metric', 'Value'], [
        ['Model Brier score', num(result.baseline_evaluation.test.brier, 4)],
        ['50/50 Brier score', '0.2500'],
        ['Log loss', num(result.baseline_evaluation.test.log_loss, 4)],
        ['Held-out bouts', result.baseline_evaluation.partition_summary.test.n]
      ], 'Out-of-sample validation')}`) : ''}
  </div>`;
}

export function resultsView(result, plan) {
  return heading('Analysis',
    '',
    `<div class="matchup-brief"><span>${esc(result.names[0])}</span><span class="versus">vs.</span><span>${esc(result.names[1])}</span></div>`) +
    `<nav class="chapter-nav" aria-label="Analysis sections"><a href="#comparison">Comparison</a><a href="#baseline">Baseline</a><a href="#decision-tree">Decision tree</a>
      <a href="#monte-carlo">Monte Carlo</a><a href="#sensitivity">Sensitivity</a></nav>
    ${section('comparison', 1, 'Strategy comparison', 'Mean win probability across draws.', comparison(result))}
    ${section('baseline', 2, 'Starting probability', 'All three plans start from the same probability.', baseline(result))}
    ${section('decision-tree', 3, 'Decision tree', 'Pick a plan and a response to see the weighted contribution.',
      `<div class="inline-field"><label for="tree-plan">Plan</label><select id="tree-plan">${planOptions(plan)}</select></div>
      <div id="tree-panel">${treePanel(result, plan)}</div>`)}
    ${section('monte-carlo', 4, 'Monte Carlo',
      `${num(result.context.draws, 0)} shared draws across all three plans. ${result.baseline_trace ? 'The baseline is sampled from the historical estimate set.' : 'The manual baseline is fixed.'} ${result.scenario.effect_half_width ? 'Both effects are sampled.' : 'Effects are fixed in this scenario.'}`,
      `<div class="inline-field"><label for="sim-plan">Plan</label><select id="sim-plan">${planOptions(plan)}</select></div>
      <div id="sim-panel">${simulationPanel(result, plan)}</div>`)}
    ${section('sensitivity', 5, 'Sensitivity',
      'Vary grappling and resistance at a fixed baseline.',
      sensitivity(result))}
    <div class="actions">${action('Edit scenario', 'edit', true)}${action('Export analysis', 'report')}</div>`;
}

export function bindResults(result, rememberPlan) {
  const tree = $('#tree-panel');
  const sim = $('#sim-panel');
  const menu = $('#tree-plan');
  menu.addEventListener('change', () => {
    rememberPlan(menu.value);
    tree.innerHTML = treePanel(result, menu.value);
  });
  tree.addEventListener('click', event => {
    const branch = event.target.closest('[data-branch]');
    if (!branch) return;
    tree.innerHTML = treePanel(result, menu.value, Number(branch.dataset.branch));
    $(`[data-branch="${branch.dataset.branch}"]`, tree).focus({preventScroll: true});
  });
  $('#sim-plan').addEventListener('change', event => {
    sim.innerHTML = simulationPanel(result, event.target.value);
  });
  const {cells, xs, ys} = gridData(result);
  const x = $('#grid-x');
  const y = $('#grid-y');
  function update() {
    const index = Number(y.value) * xs.length + Number(x.value);
    $('#heatmap .marked').classList.remove('marked');
    $(`#heatmap [data-cell="${index}"]`).classList.add('marked');
    x.setAttribute('aria-valuetext', num(xs[x.value]));
    y.setAttribute('aria-valuetext', num(ys[y.value]));
    $('#grid-point').innerHTML = cellSummary(cells[index], result.recommendation.tolerance);
  }
  for (const input of [x, y]) input.addEventListener('input', update);
  $('#heatmap').addEventListener('click', event => {
    const cell = event.target.closest('[data-cell]');
    if (!cell) return;
    x.value = Number(cell.dataset.cell) % xs.length;
    y.value = Math.floor(Number(cell.dataset.cell) / xs.length);
    update();
  });
}
