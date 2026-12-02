// What a first-time player can add: a card for each kind of system the demo offers (the dev panel chooses which system each card
// places, or no card). Pick one, then click the map near the site. The full toolbar (real products, vehicles, people) is behind
// "Show advanced".

import { useEffect, useRef } from 'react';
import { ECHELONS, STRUCTURES, TOOLBAR, firstClass } from '../sim/config/index.js';
import { echelonFor, symbolPicture } from '../render/symbols.js';
import { money } from '../sim/economy.js';
import { useGame, useTick } from '../ui/hooks.js';
import { demoSettings, kitCards } from './demo-context.js';
import { view } from '../render/view.js';
import { wireStarlink } from './SimplePanels.jsx';

export const simpleSystem = (kind) => firstClass(TOOLBAR.find((g) => g.kind === kind));

export function SimpleToolbar() {
  useTick();
  const game = useGame();
  const { sim } = game;
  const tool = game.getTool(), locked = sim.designLocked(), count = sim.structures.length, groups = sim.people.length;
  const settings = demoSettings(game.storage);
  const seen = useRef(count), seenPeople = useRef(groups);
  // one click on the map places one system, so a first-time player is never left placing more by accident; Take one away stays picked
  useEffect(() => {
    if (count > seen.current && game.getTool() && game.getTool() !== 'sell') game.setTool(game.getTool());
    seen.current = count;
    wireStarlink(game); // each system goes on Starlink as it is placed
  }, [count, game]);
  useEffect(() => { // and one click places one group of soldiers
    if (groups > seenPeople.current && game.getTool() === 'people') game.setTool('people');
    seenPeople.current = groups;
  }, [groups, game]);
  const soldiersOn = (n) => tool === 'people' && view.people.count === n && view.people.role === 'military';
  const pickSoldiers = (n) => {
    if (soldiersOn(n)) { game.setTool('people'); return; } // a second press puts them down
    Object.assign(view.people, { count: n, role: 'military', protection: 'open' });
    if (game.getTool() !== 'people') game.setTool('people');
    game.bump();
  };
  return (
    <div id="simple-toolbar" className="panel">
      <div className="label">ADD TO YOUR DEFENCE</div>
      {locked && <p className="muted">Your defence is locked while the attack is on.</p>}
      {kitCards(settings).map(({ kind, name, line, id, key, of }) => {
        const def = STRUCTURES[id], standard = id === simpleSystem(kind) && of === 1; // with two of a kind, each card says which it is
        return (
          <button key={key} id={`simple-${key}`} className={`simple-card${tool === id ? ' on' : ''}`} disabled={locked} aria-pressed={tool === id} title={def.name} onClick={() => game.setTool(id)}>
            <b>{name}</b><span className="price">{money(def.cost)}</span>
            <small>{standard ? line : def.variantOf ? def.product ?? def.name : !def.product || /^Generic\b/.test(def.product) ? def.name : `${def.name}: ${def.product}`}</small>
          </button>
        );
      })}
      {settings.soldiers.map((n) => {
        const echelon = echelonFor(n), picture = symbolPicture(`friend:infantry:${echelon}`);
        return (
          <button key={`soldiers-${n}`} id={`simple-soldiers-${n}`} className={`simple-card${soldiersOn(n) ? ' on' : ''}`} disabled={locked} aria-pressed={soldiersOn(n)} onClick={() => pickSoldiers(n)}>
            <b className="unit-name">{picture && <img className="unit-symbol" src={picture} alt="" />}{ECHELONS[echelon].name}</b><span className="price">Free</span>
            <small>{n} soldiers, in the open. A blast nearby can hurt them</small>
          </button>
        );
      })}
      <button id="simple-remove" className={`simple-card quiet${tool === 'sell' ? ' on' : ''}`} disabled={locked} aria-pressed={tool === 'sell'} onClick={() => game.setTool('sell')}>
        <b>Take one away</b><small>Then click it on the map</small>
      </button>
      {tool && tool !== 'sell' && !locked && <p id="simple-hint" className="hint">Now click anywhere on the map. Green squares are fine to build on.</p>}
    </div>
  );
}
