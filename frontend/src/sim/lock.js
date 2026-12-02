// Once the first wave starts the design is locked: systems, people, the patrol, the area and the network stay as they were.
// A leaf module, so people.js can use it without importing laydown.js, which imports people.js.

export const LAYDOWN_LOCKED = 'The laydown is locked once the first wave starts';
// w.designUnlocked: the demo's dev tools can keep everything editable during the attack (setDesignUnlocked)
export const designLocked = (w) => w.state.wave > 0 && !w.designUnlocked;
