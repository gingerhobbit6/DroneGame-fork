// Three short prompts before the first attack, nothing during one: look at the site, add a system, launch some drones. Each can be skipped.

import { useEffect, useState } from 'react';
import { Spotlight } from '../ui/assistant/Spotlight.jsx';
import { useGame, useTick } from '../ui/hooks.js';

const STEPS = [
  { id: 'look', text: 'This is a real place. The red ring is the site the drones are after. You build its defence from the cards on the right.', go: 'Next' },
  { id: 'add', text: 'Start with a Radar: pick it on the right, then click anywhere on the map. Green squares are fine to build on. The circles show how far each system reaches.', spot: '#simple-radar', go: 'Skip this' },
  { id: 'start', text: 'Ready? Launch some drones from the list on the right: a few of one kind, or a combined attack. They fly in from all round. You cannot change the defence once the first one is launched.', spot: '#simple-launch', go: null },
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
