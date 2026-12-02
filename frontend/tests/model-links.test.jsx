// @vitest-environment jsdom
import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, expect, it } from 'vitest';
import { createGame } from '../src/game.js';
import { GameContext } from '../src/ui/hooks.js';
import { ModelLink } from '../src/ui/ModelLink.jsx';
import { ControlPanel } from '../src/ui/ControlPanel.jsx';
import { UnitPanel } from '../src/ui/UnitPanel.jsx';
import { assetForLocation } from '../src/asset-preview/catalogue.js';
import { createFakeApi, createFakeStorage } from './support/fake-api.js';

afterEach(cleanup);

function linkedAsset(label) {
  const link = screen.getByRole('link', { name: label });
  expect(link.target).toBe('_blank');
  expect(link.rel).toBe('noopener');
  return assetForLocation(link.pathname, link.search).id;
}

it('opens the catalogue from Controls and the correct artwork for both parts of a mounted camera', () => {
  const game = createGame({ seed: '1', terrainSeed: '1', api: createFakeApi(), storage: createFakeStorage() });
  const camera = game.sim.addStructure('camera', 1, 1);
  camera.def.vehicle = 'themis';
  game.select(camera);
  render(<GameContext.Provider value={game}><ControlPanel /><UnitPanel /></GameContext.Provider>);
  expect(screen.getByRole('link', { name: 'Model catalogue' }).pathname).toBe('/drones.html');
  expect(linkedAsset('View 3D model')).toBe('camera');
  expect(linkedAsset('View carrier model')).toBe('mule');
});

it.each(['', 'constructor', 'https://example.com/model.glb', 'missing-model'])('omits an unknown artwork ID %j', id => {
  render(<ModelLink id={id} />);
  expect(screen.queryByRole('link')).toBeNull();
});
