import { $, esc, num, pct, dateLabel, planName, table, details, heading, action, icon } from './components.js';
import { baselineBreakdown, resultsView, bindResults, conclusion, scenarioFacts } from './analysis-view.js';

const stages = [
  ['Matchup', 'Choose fighters'],
  ['Evidence', 'Review fighter records'],
  ['Scenario', 'Set the scenario'],
  ['Analysis', 'Compare the plans'],
  ['Export', 'Export the analysis']
];
const divisions = [
  'Lightweight', 'Featherweight', 'Welterweight', 'Middleweight', 'Heavyweight',
  'Light Heavyweight', 'Bantamweight', 'Flyweight', "Women's Strawweight",
  "Women's Flyweight", "Women's Bantamweight", "Women's Featherweight"
];
const neutral = {
  striking_effect: 0, grappling_effect: 0, resistance: .5,
  counter_cost: 0, effect_half_width: 0, response_weights: [.25, .5, .25], response_concentration: null
};
let meta, context, profiles, currentResult, applied;
let scenario = structuredClone(neutral);
let step = 0;
let manual = null;
let busy = false;
let activePlan = 'Striking priority';
let openContext = false;
let openAdvanced = false;

const state = () => ({context: {...context}, scenario: structuredClone(scenario), manual_probability: manual});
const fighter = id => meta.fighterNames.get(id) || id;
const selected = value => value ? ' selected' : '';

async function request(name, data, file = false) {
  const options = data ? {
    method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)
  } : {};
  let response;
  try { response = await fetch('/api/index?action=' + name, options); }
  catch { throw new Error('Connection interrupted. Try again.'); }
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.error || 'The server returned an error. Try again.');
  }
  return file ? response.blob() : response.json();
}

function message(text = '') {
  const alert = $('#message');
  alert.hidden = !text;
  alert.textContent = text;
  if (text) {
    alert.tabIndex = -1;
    alert.focus();
  }
}

function canVisit(index) {
  return index === 0 || index === 1 && !!profiles ||
    index === 2 && !!profiles && (profiles.historical_available || manual !== null) ||
    index >= 3 && !!currentResult;
}

function drawNav() {
  $('#steps').innerHTML = stages.map(([short, full], index) => `<li>
    <button type="button" data-step="${index}" ${index === step ? 'aria-current="step"' : ''}
      ${canVisit(index) && !busy ? '' : 'disabled'} aria-label="Step ${index + 1}. ${full}">
      <span class="stage-index">${index + 1}</span><span>${short}</span>
    </button></li>`).join('');
}

function invalidate(matchup = false) {
  currentResult = applied = null;
  if (matchup) profiles = null;
  message();
  drawNav();
}

function focusHeading() {
  const title = $('#page-title');
  title.focus({preventScroll: true});
  window.scrollTo(0, 0);
}

function go(index) {
  if (!canVisit(index) || busy && index !== step) return;
  step = index;
  message();
  render();
  focusHeading();
}

function render() {
  drawNav();
  const views = [matchupView, evidenceView, assumptionsView, () => resultsView(currentResult, activePlan), reportView];
  $('#content').innerHTML = views[step]();
  if (step === 3) bindResults(currentResult, key => { activePlan = key; });
}

function matchupBrief() {
  return `<div class="matchup-brief">
    <span data-fighter-role="a">${esc(fighter(context.fighter_a_id))}</span>
    <span class="versus">vs.</span>
    <span data-fighter-role="b">${esc(fighter(context.fighter_b_id))}</span>
  </div>`;
}

function buttons(next, kind, back = true) {
  return `<div class="actions">${back ? action('Back', 'back', true) : ''}${next ? action(next, kind) : ''}</div>`;
}

function selectFighter(id, label, value) {
  const options = meta.fighters.map(x =>
    `<option value="${esc(x.id)}"${selected(x.id === value)}>${esc(x.name)}</option>`).join('');
  return `<div class="field"><label for="${id}">${label}</label><select id="${id}">${options}</select></div>`;
}

const featuredBouts = [
  {id: 'main', names: ['Khabib Nurmagomedov', 'Conor McGregor'], rounds: 5, label: 'Khabib vs. McGregor'},
  {id: 'co-main', names: ['Tony Ferguson', 'Anthony Pettis'], rounds: 3, label: 'Ferguson vs. Pettis'}
];
const portraits = {
  'Khabib Nurmagomedov': ['khabib-nurmagomedov', '55%', '8%'],
  'Conor McGregor': ['conor-mcgregor', '46%', '15%'],
  'Tony Ferguson': ['tony-ferguson', '47%', '18%'],
  'Anthony Pettis': ['anthony-pettis', '51%', '22%']
};

function activeBout() {
  if (!context || manual !== null || context.weight_class !== 'Lightweight') return '';
  const names = [fighter(context.fighter_a_id), fighter(context.fighter_b_id)];
  return featuredBouts.find(bout => bout.rounds === context.scheduled_rounds &&
    bout.names.every((name, i) => name === names[i]))?.id ?? '';
}

function portrait(name, side) {
  const tokens = name.split(' ');
  const first = tokens.shift();
  const last = tokens.join(' ');
  const image = portraits[name];
  const corner = side === 'a' ? 'Focal fighter' : 'Opponent';
  const label = last ? `<span>${esc(first)}</span><strong>${esc(last)}</strong>` : `<strong>${esc(first)}</strong>`;
  return `<figure class="fighter-portrait corner-${side}${image ? '' : ' is-unpictured'}" data-portrait="${side}">
    <div class="portrait-picture">
      ${image ? `<img src="/images/fighters/${image[0]}.webp" alt="" fetchpriority="high" style="--photo-x:${image[1]};--photo-y:${image[2]}">` :
        `<span class="portrait-initials" aria-hidden="true">${esc(first.charAt(0) + (tokens.at(-1)?.charAt(0) ?? ''))}</span>`}
    </div>
    ${image ? '' : '<span class="portrait-unavailable">Photo unavailable</span>'}
    <figcaption><span class="corner-label"><i aria-hidden="true"></i>${corner}</span>
      <span class="fighter-name">${label}</span></figcaption>
  </figure>`;
}

function matchupStage(loading = false) {
  const names = loading ? featuredBouts[0].names : [
    fighter(context.fighter_a_id), fighter(context.fighter_b_id)
  ];
  const active = activeBout();
  return `<section class="match-stage" aria-labelledby="page-title">
    <div class="match-header"><h1 id="page-title" tabindex="-1">Matchup</h1>
      ${loading ? '' : `<div class="featured" role="group" aria-label="Featured bouts">${featuredBouts.map(bout =>
        `<button type="button" class="bout-tab" data-preset="${bout.id}" aria-pressed="${active === bout.id}">${bout.label}</button>`
      ).join('')}</div>`}
    </div>
    <div class="fight-pair">
      ${portrait(names[0], 'a')}${portrait(names[1], 'b')}
      ${loading ? '' : `<button class="swap-button" type="button" data-action="swap" aria-label="Swap fighters" title="Swap fighters">${icon('swap')}</button>`}
    </div>
  </section>`;
}

function matchupView() {
  return matchupStage() +
    `<section class="match-setup" aria-label="Match settings">
      <div class="fight-fields">
        ${selectFighter('focal', 'Focal fighter', context.fighter_a_id)}
        ${selectFighter('opponent', 'Opponent', context.fighter_b_id)}
        <div class="field"><label for="division">Weight class</label><select id="division">${divisions.map(division =>
          `<option value="${esc(division)}"${selected(division === context.weight_class)}>${esc(division)}</option>`).join('')}</select></div>
        <div class="field"><label for="rounds">Rounds</label><select id="rounds">
          <option value="3"${selected(context.scheduled_rounds === 3)}>3 rounds</option>
          <option value="5"${selected(context.scheduled_rounds === 5)}>5 rounds</option>
        </select></div>
        ${action('Review evidence', 'evidence')}
      </div>
      <details class="cutoff-settings"${openContext ? ' open' : ''} id="context-settings">
        <summary>Data cutoff <span id="cutoff-label">${dateLabel(context.reference_date)}</span></summary>
        <div class="disclosure-body">
          <p>Historical forecasts use bouts before ${dateLabel(meta.context.reference_date)}. Set a manual baseline to use another date.</p>
          <div class="field-grid">
            <div class="field"><label for="mode">Baseline</label><select id="mode">
              <option value="historical"${selected(manual === null)}>Historical forecast</option>
              <option value="manual"${selected(manual !== null)}>Manual win probability</option>
            </select></div>
            ${manual === null ? '' : `
              <div class="field"><label for="manual">Focal fighter win probability (%)</label><input id="manual" type="number" min="1" max="99" step="any" value="${numInput(manual * 100)}"></div>
              <div class="field"><label for="cutoff">Use bouts before</label><input id="cutoff" type="date" value="${esc(context.reference_date)}"></div>`}
          </div>
        </div>
      </details>
    </section>`;
}

function refreshMatchup(sides = []) {
  const ids = {a: context.fighter_a_id, b: context.fighter_b_id};
  for (const side of sides) {
    $(`[data-portrait="${side}"]`).outerHTML = portrait(fighter(ids[side]), side);
  }
  const active = activeBout();
  $('#content').querySelectorAll('[data-preset]').forEach(button => {
    button.setAttribute('aria-pressed', String(button.dataset.preset === active));
  });
}

function chooseBout(key) {
  const bout = featuredBouts.find(entry => entry.id === key);
  if (!bout) return;
  const ids = bout.names.map(name => meta.fighterIds.get(name));
  if (ids.some(id => !id)) return;
  context.fighter_a_id = ids[0];
  context.fighter_b_id = ids[1];
  context.weight_class = 'Lightweight';
  context.scheduled_rounds = bout.rounds;
  context.reference_date = meta.context.reference_date;
  manual = null;
  invalidate(true);
  render();
  $(`[data-preset="${key}"]`).focus({preventScroll: true});
}

function numInput(value) {
  return Number.isFinite(value) ? String(Math.round(value * 1000000) / 1000000) : '';
}

function countLabel(value, singular, plural = singular + 's') {
  return `${num(value, 0)} ${value === 1 ? singular : plural}`;
}

function evidenceView() {
  const [a, b] = profiles.profiles;
  const rows = [
    ['Significant strikes landed / min', a.sig_landed_pm, b.sig_landed_pm, num],
    ['Significant strikes absorbed / min', a.sig_absorbed_pm, b.sig_absorbed_pm, num],
    ['Takedowns landed / 15 min', a.td_landed_15, b.td_landed_15, num],
    ['Takedown defense', a.td_defense, b.td_defense, pct]
  ];
  return heading('Fighter records', `Bouts before ${dateLabel(context.reference_date)}.`) +
    `<section class="profile-board" aria-label="Fighter records">${[a, b].map((p, index) => {
      const name = fighter(p.fighter_id);
      const photo = portraits[name];
      return `<div class="profile">
        ${photo ? `<img class="profile-photo" src="/images/fighters/${photo[0]}.webp" alt="" style="--photo-x:${photo[1]};--photo-y:${photo[2]}">` : ''}
        <div><span class="profile-role">${index ? 'Opponent' : 'Focal fighter'}</span>
          <h2>${esc(name)}</h2>
          <p><strong>${countLabel(p.prior_fights, 'included bout')}</strong> · ${countLabel(p.wins, 'win')} · ${countLabel(p.losses, 'loss', 'losses')}</p>
          <small>${esc(p.last_division || 'Division unavailable')} · Last bout ${dateLabel(p.last_fight)}</small>
        </div>
      </div>`;
    }).join('')}</section>
    <section class="paper-section">
      <h2>Prior bout metrics</h2>
      ${table(['Metric', fighter(a.fighter_id), fighter(b.fighter_id)],
        rows.map(([label, left, right, format]) => [label, format(left, 2), format(right, 2)]), 'Fighter statistics')}
      <small>Takedown defense rates are smoothed where attempts were recorded.</small>
    </section>
    ${profiles.baseline_probability === null ? `<section class="note" role="status">
      <h2>This matchup needs a manual baseline</h2>
      <p>The historical baseline requires two prior bouts per fighter and a matching last recorded division.</p>
      ${action('Enter a manual baseline', 'manual-mode', true)}
    </section>` : `<section class="baseline-ticket"><div>
      <h2>${manual === null ? 'Historical baseline' : 'Manual baseline'}</h2>
      <p>${manual === null ? 'Logistic estimate for the focal fighter. Validation is exploratory.' : 'Win probability entered for this scenario.'}</p>
    </div><strong>${pct(profiles.baseline_probability)}</strong></section>
    ${profiles.baseline_trace ? details('Baseline calculation',
      baselineBreakdown(profiles.baseline_trace, profiles.baseline_probability)) : ''}`}
    ${buttons(profiles.baseline_probability === null ? '' : 'Set the scenario', 'assumptions')}`;
}

function allocation(plan) {
  return `<div class="allocation-row"><div><h3>${planName(plan.name)}</h3>
    <p>${{striking: 'More standing exchanges', grappling: 'More clinch and ground work', balanced: 'Mixed allocation'}[plan.policy_id]}</p>
    </div><div>
      <div class="allocation" aria-hidden="true">${plan.allocation.map(x => `<span style="flex:${x}"></span>`).join('')}</div>
      <div class="allocation-labels">${plan.allocation.map((x, i) => `<span>${['Standing', 'Clinch', 'Ground'][i]} <strong>${pct(x, 0)}</strong></span>`).join('')}</div>
    </div></div>`;
}

function slider(key, label, min, max, hint) {
  return `<div class="slider-field"><div class="slider-heading"><label for="${key}">${label}</label>
    <output id="out-${key}" for="${key}">${num(scenario[key])}</output></div>
    <input type="range" id="${key}" data-scenario="${key}" min="${min}" max="${max}" step=".05"
      value="${scenario[key]}" aria-describedby="hint-${key}">
    <small id="hint-${key}">${hint}</small></div>`;
}

function assumptionsView() {
  return heading('Scenario',
    '',
    matchupBrief()) +
    `<div class="scenario-layout">
      <section class="paper-section">
        <h2>Strategy allocations</h2>
        <p class="muted">Share of planned opportunities by position.</p>
        ${meta.policies.map(allocation).join('')}
        <p class="note">With both effects and the exposure cost set to zero, all three plans tie.</p>
      </section>
      <section class="surface control-surface" aria-labelledby="hypothesis-title">
        <div class="control-heading"><h2 id="hypothesis-title">Model inputs</h2>${action('Reset', 'reset', true)}</div>
        <p class="muted">Effects are assumptions in log-odds units.</p>
        ${slider('striking_effect', 'Striking effect', -1.5, 1.5, 'Positive values favor more standing opportunities in the model.')}
        ${slider('grappling_effect', 'Grappling effect', -1.5, 1.5, 'Depends on assumed opponent resistance.')}
        ${slider('resistance', 'Opponent resistance', 0, 1, 'Scenario index from 0 to 1.')}
        <details class="disclosure" id="advanced-settings"${openAdvanced ? ' open' : ''}>
          <summary>Simulation settings</summary>
          <div class="disclosure-body">
            ${slider('counter_cost', 'Exposure cost', 0, 1, 'Penalty for changing the clinch and ground allocation.')}
            ${slider('effect_half_width', 'Effect uncertainty', 0, 1, 'Half-width around each effect. The absolute effect plus this value must be at most 1.50.')}
            <div class="field-grid">
              <div class="field"><label for="draws">Monte Carlo draws</label><select id="draws">
                ${[1000, 5000, 10000].map(value => `<option value="${value}"${selected(context.draws === value)}>${num(value, 0)}</option>`).join('')}
              </select></div>
              <div class="field"><label for="seed">Seed</label><input id="seed" type="number" min="0" max="4294967295" step="1" value="${esc(context.seed)}"></div>
            </div>
          </div>
        </details>
        <div class="setup-bottom"><span>${manual === null ? 'Historical baseline' : 'Manual baseline'} · <strong>${pct(profiles.baseline_probability)}</strong></span>
          ${action('Run analysis', 'calculate')}</div>
      </section>
    </div>${buttons('', '', true)}`;
}

function reportView() {
  return heading('Export analysis',
    '') +
    `<div class="note"><h2>${conclusion(currentResult)}</h2>
      <p><strong>${currentResult.recommendation.robust ? 'Conditional preference within the tested range.' : 'No robust preference under these assumptions.'}</strong></p>
      ${matchupBrief()}
      <p>Cutoff ${dateLabel(currentResult.context.reference_date)} · ${num(currentResult.context.draws, 0)} draws · seed ${currentResult.context.seed}</p>
      ${scenarioFacts(currentResult.scenario)}</div>
    <section class="paper-section"><h2>Download</h2>
    <div class="download-list">${[
      ['html', 'Analysis report', 'Offline report with charts and tables.'],
      ['zip', 'Analysis bundle', 'Report, inputs, and calculation tables.'],
      ['csv', 'Strategy comparison', 'Strategy scores for a spreadsheet.'],
      ['json', 'Analysis data', 'Inputs, tree, and sensitivity results.']
    ].map(([key, title, text]) => `<button type="button" data-download="${key}"><span class="file-format">${key.toUpperCase()}</span>
      <span><strong>${title}</strong><small>${text}</small></span>${icon('download')}</button>`).join('')}</div></section>
    ${details('Data sources', `<p>Snapshot ${esc(meta.snapshot.dataset_version)} · ${num(meta.quality.retained_fights, 0)} included bouts.</p>
      <ul>${meta.references.map(r => `<li><a href="${esc(r.url)}" target="_blank" rel="noreferrer">${esc(r.title)}</a></li>`).join('')}</ul>`)}
    ${buttons('', '', true)}`;
}

function validateMatch() {
  if (context.fighter_a_id === context.fighter_b_id) throw new Error('Choose two different fighters.');
  if (manual !== null && (!(manual >= .01 && manual <= .99) || !context.reference_date)) {
    throw new Error('Enter a probability from 1% to 99% and a valid cutoff date.');
  }
}

async function run(button, pending, work) {
  if (busy) return;
  const label = button.innerHTML;
  const controls = [...$('#content').querySelectorAll('button, select, input')].filter(control => !control.disabled);
  busy = true;
  drawNav();
  message();
  $('#content').setAttribute('aria-busy', 'true');
  controls.forEach(control => { control.disabled = true; });
  button.textContent = pending;
  try { await work(); }
  catch (error) { message(error.message); }
  finally {
    busy = false;
    $('#content').removeAttribute('aria-busy');
    controls.forEach(control => { control.disabled = false; });
    button.innerHTML = label;
    drawNav();
  }
}

function setStep(index) {
  step = index;
  render();
  focusHeading();
}

async function handleAction(button) {
  switch (button.dataset.action) {
    case 'back': go(step - 1); break;
    case 'assumptions': go(2); break;
    case 'report': go(4); break;
    case 'edit': go(2); break;
    case 'swap':
      [context.fighter_a_id, context.fighter_b_id] = [context.fighter_b_id, context.fighter_a_id];
      $('#focal').value = context.fighter_a_id;
      $('#opponent').value = context.fighter_b_id;
      invalidate(true);
      refreshMatchup(['a', 'b']);
      break;
    case 'manual-mode':
      manual = .5;
      openContext = true;
      invalidate(true);
      setStep(0);
      $('#manual').focus();
      break;
    case 'reset':
      scenario = structuredClone(neutral);
      context.seed = meta.context.seed;
      context.draws = meta.context.draws;
      invalidate();
      render();
      $('[data-action="reset"]').focus();
      break;
    case 'evidence':
      await run(button, 'Loading records…', async () => {
        validateMatch();
        profiles ??= await request('evidence', state());
        setStep(1);
      });
      break;
    case 'calculate':
      await run(button, 'Running analysis…', async () => {
        if (Math.max(Math.abs(scenario.striking_effect), Math.abs(scenario.grappling_effect)) +
          scenario.effect_half_width > 1.500001) {
          throw new Error('Reduce the effect or uncertainty. Their sum must be at most 1.50.');
        }
        if (!Number.isInteger(context.seed) || context.seed < 0 || context.seed > 4294967295) {
          throw new Error('Enter a whole-number seed between 0 and 4294967295.');
        }
        const config = state();
        currentResult = await request('analyze', config);
        applied = config;
        activePlan = currentResult.recommendation.mean_leaders[0];
        setStep(3);
      });
      break;
    case 'retry': await boot(); break;
  }
}

const contextFields = {
  focal: 'fighter_a_id', opponent: 'fighter_b_id', division: 'weight_class',
  rounds: 'scheduled_rounds', cutoff: 'reference_date', draws: 'draws', seed: 'seed'
};

$('#steps').addEventListener('click', event => {
  const button = event.target.closest('[data-step]');
  if (button && !button.disabled) go(Number(button.dataset.step));
});

$('#content').addEventListener('click', event => {
  const button = event.target.closest('button');
  if (!button || busy) return;
  if (button.dataset.preset) chooseBout(button.dataset.preset);
  if (button.dataset.action) void handleAction(button);
  if (button.dataset.download && applied) {
    void run(button, 'Preparing download…', async () => {
      const ext = button.dataset.download;
      const url = URL.createObjectURL(await request(ext, applied, true));
      const link = document.createElement('a');
      link.href = url;
      link.download = 'mma-analysis.' + ext;
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 10000);
    });
  }
});

$('#content').addEventListener('change', event => {
  const {id, value} = event.target;
  if (id === 'mode') {
    manual = value === 'manual' ? .5 : null;
    if (manual === null) context.reference_date = meta.context.reference_date;
    invalidate(true);
    render();
    $('#mode').focus();
  } else if (id === 'manual') {
    manual = value === '' ? NaN : Number(value) / 100;
    invalidate(true);
  } else if (contextFields[id]) {
    context[contextFields[id]] = ['rounds', 'draws', 'seed'].includes(id)
      ? (value === '' ? NaN : Number(value)) : value;
    invalidate(!['draws', 'seed'].includes(id));
    if (step === 0) {
      refreshMatchup(id === 'focal' ? ['a'] : id === 'opponent' ? ['b'] : []);
      if (id === 'cutoff') $('#cutoff-label').textContent = dateLabel(value);
    }
  }
});

$('#content').addEventListener('input', event => {
  const key = event.target.dataset.scenario;
  if (!key) return;
  scenario[key] = Number(event.target.value);
  $('#out-' + key).textContent = num(scenario[key]);
  invalidate();
});

$('#content').addEventListener('toggle', event => {
  if (event.target.id === 'context-settings') openContext = event.target.open;
  if (event.target.id === 'advanced-settings') openAdvanced = event.target.open;
}, true);

async function boot() {
  const content = $('#content');
  content.setAttribute('aria-busy', 'true');
  content.innerHTML = matchupStage(true) + '<p class="loading-note" role="status">Loading fighter records…</p>';
  message();
  try {
    meta = await request('metadata');
    meta.fighterNames = new Map(meta.fighters.map(f => [f.id, f.name]));
    meta.fighterIds = new Map(meta.fighters.map(f => [f.name, f.id]));
    context = {...meta.context};
    render();
  } catch (error) {
    content.innerHTML = '<div class="loading-state">' + heading('Fighter records unavailable', '') + action('Retry', 'retry') + '</div>';
    message(error.message);
  } finally { content.removeAttribute('aria-busy'); }
}

boot();
