// What to say about unwired systems that no link can reach, for the Start wave warning and the wizard's network step.
// In a city most ground has no tower in view and too little open sky, and Auto-wire then leaves systems out without saying why.

export function strandedNote(count) {
  if (!count) return '';
  const they = count === 1 ? 'it stands' : 'they stand';
  return `${count} cannot be connected where ${they}: no mobile tower in view, and too little open sky for Starlink. Remove ${count === 1 ? 'it' : 'them'} and place ${count === 1 ? 'it' : 'them'} on open or higher ground.`;
}
