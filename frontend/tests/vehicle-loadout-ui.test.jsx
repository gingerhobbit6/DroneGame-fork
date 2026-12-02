// @vitest-environment jsdom
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { createGame } from '../src/game.js';
import { readDrop } from '../src/drag.js';
import { createTools } from '../src/tools.js';
import { createLoadouts } from '../src/game-loadouts.js';
import { slotFor } from '../src/sim/config/index.js';
import { VehicleLoadout, loadoutProblem, transferLoadout } from '../src/ui/VehicleLoadout.jsx';
import { UnitEditor } from '../src/ui/UnitEditor.jsx';
import { UnitTray } from '../src/ui/account/UnitTray.jsx';
import { AccountContext, remaining } from '../src/ui/account/pack.js';
import { GameContext } from '../src/ui/hooks.js';
import { createFakeApi, createFakeStorage } from './support/fake-api.js';

const mounts = [{ slot: 'primary', system: 'jammer' }, { slot: 'sensor_front', system: 'camera_s' }];
const assets = { systems: [{ id: 'jammer', count: 1 }, { id: 'camera_s', count: 1 }, { id: 'rf_s', count: 1 }], vehicles: [{ id: 'hilux', count: 1 }], people: [] };
const $ = selector => document.querySelector(selector);
afterEach(cleanup);

describe('named vehicle loadout choices', () => {
  it('shows the physical positions, count and role-specific choices', () => {
    const onChange = vi.fn();
    render(<VehicleLoadout vehicle="hilux" mounts={mounts} onChange={onChange} />);
    expect(screen.getByText('Vehicle equipment: 2/3 positions')).toBeTruthy();
    const compact = screen.getByLabelText('Vehicle: Front compact sensor');
    expect([...compact.options].map(option => option.value)).toEqual(['', 'rf_s', 'rf', 'camera_s', 'acoustic_s', 'radar_s', 'rf_rfpatrol', 'rf_chuyka', 'camera_podview', 'camera_spyke']);
    fireEvent.change(screen.getByLabelText('Vehicle: Rear compact sensor'), { target: { value: 'rf_s' } });
    expect(onChange).toHaveBeenCalledWith([...mounts, { slot: 'sensor_rear', system: 'rf_s' }]);
  });

  it('reserves neighbouring positions for a large primary turret', () => {
    render(<VehicleLoadout vehicle="boxer" mounts={[{ slot: 'primary', system: 'gun_skyranger' }]} onChange={() => {}} />);
    expect(screen.getByLabelText('Vehicle: Rear compact sensor').disabled).toBe(true);
    expect(screen.getByText('Rear compact sensor (reserved)')).toBeTruthy();
  });

  it('reserves radar clearance only when the radar occupies the primary position', () => {
    const front = { slot: 'sensor_front', system: 'radar_s' }, rear = { slot: 'sensor_rear', system: 'rf_s' };
    const onChange = vi.fn();
    const { rerender } = render(<VehicleLoadout vehicle="hilux" mounts={[front]} onChange={onChange} />);
    const rearSelect = screen.getByLabelText('Vehicle: Rear compact sensor');
    expect(rearSelect.disabled).toBe(false);
    expect(rearSelect.querySelector('option[value="rf_s"]').disabled).toBe(false);
    fireEvent.change(rearSelect, { target: { value: 'rf_s' } });
    expect(onChange).toHaveBeenCalledWith([front, rear]);
    rerender(<VehicleLoadout vehicle="hilux" mounts={[front, rear]} onChange={onChange} />);
    expect(loadoutProblem('hilux', [front, rear])).toBeNull();
    expect(screen.queryByText('Rear compact sensor (reserved)')).toBeNull();
    rerender(<VehicleLoadout vehicle="hilux" mounts={[{ slot: 'primary', system: 'radar_s' }]} onChange={onChange} />);
    expect(screen.getByLabelText('Vehicle: Rear compact sensor').disabled).toBe(true);
    expect(screen.getByText('Rear compact sensor (reserved)')).toBeTruthy();
  });

  it('counts two identical devices twice and prevents exhausted choices', () => {
    const fitted = [{ slot: 'primary', system: 'rf_s' }];
    render(<VehicleLoadout vehicle="hilux" mounts={fitted} stock={{ rf_s: 1, camera_s: 1 }} onChange={() => {}} />);
    expect(screen.getByLabelText('Vehicle: Front compact sensor').querySelector('option[value="rf_s"]').disabled).toBe(true);
    expect(loadoutProblem('hilux', [...fitted, { slot: 'sensor_front', system: 'rf_s' }], { rf_s: 1 })).toMatch(/Only 1/);
  });

  it('keeps compatible assignments when switching to a smaller vehicle', () => {
    const result = transferLoadout('mule', [{ slot: 'primary', system: 'missile_rr' }, mounts[1]]);
    expect(result.mounts).toEqual([mounts[1]]);
    expect(result.removed).toEqual([{ slot: 'primary', system: 'missile_rr' }]);
  });
});

describe('loadout transport and stock', () => {
  it('accepts a bounded loadout and refuses duplicates, incompatible slots and ambiguous identity', () => {
    const item = { system: 'jammer', vehicle: 'hilux', mounts };
    expect(readDrop(JSON.stringify(item))).toEqual(item);
    expect(readDrop(JSON.stringify({ ...item, mounts: [mounts[0], mounts[0]] }))).toBeNull();
    expect(readDrop(JSON.stringify({ ...item, mounts: [{ slot: 'sensor_front', system: 'jammer' }] }))).toBeNull();
    expect(readDrop(JSON.stringify({ ...item, system: 'rf_s' }))).toBeNull();
    expect(readDrop(JSON.stringify({ ...item, mounts: [{ slot: 'sensor_front', system: 'radar_s', settings: { panels: 2 } }] }))).toBeNull();
    expect(readDrop(' '.repeat(20001))).toBeNull();
  });

  it('restores the complete pre-drag loadout and clears it for ordinary systems', () => {
    const tools = createTools(() => {}), before = structuredClone(mounts);
    tools.pickFromTray('jammer', 'hilux', mounts);
    tools.startDrag({ system: 'rf_s' });
    expect(tools.mounts()).toBeNull();
    tools.endDrag();
    expect(tools.mounts()).toEqual(before);
    const copy = tools.mounts(); copy[0].system = 'missile_s';
    expect(tools.mounts()).toEqual(before);
    tools.set('camera_s');
    expect(tools.vehicle()).toBeNull(); expect(tools.mounts()).toBeNull();
  });

  it('preserves a short roof mounting height through drag and click paths', () => {
    const game = createGame({ seed: '1', terrainSeed: '1', api: createFakeApi(), storage: createFakeStorage() });
    game.sim.state.started = true;
    const item = { system: 'camera_s', vehicle: 'hilux', mounts: [{ slot: 'sensor_front', system: 'camera_s', settings: { mount: 2.3 } }] };
    const dropped = readDrop(JSON.stringify(item));
    expect(dropped.mounts[0].settings.mount).toBe(2.3);
    game.pickFromTray(item.system, item.vehicle, item.mounts);
    expect(game.placeSystem(30, 0)).toBeNull();
    expect(game.sim.structures[0].def.mount).toBe(2.3);
    game.dropAt(dropped, -30, 0);
    expect(game.sim.structures[1].def.mount).toBe(2.3);
  });

  it('preserves a pack mast setting when applying it to a short vehicle slot', () => {
    const loadouts = createLoadouts(() => {});
    loadouts.usePackLoadouts([{ id: 'camera_s', settings: { mount: 2.3, nonsense: 4 } }]);
    const fitted = loadouts.assignments('camera_s', 'hilux', [{ slot: 'sensor_front', system: 'camera_s' }]);
    expect(fitted[0].settings.mount).toBe(2.3);
    expect(fitted[0].settings.nonsense).toBeUndefined();
    expect(loadouts.definition('camera_s', null).mount).toBe(5);
    loadouts.usePackLoadouts(null);
    expect(loadouts.assignments('camera_s', 'hilux', [{ slot: 'sensor_front', system: 'camera_s' }])[0].settings.mount).toBe(slotFor('hilux', 'sensor_front').height);
  });

  it('counts a shared carrier once and distinct legacy vehicles separately', () => {
    const structures = [
      { def: { id: 'jammer', vehicle: 'hilux', carrierId: 'carrier-1' } },
      { def: { id: 'camera_s', vehicle: 'hilux', carrierId: 'carrier-1' } },
    ];
    expect(remaining(assets, { structures, people: [] }).vehicles[0].left).toBe(0);
    const held = { ...assets, vehicles: [{ id: 'hilux', count: 3 }] };
    structures.push({ def: { id: 'rf_s', vehicle: 'hilux' } }, { def: { id: 'rf_s', vehicle: 'hilux' } });
    expect(remaining(held, { structures, people: [] }).vehicles[0].left).toBe(0);
  });
});

describe('mounted equipment in the actual UI and command path', () => {
  let game;
  beforeEach(() => {
    game = createGame({ seed: '1', terrainSeed: '1', api: createFakeApi(), storage: createFakeStorage() });
    game.sim.state.started = true;
    game.commands.setPacked({ jammer: 1, camera_s: 1, rf_s: 1 }, { hilux: 1 });
  });
  const shell = children => <GameContext.Provider value={game}><AccountContext.Provider value={{ activeUnit: { id: 1, name: 'Test pack', assets } }}>{children}</AccountContext.Provider></GameContext.Provider>;
  const show = children => render(shell(children));

  it('selects three slots in the tray and places one carrier with all three devices', () => {
    show(<UnitTray />);
    fireEvent.change(screen.getByLabelText('What the Toyota Hilux carries'), { target: { value: 'jammer' } });
    fireEvent.click($('[data-tray-vehicle="hilux"]'));
    fireEvent.change(screen.getByLabelText('Toyota Hilux: Front compact sensor'), { target: { value: 'camera_s' } });
    expect(game.toolMounts()).toHaveLength(2);
    fireEvent.change(screen.getByLabelText('Toyota Hilux: Rear compact sensor'), { target: { value: 'rf_s' } });
    expect(game.toolMounts()).toHaveLength(3);
    act(() => { expect(game.placeSystem(30, 0)).toBeNull(); });
    expect(game.sim.structures.map(system => system.def.id)).toEqual(['jammer', 'camera_s', 'rf_s']);
    expect(new Set(game.sim.structures.map(system => system.def.carrierId)).size).toBe(1);
    expect(remaining(assets, game.sim).vehicles[0].left).toBe(0);
  });

  it('makes sibling devices selectable and removes only the chosen module', () => {
    expect(game.commands.placeVehicle('hilux', 30, 0, mounts)).toBeNull();
    const selected = game.sim.structures[0];
    const shown = show(<UnitEditor s={selected} game={game} />);
    fireEvent.click(screen.getByRole('button', { name: /Front compact sensor:/ }));
    expect(game.getSelected().def.id).toBe('camera_s');
    shown.rerender(shell(<UnitEditor s={game.getSelected()} game={game} />));
    fireEvent.click(screen.getByRole('button', { name: 'Remove this equipment' }));
    fireEvent.click(screen.getByRole('button', { name: 'Sure? Click again' }));
    expect(game.sim.structures.map(system => system.def.id)).toEqual(['jammer']);
    expect(game.sim.structures[0].def.carrierId).toBe(selected.def.carrierId);
  });

  it('refits one position while retaining the unchanged device and shared carrier', () => {
    expect(game.commands.placeVehicle('hilux', 30, 0, mounts)).toBeNull();
    const selected = game.sim.structures[0];
    show(<UnitEditor s={selected} game={game} />);
    fireEvent.click(screen.getByText('Edit vehicle loadout'));
    fireEvent.change(screen.getByLabelText('Selected vehicle: Front compact sensor'), { target: { value: 'rf_s' } });
    fireEvent.click(screen.getByRole('button', { name: 'Apply vehicle loadout' }));
    expect(game.sim.structures.map(system => system.def.id)).toEqual(['jammer', 'rf_s']);
    expect(game.sim.structures[0]).toBe(selected);
    expect(game.sim.structures[1].def.carrierId).toBe(selected.def.carrierId);
    expect(remaining(assets, game.sim).systems.find(line => line.id === 'camera_s').left).toBe(1);
  });

  it('shows slot-specific mast and radar-panel limits', () => {
    game.commands.setPacked(false);
    expect(game.commands.placeVehicle('hilux', 30, 0, [{ slot: 'sensor_front', system: 'radar_s' }])).toBeNull();
    const selected = game.sim.structures[0], slot = slotFor('hilux', 'sensor_front');
    show(<UnitEditor s={selected} game={game} />);
    expect(Number($('#unit-mount').min)).toBeCloseTo(slot.position[1] + .1);
    expect(Number($('#unit-mount').max)).toBe(slot.maxHeight);
    expect($('#unit-mount').step).toBe('any');
    const help = $('#unit-mount').closest('.up-field').textContent;
    const shownMinimum = Number(help.match(/([\d.]+) to [\d.]+ m\./)[1]);
    fireEvent.change($('#unit-mount'), { target: { value: String(shownMinimum) } });
    fireEvent.blur($('#unit-mount'));
    expect(selected.def.mount).toBe(shownMinimum);
    expect(Number($('#unit-panels').max)).toBe(1);
  });
});
