// The end of a run, in plain words: how far it got, what was stopped, and one thing to try. The full report is folded away below.

import { DeploymentReport } from '../ui/DeploymentReport.jsx';
import { unanswered } from '../ui/assistant/guide.js';
import { useGame } from '../ui/hooks.js';
import { useDemo } from './demo-context.js';
import { kgColour, kgText } from './SimplePanels.jsx';

const plural = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;

// One suggestion, from what the player could see for themselves: a kind of drone that nothing in the defence can answer.
export function adviceFor(sim) {
  const gaps = unanswered(sim);
  if (sim.state.leaks === 0 && sim.state.kills === 0) return 'The attack had barely started. Try again and let a wave play out.';
  if (sim.state.leaks === 0) return 'Nothing got through. Try the same map again with fewer systems, or a different place.';
  if (gaps.length) return `Nothing in your defence could stop ${gaps.map((d) => `${d.label.toLowerCase()} drones`).slice(0, 2).join(' or ')}. Try adding a different kind of weapon.`;
  return 'Some drones got through before they could be stopped. Try adding a radar further out, so the weapons get more warning.';
}

export function DemoResult() {
  const game = useGame();
  const { setAdvanced } = useDemo();
  const { sim, commands } = game, { state } = sim;
  const survived = Math.max(state.wave - (state.ended ? 0 : 1), 0);
  const again = () => { commands.reset('keep'); game.setSpeed(2); };
  return (
    <div className="card demo-result">
      <h1>{state.ended ? 'Stood down' : 'The site was overrun'}</h1>
      <p className="lead">Over <b>{plural(survived, 'attack')}</b>, <b id="res-kg" style={{ color: kgColour(state.siteKg ?? 0) }}>{kgText(state.siteKg ?? 0)} kg</b> of enemy warhead exploded inside the site.</p>
      <div className="stats">
        <span>Drones stopped <b id="res-kills">{state.kills}</b></span>
        <span>Got through <b id="res-leaks">{state.leaks}</b></span>
      </div>
      <p id="res-advice">{adviceFor(sim)}</p>
      <div className="demo-actions">
        <button id="btn-restart" className="primary" onClick={again}>Try again</button>
        <button id="btn-another" onClick={() => game.leaveWorld()}>Another map</button>
        <button id="btn-show-advanced" className="quiet" onClick={() => setAdvanced(true)}>Show advanced</button>
      </div>
      <details><summary>The full report</summary><DeploymentReport report={sim.report()} /></details>
    </div>
  );
}
