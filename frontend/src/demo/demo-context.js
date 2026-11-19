// The demo's one switch: simple, or everything. The choice is kept in this browser as a convenience, and the page copes with no storage.

import { createContext, useContext } from 'react';

export const ADVANCED_KEY = 'bombadil-demo.advanced';

export const DemoContext = createContext({ advanced: false, setAdvanced: () => {} });
export const useDemo = () => useContext(DemoContext);

export function readAdvanced(storage) {
  try { return storage?.getItem(ADVANCED_KEY) === '1'; } catch { return false; }
}
export function saveAdvanced(storage, on) {
  try { if (on) storage?.setItem(ADVANCED_KEY, '1'); else storage?.removeItem(ADVANCED_KEY); } catch { /* blocked storage only loses the convenience */ }
}

// The four things a first-time player can add, in the words of someone who has never heard of a SAPIENT node.
// kind: the toolbar row the system is the standard one of (STRUCTURES, through firstClass).
export const SIMPLE_KIT = [
  { kind: 'radar', name: 'Radar', line: 'Sees drones from far away' },
  { kind: 'camera', name: 'Camera', line: 'Shows what a drone is, close in' },
  { kind: 'jammer', name: 'Jammer', line: 'Cuts the radio link of piloted drones' },
  { kind: 'interceptor', name: 'Interceptor', line: 'A drone that hunts and rams drones' },
];
