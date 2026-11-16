// The Attack panel: which drones the waves send, and how many (AttackChooser.jsx).

import { DRONES } from '../sim/config/index.js';
import { isDefaultMix } from '../sim/attack-mix.js';
import { RUN, useBeside } from './beside.js';
import { AttackChooser } from './AttackChooser.jsx';
import { Movable } from './Movable.jsx';

// A short name for the attack, for the button that opens this.
export function mixLabel(mix, counts = null) {
  if (counts) return `${Object.values(counts).reduce((sum, n) => sum + n, 0)} a wave`;
  if (isDefaultMix(mix)) return 'generic types';
  const origins = [...new Set(mix.map((id) => DRONES[id].origin ?? 'Generic'))];
  return `${mix.length} type${mix.length === 1 ? '' : 's'}${origins.length <= 2 ? `, ${origins.join(' and ')}` : ''}`;
}

export function AttackMix({ onClose }) {
  useBeside('attack-mix', RUN, 'right', []); // opens beside the Run panel
  return (
    <Movable id="attack-mix" title="Enemy" role="region" aria-label="Which drones attack, and how many">
      <div className="up-head">
        <b>Which drones attack, and how many</b>
        <button id="attack-close" aria-label="Close" title="Close" onClick={onClose}>×</button>
      </div>
      <AttackChooser />
    </Movable>
  );
}
