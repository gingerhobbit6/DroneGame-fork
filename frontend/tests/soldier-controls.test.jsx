// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it } from 'vitest';
import { view } from '../src/render/view.js';
import { GameContext } from '../src/ui/hooks.js';
import { PeopleChoice } from '../src/ui/PeoplePicker.jsx';

const initial = { soldierDetail: view.soldierDetail, soldierManpacks: view.soldierManpacks, people: view.people };
afterEach(() => { cleanup(); Object.assign(view, initial); });

it('offers cosmetic manpacks when detailed soldiers are enabled', () => {
  view.people = { count: 1, protection: 'open', role: 'civilian' };
  view.soldierDetail = true;
  view.soldierManpacks = false;
  const game = { sim: { people: [], designLocked: () => false }, bump: () => rerender(controls()) };
  const controls = () => <GameContext.Provider value={game}><PeopleChoice /></GameContext.Provider>;
  const { rerender } = render(controls());
  expect(screen.queryByRole('checkbox', { name: 'Detailed soldiers' })).toBeNull();
  fireEvent.click(document.querySelector('button[data-role="military"]'));
  const detail = screen.getByRole('checkbox', { name: 'Detailed soldiers' });
  const packs = screen.getByRole('checkbox', { name: 'Show manpacks' });
  expect(detail.checked).toBe(true);
  fireEvent.click(packs);
  expect(view.soldierManpacks).toBe(true);
  fireEvent.click(detail);
  expect(view.soldierDetail).toBe(false);
  expect(packs.disabled).toBe(true);
  fireEvent.click(detail);
  expect(packs.disabled).toBe(false);
  expect(packs.checked).toBe(true);
});
