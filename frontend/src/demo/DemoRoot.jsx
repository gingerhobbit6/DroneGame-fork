// The demo's whole page: no login and no profile, a guest straight into the game. The simple screen shows until the player asks
// for everything, with the one switch in the header.

import { useCallback, useEffect, useMemo, useState } from 'react';
import { view } from '../render/view.js';
import { App } from '../ui/App.jsx';
import { AccountContext } from '../ui/account/pack.js';
import { DemoContext, readAdvanced, saveAdvanced } from './demo-context.js';
import { GameContext } from '../ui/hooks.js';
import { GUEST } from './demo-api.js';
import { AuthorBar, isAuthoring } from './AuthorBar.jsx';
import { DevPanel, isDev } from './DevPanel.jsx';

// What the full screen's panels ask of an account: nobody has a deployment pack, and nothing hides the game.
const GUEST_ACCOUNT = { user: GUEST, activeUnit: null, covered: false, deploy() {}, openProfile() {}, editPack() {}, signOut() {}, leave() {} };

export function DemoRoot({ game }) {
  const [advanced, setAdvancedState] = useState(() => { view.demo = true; view.advanced = readAdvanced(game.storage); return view.advanced; });
  const setAdvanced = useCallback((on) => {
    saveAdvanced(game.storage, on);
    game.setViewOption('advanced', on);
    setAdvancedState(on);
  }, [game]);
  useEffect(() => { game.setCovered(false); }, [game]);
  const demo = useMemo(() => ({ advanced, setAdvanced }), [advanced, setAdvanced]);
  return (
    <AccountContext.Provider value={GUEST_ACCOUNT}>
      <DemoContext.Provider value={demo}>
        <App game={game} simple={!advanced} />
        {isDev() ? <GameContext.Provider value={game}><DevPanel /></GameContext.Provider> /* it has the author's save button too */
          : isAuthoring() && <GameContext.Provider value={game}><AuthorBar /></GameContext.Provider>}
      </DemoContext.Provider>
    </AccountContext.Provider>
  );
}
