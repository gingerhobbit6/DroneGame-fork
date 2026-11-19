// What a first-time player can add: four cards, each the standard system of its kind. Pick one, then click the map near the site.
// Nothing else is offered here. The full toolbar (nine kinds, real products, vehicles, people) is behind "Show advanced".

import { useEffect, useRef } from 'react';
import { STRUCTURES, TOOLBAR, firstClass } from '../sim/config/index.js';
import { money } from '../sim/economy.js';
import { useGame, useTick } from '../ui/hooks.js';
import { SIMPLE_KIT } from './demo-context.js';

export const simpleSystem = (kind) => firstClass(TOOLBAR.find((g) => g.kind === kind));

export function SimpleToolbar() {
  useTick();
  const game = useGame();
  const { sim } = game;
  const tool = game.getTool(), locked = sim.designLocked(), count = sim.structures.length;
  const seen = useRef(count);
  // one click on the map places one system, so a first-time player is never left placing more by accident; Take one away stays picked
  useEffect(() => {
    if (count > seen.current && game.getTool() && game.getTool() !== 'sell') game.setTool(game.getTool());
    seen.current = count;
  }, [count, game]);
  return (
    <div id="simple-toolbar" className="panel">
      <div className="label">ADD TO YOUR DEFENCE</div>
      {locked && <p className="muted">Your defence is locked while the attack is on.</p>}
      {SIMPLE_KIT.map(({ kind, name, line }) => {
        const id = simpleSystem(kind);
        return (
          <button key={kind} id={`simple-${kind}`} className={`simple-card${tool === id ? ' on' : ''}`} disabled={locked} aria-pressed={tool === id} onClick={() => game.setTool(id)}>
            <b>{name}</b><span className="price">{money(STRUCTURES[id].cost)}</span>
            <small>{line}</small>
          </button>
        );
      })}
      <button id="simple-remove" className={`simple-card quiet${tool === 'sell' ? ' on' : ''}`} disabled={locked} aria-pressed={tool === 'sell'} onClick={() => game.setTool('sell')}>
        <b>Take one away</b><small>Then click it on the map</small>
      </button>
      {tool && tool !== 'sell' && !locked && <p id="simple-hint" className="hint">Now click the map, near the red ring. Green squares are fine to build on.</p>}
    </div>
  );
}
