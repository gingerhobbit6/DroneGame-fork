// Three short prompts before the first wave, nothing during one: look at the defence, add one thing, press Start. Each can be skipped.

import { useEffect, useState } from 'react';
import { Spotlight } from '../ui/assistant/Spotlight.jsx';
import { useGame, useTick } from '../ui/hooks.js';

const STEPS = [
  { id: 'look', text: 'This is your defence, already set up on a real place. The red ring is the site the drones are after, and the circles show how far each system reaches.', go: 'Next' },
  { id: 'add', text: 'Add one more thing. Pick a Radar on the right, then click the map near the ring. Green squares are fine to build on.', spot: '#simple-radar', go: 'Skip this' },
  { id: 'start', text: 'Ready? Press Start the attack. Drones fly in from the edge of the map. You cannot change the defence while they come.', spot: '#btn-wave', go: null },
];

export function DemoCoach() {
  useTick();
  const game = useGame();
  const { state, structures } = game.sim;
  const [at, setAt] = useState(0);
  const [startCount, setStartCount] = useState(null); // how many systems there were when the "add" step began
  const live = state.started && state.wave === 0 && !state.over;
  useEffect(() => { if (!state.started) { setAt(0); setStartCount(null); } }, [state.started]);
  useEffect(() => { if (STEPS[at]?.id === 'add' && startCount == null) setStartCount(structures.length); }, [at, startCount, structures.length]);
  // placing something is the answer to "add one more thing"
  useEffect(() => { if (STEPS[at]?.id === 'add' && startCount != null && structures.length > startCount) setAt(2); }, [at, startCount, structures.length]);
  if (!live || at >= STEPS.length) return null;
  const step = STEPS[at];
  return (
    <>
      <div id="demo-coach" className="panel" role="status">
        <div className="label">STEP {at + 1} OF {STEPS.length}</div>
        <p>{step.text}</p>
        {step.go && <button className="wz-go" onClick={() => setAt(at + 1)}>{step.go}</button>}
        <button className="quiet" onClick={() => setAt(STEPS.length)}>Hide these tips</button>
      </div>
      {step.spot && <Spotlight selector={step.spot} />}
    </>
  );
}
