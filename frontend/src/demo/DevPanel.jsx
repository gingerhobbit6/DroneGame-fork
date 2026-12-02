// For whoever is running or preparing the demo, not for the player: shown on the dev server, or with ?dev on the address. It chooses
// the system behind each "Add to your defence" card (or none), and the drones the launch panel offers; keeps the defence editable
// during the attack; and saves the starter defence. Its choices are kept in this browser (demo-context.js).

import { useEffect, useState } from 'react';
import { DRONES, ECHELONS, STRUCTURES, THREAT_GROUPS, TOOLBAR } from '../sim/config/index.js';
import { echelonFor } from '../render/symbols.js';
import { money } from '../sim/economy.js';
import { download, useGame, useTick } from '../ui/hooks.js';
import { mapOfWorld, starterFile } from './AuthorBar.jsx';
import { KIT_WORDS, MAX_PER_KIND, SOLDIER_GROUPS, demoSettings, setDemoSettings, useDemo } from './demo-context.js';
import { DEMO_ATTACK, TYPE_TAGS, isStrike, tagColour, typeTag } from './representative-attack.js';

export const isDev = (search = globalThis.location?.search ?? '') => (!!import.meta.env?.DEV && import.meta.env.MODE !== 'test') || new URLSearchParams(search).has('dev');

// A kind's systems for its dropdown: the generic sizes, then the real products.
export function systemChoices(kind) {
  const classes = TOOLBAR.find((g) => g.kind === kind)?.classes ?? [];
  return [['Generic', classes.filter((id) => !STRUCTURES[id].variantOf)], ['Real systems', classes.filter((id) => STRUCTURES[id].variantOf)]].filter(([, ids]) => ids.length);
}
// a generic size says which real product its figures come from, as "Small radar: Echodyne EchoGuard"
export const optionName = (id) => {
  const d = STRUCTURES[id];
  if (d.variantOf) return `${d.product ?? d.name}, ${money(d.cost)}`; // a real product by its maker's name, as "Echodyne EchoShield"
  return `${d.name}${d.product && !/^Generic\b/.test(d.product) ? `: ${d.product}` : ''}, ${money(d.cost)}`;
};
// Which groups of soldiers Add to your defence offers, ticked. They always stand in the open.
function SoldierDropdown({ chosen, onChange }) {
  return (
    <details id="dev-soldiers" className="dev-dropdown">
      <summary>{chosen.length ? chosen.map((n) => ECHELONS[echelonFor(n)].name).join(', ') : 'None'}</summary>
      <div className="dev-dropdown-body">
        <div className="dev-row"><span className="muted">Each a card of its own</span><button onClick={() => onChange([])}>None</button></div>
        <fieldset className="dev-systems">
          {SOLDIER_GROUPS.map((n) => (
            <label key={n} className="dev-check">
              <input type="checkbox" checked={chosen.includes(n)} onChange={(e) => onChange(e.target.checked ? [...chosen, n] : chosen.filter((x) => x !== n))} /> {ECHELONS[echelonFor(n)].name}: {n} soldiers
            </label>
          ))}
        </fieldset>
      </div>
    </details>
  );
}

const droneName = (id) => DRONES[id].label ?? DRONES[id].name;
const shortName = (id) => { const d = STRUCTURES[id]; return d.variantOf ? (d.product ?? d.name) : d.name; };

// One kind's systems, ticked up to MAX_PER_KIND, each ticked one a card of its own. Once the limit is reached the rest wait, greyed.
function SystemDropdown({ kind, chosen, onChange }) {
  const full = chosen.length >= MAX_PER_KIND;
  const tick = (id, on) => onChange(on ? [...chosen, id] : chosen.filter((x) => x !== id));
  return (
    <details id={`dev-card-${kind}`} className="dev-dropdown">
      <summary>{chosen.length ? chosen.map(shortName).join(', ') : 'None'}</summary>
      <div className="dev-dropdown-body">
        <div className="dev-row"><span className="muted">Up to {MAX_PER_KIND}, each a card of its own</span><button onClick={() => onChange([])}>None</button></div>
        {systemChoices(kind).map(([group, ids]) => (
          <fieldset key={group} className="dev-systems">
            <legend>{group}</legend>
            {ids.map((id) => (
              <label key={id} className="dev-check" title={STRUCTURES[id].desc}>
                <input type="checkbox" checked={chosen.includes(id)} disabled={full && !chosen.includes(id)} onChange={(e) => tick(id, e.target.checked)} /> {optionName(id)}
              </label>
            ))}
          </fieldset>
        ))}
      </div>
    </details>
  );
}

// the countries' rows, named short to fit beside their dropdowns as the system kinds do
const groupName = (name) => ({ 'Generic types': 'Generic', 'Commercial off the shelf': 'Off the shelf' })[name] ?? name;

// One country's drones, ticked. Every ticked drone gets a row of launch buttons.
function DroneDropdown({ group, chosen, onChange }) {
  const ids = group.drones.map((d) => d.id), mine = ids.filter((id) => chosen.includes(id));
  const set = (on) => onChange(on ? [...new Set([...chosen, ...ids])] : chosen.filter((id) => !ids.includes(id)));
  return (
    <details id={`dev-drones-${groupName(group.name).toLowerCase().replace(/\W+/g, '-')}`} className="dev-dropdown">
      <summary>{mine.length ? mine.map(droneName).join(', ') : 'None'}</summary>
      <div className="dev-dropdown-body">
        <div className="dev-row"><span className="muted">{mine.length} of {ids.length}</span><button onClick={() => set(true)}>All</button><button onClick={() => set(false)}>None</button></div>
        <fieldset className="dev-systems">
          {group.drones.map((d) => (
            <label key={d.id} className="dev-check" title={`${d.name}. ${TYPE_TAGS[typeTag(d.id)]}`}>
              <input type="checkbox" checked={chosen.includes(d.id)} onChange={(e) => onChange(e.target.checked ? [...chosen, d.id] : chosen.filter((x) => x !== d.id))} />
              <b className="drone-tag" style={{ color: tagColour(d.id) }}>{typeTag(d.id)}</b>{droneName(d.id)}
            </label>
          ))}
        </fieldset>
      </div>
    </details>
  );
}

export function DevPanel() {
  useTick();
  const game = useGame();
  const { sim, commands, storage } = game, { state } = sim;
  const { advanced } = useDemo();
  const [open, setOpen] = useState(!advanced);
  useEffect(() => setOpen(!advanced), [advanced]); // the full screen's panels fill the corners, so there it starts folded, at the top
  const [unlocked, setUnlocked] = useState(false);
  const [maps, setMaps] = useState(null);
  const [note, setNote] = useState('');
  useEffect(() => { game.api.maps().then(setMaps, () => setMaps([])); }, [game]);
  if (!state.started) return null;

  const settings = demoSettings(storage);
  const change = (next) => { setDemoSettings(storage, { ...settings, ...next }); game.bump(); };
  const setCards = (kind, ids) => change({ cards: { ...settings.cards, [kind]: ids } });
  const setDrones = (ids) => {
    change({ drones: ids });
    if (!sim.designLocked() && ids.some(isStrike)) commands.setAttack(ids); // what an unnamed track is judged to be follows the drones that come
  };
  const unlock = (on) => { commands.setDesignUnlocked(on); setUnlocked(on); };
  const map = mapOfWorld(maps, state.terrainSeed), count = sim.currentLaydown().structures.length;
  const people = sim.people.filter((g) => !g.patrol), soldiers = people.reduce((sum, g) => sum + g.count, 0);
  const save = () => {
    download(`${map.file.replace(/\.sgmap$/, '')}.laydown.json`, JSON.stringify(starterFile(sim, map), null, 1), 'application/json');
    setNote(`Saved ${count} systems. Move the file into demo-maps, then run the demo build.`);
  };

  return (
    <div id="dev-panel" className={`panel${open ? '' : ' shut'}${advanced ? ' in-advanced' : ''}`}>
      <button className="dev-head quiet" aria-expanded={open} onClick={() => setOpen(!open)}><span className="label">DEV OPTIONS</span><span>{open ? '−' : '+'}</span></button>
      {open && <>
        <section>
          <div className="label">ADD TO YOUR DEFENCE: WHAT EACH CARD PLACES</div>
          {KIT_WORDS.map(({ kind, name }) => (
            <div key={kind} className="dev-pick">
              <span>{name}</span>
              <SystemDropdown kind={kind} chosen={settings.cards[kind] ?? []} onChange={(ids) => setCards(kind, ids)} />
            </div>
          ))}
        </section>
        <section>
          <div className="label">DRONES TO LAUNCH</div>
          <p id="dev-drone-key" className="launch-key">
            {Object.entries(TYPE_TAGS).map(([tag, text]) => <span key={tag} title={text}><b>{tag}</b> {text.split(':')[0].toLowerCase()}</span>)}
          </p>
          <div className="dev-row">
            <button onClick={() => setDrones(THREAT_GROUPS.flatMap((g) => g.drones.map((d) => d.id)))}>All</button>
            <button onClick={() => setDrones([])}>None</button>
            <button onClick={() => setDrones(DEMO_ATTACK)}>Generic and Russian</button>
          </div>
          {THREAT_GROUPS.map((g) => (
            <div key={g.name} className="dev-pick">
              <span>{groupName(g.name)}</span>
              <DroneDropdown group={g} chosen={settings.drones} onChange={setDrones} />
            </div>
          ))}
          <p className="muted">Each one gets a row of launch buttons on the right, above Launch a combined attack.</p>
        </section>
        <section>
          <div className="label">PEOPLE</div>
          <div className="dev-pick">
            <span>Soldiers</span>
            <SoldierDropdown chosen={settings.soldiers} onChange={(soldiers) => change({ soldiers })} />
          </div>
          {soldiers > 0 && <button id="dev-clear-people" disabled={sim.designLocked()} onClick={() => people.forEach((g) => commands.removePeople(g.id))}>Remove all {soldiers} soldiers</button>}
        </section>
        <section>
          <div className="label">DEFENCE</div>
          <label className="dev-check"><input id="dev-starter" type="checkbox" checked={settings.starter} onChange={(e) => change({ starter: e.target.checked })} /> Open maps with the starter defence</label>
          <label className="dev-check"><input type="checkbox" checked={unlocked} onChange={(e) => unlock(e.target.checked)} /> Edit the defence during the attack</label>
          {map ? <button disabled={!count} onClick={save}>Save as the starter defence for {map.name}</button> : <p className="muted">This is not one of the demo maps.</p>}
        </section>
        {note && <p className="hint" role="status">{note}</p>}
      </>}
    </div>
  );
}
