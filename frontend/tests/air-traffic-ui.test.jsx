// @vitest-environment jsdom
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { createGame } from '../src/game.js';
import { GameContext } from '../src/ui/hooks.js';
import { AirTrafficPicker } from '../src/ui/AirTrafficPicker.jsx';
import { AccountContext } from '../src/ui/account/pack.js';
import { createFakeApi, createFakeStorage } from './support/fake-api.js';

let game, sim;
const $ = sel => document.querySelector(sel);
beforeEach(() => {
  game = createGame({ seed: '1', terrainSeed: '1', api: createFakeApi(), storage: createFakeStorage() });
  game.getReplay = () => null; sim = game.sim;
});
afterEach(cleanup);
const panel = () => {
  render(<GameContext.Provider value={game}><div id="hud-top-right" style={{ width: 190, overflow: 'auto' }}><AirTrafficPicker /></div></GameContext.Provider>);
  fireEvent.click($('#btn-airspace'));
};

describe('airspace settings', () => {
  it('removes the portal and its keyboard controls while the account screen covers the game', () => {
    const page = covered => <GameContext.Provider value={game}><AccountContext.Provider value={{ covered }}>
      <div inert={covered}><AirTrafficPicker /></div>
    </AccountContext.Provider></GameContext.Provider>;
    const { rerender } = render(page(false));
    fireEvent.click($('#btn-airspace'));
    const field = $('#airspace-profile'); field.focus();
    expect(document.activeElement).toBe(field);
    rerender(page(true));
    expect($('#air-traffic-panel')).toBeNull();
    expect(field.isConnected).toBe(false);
    expect(document.activeElement).not.toBe(field);
    expect($('#btn-airspace').getAttribute('aria-expanded')).toBe('false');
    rerender(page(false));
    expect($('#air-traffic-panel')).not.toBeNull();
    expect($('#btn-airspace').getAttribute('aria-expanded')).toBe('true');
  });
  it('escapes the clipping HUD container and removes its popup when closed', () => {
    panel();
    expect($('#hud-top-right').contains($('#btn-airspace'))).toBe(true);
    expect($('#hud-top-right').contains($('#air-traffic-panel'))).toBe(false);
    const summary = screen.getByText('Inspect an aircraft in the game');
    fireEvent.click(summary);
    expect(summary.parentElement.open).toBe(true);
    fireEvent.click(screen.getByLabelText('Close air traffic settings'));
    expect($('#air-traffic-panel')).toBeNull();
    expect($('#btn-airspace').getAttribute('aria-expanded')).toBe('false');
    fireEvent.click($('#btn-airspace'));
    expect($('#air-traffic-panel')).not.toBeNull();
  });
  it('keeps wartime civilian airspace closed until an exception is selected', () => {
    panel();
    fireEvent.change($('#airspace-profile'), { target: { value: 'wartime' } });
    expect($('#airspace-estimate').textContent).toContain('0.0 civilian');
    fireEvent.click($('#airspace-birds'));
    fireEvent.click($('[data-traffic-military="chinook"]'));
    expect(sim.state.traffic).toMatchObject({ birds: true, military: ['chinook'], exceptions: false });
    expect($('#airspace-estimate').textContent).toContain('0.0 civilian');
    fireEvent.click($('#airspace-exceptions'));
    expect(sim.currentLaydown().traffic).toMatchObject({ profile: 'wartime', exceptions: true });
    expect($('#airspace-estimate').textContent).toContain('0.3 civilian');
  });
  it('authors a custom route and rejects a rate outside the allowed bounds', () => {
    panel(); fireEvent.change($('#airspace-profile'), { target: { value: 'custom' } });
    fireEvent.click(screen.getByText('Add air route'));
    expect(sim.state.traffic.routes).toHaveLength(1);
    const rate = screen.getByLabelText('Flights/hour');
    fireEvent.change(rate, { target: { value: '60' } }); fireEvent.blur(rate);
    expect(sim.state.traffic.routes[0].ratePerHour).toBe(60);
    const now = screen.getByLabelText('Flights/hour');
    fireEvent.change(now, { target: { value: '61' } }); fireEvent.blur(now);
    expect(sim.state.traffic.routes[0].ratePerHour).toBe(60);
    expect(screen.getByLabelText('Flights/hour').value).toBe('60');
    fireEvent.click(screen.getByText('Add closure'));
    expect(sim.state.traffic.routes[0].closed).toEqual([[900, 1800]]);
    fireEvent.change(screen.getByLabelText('Aircraft'), { target: { value: 'boeing747' } });
    expect(sim.currentLaydown().traffic.routes[0]).toMatchObject({ types: ['boeing747'], altitudeM: 10500, altitudeReference: 'msl' });
  });
  it('adds a real preview actor and locks authoring once a wave starts', () => {
    sim.state.started = true; panel();
    const previews = []; sim.on('trafficPreview', d => previews.push(d));
    fireEvent.click($('#airspace-preview'));
    expect(sim.drones).toHaveLength(1); expect(previews).toEqual([sim.drones[0]]);
    expect(sim.drones[0]).toMatchObject({ type: 'dauphin', neutral: true, detected: false });
    act(() => { sim.state.warnedWire = true; game.commands.startWave(); });
    expect($('#airspace-profile').disabled).toBe(true);
    expect($('#airspace-preview').disabled).toBe(true);
  });
  it('shows recorded traffic losses while inspecting replay', () => {
    sim.state.neutralsDown = 4;
    sim.rec.frames.push({ neutralsDown: 1, friendlyDown: 2, birdsDown: 3 });
    game.getReplay = () => ({ active: () => true, frameIndex: () => 0 });
    panel();
    expect($('#airspace-losses').textContent).toContain('1 civilian, 2 friendly');
    expect($('#airspace-losses').textContent).toContain('3. No hostile');
  });
});
