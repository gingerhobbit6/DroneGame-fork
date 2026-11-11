// Which drones attack, and how many: waves of their own size that grow, or exact numbers that every wave sends. The Attack panel
// and the wizard both show this. Saved with the laydown, and locked once the first wave starts, like the laydown.

import { DRONES, THREAT_GROUPS } from '../sim/config/index.js';
import { DEFAULT_MIX, MAX_PER_TYPE, SKILLS, isDefaultMix } from '../sim/attack-mix.js';
import { makeWave } from '../sim/waves.js';
import { hex, useGame, useTick } from './hooks.js';
import { NumberInput } from './NumberInput.jsx';

const START_COUNT = 3; // of a type just ticked, as in the sandbox
const even = () => 0.5; // a wave's size and types do not depend on its rolls
export const waveSize = (n, mix, counts) => makeWave(n, even, mix, counts).length;
const total = (counts) => Object.values(counts).reduce((sum, n) => sum + n, 0);
// What wave 1 sends from this mix, as exact numbers: where exact numbers start from, so switching changes nothing by itself.
function firstWave(mix) {
  const counts = {};
  for (const q of makeWave(1, even, mix)) counts[q.type] = (counts[q.type] || 0) + 1;
  return counts;
}

// The attack in a sentence, for the wizard's last check and the button that opens the panel.
export function attackSummary({ attack, attackCounts, attackSkill }) {
  const flownAs = (id) => (attackSkill[id] ? ` (${attackSkill[id]})` : '');
  if (attackCounts) return `${total(attackCounts)} drones every wave: ${Object.entries(attackCounts).map(([id, n]) => `${n} ${DRONES[id].label ?? DRONES[id].name}${flownAs(id)}`).join(', ')}`;
  const skilled = attack.filter((id) => attackSkill[id]).map((id) => `${DRONES[id].label ?? DRONES[id].name}${flownAs(id)}`);
  return `waves that grow: ${[1, 2, 3].map((n) => waveSize(n, attack)).join(', ')} drones, then more${skilled.length ? `; ${skilled.join(', ')}` : ''}`;
}

export function AttackChooser() {
  useTick();
  const game = useGame();
  const { sim, commands } = game;
  const { attack: mix, attackCounts: counts, attackSkill: skill } = sim.state, ticked = new Set(mix), locked = sim.designLocked();
  const say = (problem) => { if (problem) game.toast(problem); };
  const setMix = (ids) => say(commands.setAttack(ids));
  const setCounts = (next) => say(commands.setAttackCounts(next));
  const toggle = (id, on) => {
    if (!counts) return setMix(on ? [...mix, id] : mix.filter((x) => x !== id));
    const { [id]: _, ...rest } = counts;
    return setCounts(on ? { ...counts, [id]: START_COUNT } : rest);
  };
  return (
    <div className="attack-chooser">
      <fieldset className="ac-mode" disabled={locked}>
        <legend>How many come</legend>
        <label><input type="radio" name="attack-mode" id="attack-standard" checked={!counts} onChange={() => setCounts(null)} /> Waves that grow: {[1, 2, 3].map((n) => waveSize(n, mix)).join(', ')} drones, then more</label>
        <label><input type="radio" name="attack-mode" id="attack-exact" checked={!!counts} onChange={() => setCounts(firstWave(mix))} /> Exact numbers: every wave sends what you set</label>
      </fieldset>
      <p className="note">
        {counts
          ? 'Tick a drone and type how many. Every wave sends exactly these, one of each type every 20 seconds, each from its own direction.'
          : 'Tick any mix. The drones you tick take turns in the place of their type: first-person-view, fibre-optic, fixed-wing or spotter. Spotters only come if you tick one.'}
        {' '}Each has a skill: a novice flies high and is easier to hit and jam, an expert flies low and is harder.
      </p>
      {locked && <p className="note warn">Locked once the first wave starts, so the run stays comparable.</p>}
      {THREAT_GROUPS.map((group, i) => {
        const n = group.drones.filter((d) => ticked.has(d.id)).length;
        return (
          <details key={group.name} open={i === 0 || n > 0}>
            <summary>{group.name}{n ? ` (${n} ticked)` : ''}</summary>
            {group.drones.map((d) => (
              <div key={d.id} className="am-threat">
                <label>
                  <input type="checkbox" data-attack={d.id} checked={ticked.has(d.id)} disabled={locked} onChange={(e) => toggle(d.id, e.target.checked)} />
                  <i style={{ background: hex(d.color) }} /><span title={d.name}>{d.label ?? d.name}</span>
                </label>
                {ticked.has(d.id) && (
                  <select data-attack-skill={d.id} aria-label={`How well ${d.name} is flown`} title="Skill: how it flies, and how hard it is to hit and jam" value={skill[d.id] ?? 'trained'} disabled={locked} onChange={(e) => say(commands.setAttackSkill(d.id, e.target.value))}>
                    {Object.entries(SKILLS).map(([id, s]) => <option key={id} value={id}>{s.name}</option>)}
                  </select>
                )}
                {counts?.[d.id] != null && <NumberInput data-attack-count={d.id} aria-label={`How many ${d.name} in every wave`} value={counts[d.id]} min={1} max={MAX_PER_TYPE} step={1} disabled={locked} onCommit={(v) => setCounts({ ...counts, [d.id]: v })} />}
              </div>
            ))}
            {!counts && (
              <div className="row">
                <button data-attack-all={group.name} disabled={locked} onClick={() => setMix([...mix, ...group.drones.map((d) => d.id)])}>Tick all of these</button>
                <button data-attack-only={group.name} disabled={locked} onClick={() => setMix(group.drones.map((d) => d.id))}>Only these</button>
              </div>
            )}
          </details>
        );
      })}
      <p id="attack-total" className="ac-total">{counts ? `Every wave: ${total(counts)} drone${total(counts) === 1 ? '' : 's'}` : `Wave 1: ${waveSize(1, mix)} drones`}</p>
      {!counts && <div className="row"><button id="attack-generic" disabled={locked || isDefaultMix(mix)} onClick={() => setMix(DEFAULT_MIX)}>Back to the generic types</button></div>}
    </div>
  );
}
