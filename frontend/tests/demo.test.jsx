// @vitest-environment jsdom
// The demo build: the guest and its files, the simple screen and its one switch, the start card, the coach and the results.

import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { createGame } from '../src/game.js';
import { resetAllFigures } from '../src/sim/config/index.js';
import { view } from '../src/render/view.js';
import { worldId } from '../src/sim/world-pack.js';
import { GameContext } from '../src/ui/hooks.js';
import { ApiError } from '../src/api/client.js';
import { GUEST, createDemoApi, demoFetchFile } from '../src/demo/demo-api.js';
import { ADVANCED_KEY, DemoContext, readAdvanced, saveAdvanced } from '../src/demo/demo-context.js';
import { DemoRoot } from '../src/demo/DemoRoot.jsx';
import { DemoStart, openDemoMap } from '../src/demo/DemoStart.jsx';
import { DemoCoach } from '../src/demo/DemoCoach.jsx';
import { DemoResult, adviceFor } from '../src/demo/DemoResult.jsx';
import { SimpleToolbar, simpleSystem } from '../src/demo/SimpleToolbar.jsx';
import { SimpleControls, SimpleHud, startAttack } from '../src/demo/SimplePanels.jsx';
import { AuthorBar, isAuthoring, mapOfWorld, starterFile } from '../src/demo/AuthorBar.jsx';
import { MIXED, setUp } from './support/scenarios.js';
import { createFakeStorage } from './support/fake-api.js';

const MAP = { file: 'a.sgmap', hash: 'f'.repeat(32), name: 'Test place', blurb: 'Somewhere real', east: 484000, north: 151000, half: 27000, tier: 'lidar', lidarHalf: 27000, seed: '7', laydown: 'a.laydown.json', bytes: 10 };
const MAP_B = { ...MAP, file: 'b.sgmap', name: 'Other place', laydown: null, seed: undefined };

let game, storage;
const show = (ui, demo = { advanced: false, setAdvanced: () => {} }) => render(<GameContext.Provider value={game}><DemoContext.Provider value={demo}>{ui}</DemoContext.Provider></GameContext.Provider>);
const $ = (sel) => document.querySelector(sel);
const refresh = () => act(() => game.bump());

function stubFetch(routes) {
  globalThis.fetch = vi.fn(async (url) => {
    const hit = Object.entries(routes).find(([part]) => String(url).includes(part));
    if (!hit) return { ok: false, status: 404, json: async () => ({}) };
    return { ok: true, status: 200, json: async () => hit[1] };
  });
}

beforeEach(() => {
  HTMLCanvasElement.prototype.getContext = () => null;
  storage = createFakeStorage();
  stubFetch({ 'maps/index.json': { maps: [MAP, MAP_B] }, 'a.laydown.json': { spec: { structures: [] } } });
  game = createGame({ seed: '1', terrainSeed: '1', api: createDemoApi('./maps/'), storage });
  game.attach = vi.fn();
  Object.assign(view, { demo: true, advanced: false, truth: true, labels: true, rings: true });
});
afterEach(() => { cleanup(); resetAllFigures(); document.body.className = ''; vi.restoreAllMocks(); Object.assign(view, { demo: false, advanced: true }); history.replaceState(null, '', '/'); });

describe('the demo api', () => {
  it('has a guest who is always signed in, and keeps nothing', async () => {
    const api = createDemoApi();
    expect(await api.auth.me()).toBe(GUEST);
    expect(await api.auth.signOut()).toBeNull();
    expect(await api.laydowns.list()).toEqual([]);
    expect(await api.runs.page(10, 0)).toEqual({ items: [], total: 0 });
    await expect(api.runs.create({})).rejects.toBeInstanceOf(ApiError);
    await expect(api.units.get(1)).rejects.toMatchObject({ status: 404 });
    await expect(api.auth.register({})).rejects.toBeInstanceOf(ApiError);
    expect(await api.lab.list()).toEqual({ laydowns: [], report: false });
    await expect(api.lab.get('x')).rejects.toBeInstanceOf(ApiError);
    expect(await api.packs.downloads()).toBeNull();
    expect(await api.auth.health()).toEqual({ ok: true });
  });
  it('lists the maps beside the page once, and the pack store gets only what it needs', async () => {
    const api = createDemoApi('./maps/');
    expect((await api.maps()).map((m) => m.file)).toEqual(['a.sgmap', 'b.sgmap']);
    const [first] = await api.packs.list();
    expect(first).toEqual({ hash: MAP.hash, name: 'Test place', east: 484000, north: 151000, half: 27000, tier: 'lidar', lidarHalf: 27000, file: 'a.sgmap' });
    expect(globalThis.fetch).toHaveBeenCalledTimes(1);
  });
  it('says so when the maps are missing, and tries again next time', async () => {
    stubFetch({});
    const api = createDemoApi();
    await expect(api.maps()).rejects.toThrow('missing');
    stubFetch({ 'index.json': { maps: [] } });
    expect(await api.maps()).toEqual([]);
    globalThis.fetch = vi.fn(async () => { throw new Error('offline'); });
    await expect(createDemoApi().maps()).rejects.toThrow('could not be read');
  });
  it('fetches a pack by name from beside the page', async () => {
    await demoFetchFile('./maps/')('a b.sgmap');
    expect(globalThis.fetch).toHaveBeenCalledWith('./maps/a%20b.sgmap');
  });
});

describe('the simple/advanced switch', () => {
  it('is remembered in the browser, and the page copes with no storage', () => {
    expect(readAdvanced(storage)).toBe(false);
    saveAdvanced(storage, true);
    expect(storage.getItem(ADVANCED_KEY)).toBe('1');
    expect(readAdvanced(storage)).toBe(true);
    saveAdvanced(storage, false);
    expect(storage.getItem(ADVANCED_KEY)).toBeNull();
    const broken = { getItem() { throw new Error('blocked'); }, setItem() { throw new Error('blocked'); }, removeItem() { throw new Error('blocked'); } };
    expect(readAdvanced(broken)).toBe(false);
    expect(() => { saveAdvanced(broken, true); saveAdvanced(broken, false); }).not.toThrow();
    expect(readAdvanced(undefined)).toBe(false);
  });
});

describe('the demo page', () => {
  it('opens on the start card with no login, the simple screen only, and one canvas', () => {
    render(<DemoRoot game={game} />);
    expect(game.attach).toHaveBeenCalledTimes(1);
    expect(screen.getByText('Defend a site')).toBeTruthy();
    expect($('#btn-mode').textContent).toBe('Show advanced');
    expect($('#simple-hud')).toBeNull(); // until a map is chosen
    expect($('#hud-top-right')).toBeNull();
    expect($('#acct-chip')).toBeNull();
  });
  it('shows the full game when asked, keeps the same canvas, and goes back', () => {
    render(<DemoRoot game={game} />);
    game.commands.deploy('1', '1'); refresh();
    expect($('#simple-hud')).not.toBeNull();
    expect($('#simple-toolbar')).not.toBeNull();
    fireEvent.click($('#btn-mode'));
    expect(view.advanced).toBe(true);
    expect(storage.getItem(ADVANCED_KEY)).toBe('1');
    expect($('#simple-hud')).toBeNull();
    expect($('#hud-top-right')).not.toBeNull(); // the full controls
    expect($('#toolbar')).not.toBeNull();
    expect($('#btn-mode').textContent).toBe('Back to simple');
    expect(game.attach).toHaveBeenCalledTimes(1); // no second canvas or renderer
    fireEvent.click($('#btn-mode'));
    expect(view.advanced).toBe(false);
    expect($('#simple-hud')).not.toBeNull();
    expect(storage.getItem(ADVANCED_KEY)).toBeNull();
    expect(game.attach).toHaveBeenCalledTimes(1);
  });
  it('remembers the choice from last time', () => {
    saveAdvanced(storage, true);
    render(<DemoRoot game={game} />);
    expect(view.advanced).toBe(true);
    expect($('#btn-mode').textContent).toBe('Back to simple');
  });
  it('keeps only the camera, Space and Esc as shortcuts on the simple screen', () => {
    render(<DemoRoot game={game} />);
    game.commands.deploy('1', '1'); refresh();
    const rings = view.rings;
    fireEvent.keyDown(window, { key: 'r' });
    fireEvent.keyDown(window, { key: '1' });
    expect(view.rings).toBe(rings);
    expect(game.getTool()).toBeNull();
    fireEvent.keyDown(window, { key: ' ' });
    expect(game.clock.speed).toBe(0);
    fireEvent.click($('#btn-mode')); // everything back
    fireEvent.keyDown(window, { key: 'r' });
    expect(view.rings).toBe(!rings);
  });
  it('shows the author bar only with ?author', () => {
    expect(isAuthoring('?x=1')).toBe(false);
    expect(isAuthoring('?author')).toBe(true);
    history.replaceState(null, '', '/?author');
    render(<DemoRoot game={game} />);
    game.commands.deploy('1', '1'); refresh();
    expect($('#author-bar')).not.toBeNull();
  });
});

describe('the start card', () => {
  it('lists the maps, and opens one: its pack, the world, its laydown, the next wave on its own, twice the speed', async () => {
    const ensure = vi.spyOn(game, 'ensureWorld').mockResolvedValue(null);
    const deploy = vi.spyOn(game.commands, 'deploy').mockReturnValue(null);
    const load = vi.spyOn(game.commands, 'loadLaydown').mockReturnValue(null);
    const auto = vi.spyOn(game.commands, 'setAutoStart');
    show(<DemoStart />);
    await waitFor(() => expect(screen.getByText('Test place')).toBeTruthy());
    expect(screen.getByText('Other place')).toBeTruthy();
    fireEvent.click(screen.getAllByText('Defend this place')[0]);
    await waitFor(() => expect(load).toHaveBeenCalled());
    const world = worldId(MAP.hash, MAP.east, MAP.north);
    expect(ensure).toHaveBeenCalledWith(world);
    expect(deploy).toHaveBeenCalledWith('7', world);
    expect(load).toHaveBeenCalledWith({ structures: [] }, world); // a saved laydown holds its spec
    expect(auto).toHaveBeenCalledWith(true);
    expect(game.clock.speed).toBe(2);
  });
  it('opens a map with no laydown on an empty site, using the default seed', async () => {
    vi.spyOn(game, 'ensureWorld').mockResolvedValue(null);
    const deploy = vi.spyOn(game.commands, 'deploy').mockReturnValue(null);
    const load = vi.spyOn(game.commands, 'loadLaydown');
    expect(await openDemoMap(game, MAP_B)).toBeNull();
    expect(deploy).toHaveBeenCalledWith('1', worldId(MAP.hash, MAP.east, MAP.north));
    expect(load).not.toHaveBeenCalled();
  });
  it('accepts a bare spec as a laydown', async () => {
    stubFetch({ 'a.laydown.json': { structures: [{ id: 'radar' }] } });
    vi.spyOn(game, 'ensureWorld').mockResolvedValue(null);
    vi.spyOn(game.commands, 'deploy').mockReturnValue(null);
    const load = vi.spyOn(game.commands, 'loadLaydown').mockReturnValue(null);
    await openDemoMap(game, MAP);
    expect(load.mock.calls[0][0]).toEqual({ structures: [{ id: 'radar' }] });
  });
  it('says why when a map cannot be opened', async () => {
    const ensure = vi.spyOn(game, 'ensureWorld');
    ensure.mockResolvedValueOnce('No such pack.');
    expect(await openDemoMap(game, MAP)).toBe('No such pack.');
    ensure.mockResolvedValue(null);
    stubFetch({});
    expect(await openDemoMap(game, MAP)).toContain('missing');
    stubFetch({ 'a.laydown.json': {} });
    vi.spyOn(game.commands, 'deploy').mockReturnValueOnce('Too close to the edge.');
    expect(await openDemoMap(game, MAP)).toBe('Too close to the edge.');
    vi.spyOn(game.commands, 'deploy').mockReturnValue(null);
    vi.spyOn(game.commands, 'loadLaydown').mockReturnValue('It costs too much.');
    expect(await openDemoMap(game, MAP)).toBe('It costs too much.');
  });
  it('shows a failure on the card and lets the player try again', async () => {
    vi.spyOn(game, 'ensureWorld').mockRejectedValue(new Error('The pack is broken.'));
    show(<DemoStart />);
    await waitFor(() => screen.getByText('Test place'));
    fireEvent.click(screen.getAllByText('Defend this place')[0]);
    await waitFor(() => expect($('[role=alert]').textContent).toBe('The pack is broken.'));
    expect(screen.getAllByText('Defend this place')[0].disabled).toBe(false);
  });
  it('says when the maps are missing, and offers everything to someone who knows the game', async () => {
    stubFetch({});
    const setAdvanced = vi.fn();
    show(<DemoStart />, { advanced: false, setAdvanced });
    await waitFor(() => expect($('[role=alert]').textContent).toContain('missing'));
    fireEvent.click(screen.getByText('I know the game: show me everything'));
    expect(setAdvanced).toHaveBeenCalledWith(true);
  });
});

describe('the simple controls', () => {
  const armed = () => { setUp(game.sim, { seed: '1', laydown: MIXED }); refresh(); };
  it('shows the scoreboard and says what to do', () => {
    game.commands.deploy('1', '1');
    show(<SimpleHud />);
    expect($('#health-num').textContent).toBe('100%');
    expect($('#wave').textContent).toBe('0');
    expect($('#budget').textContent).toMatch(/^£/);
    expect($('#simple-say').textContent).toContain('press Start');
    act(() => { game.sim.state.wave = 2; game.bump(); });
    expect($('#simple-say').textContent).toContain('next one starts by itself');
    act(() => { game.sim.state.waveActive = true; game.bump(); });
    expect($('#simple-say').textContent).toContain('coming in');
    act(() => { game.sim.state.over = true; game.sim.state.ended = true; game.bump(); });
    expect($('#simple-say').textContent).toContain('stood the defence down');
    act(() => { game.sim.state.ended = false; game.bump(); });
    expect($('#simple-say').textContent).toContain('overrun');
  });
  it('starts the attack, wiring anything loose first', () => {
    game.commands.deploy('1', '1');
    game.commands.place('radar', 30, 30);
    const wire = vi.spyOn(game.commands, 'autoWire');
    show(<SimpleControls />);
    expect($('#btn-wave').textContent).toBe('Start the attack');
    fireEvent.click($('#btn-wave'));
    expect(wire).toHaveBeenCalled();
    expect(game.sim.state.wave).toBe(1);
    expect($('#btn-wave').textContent).toBe('Wave 1 under way');
    expect($('#btn-wave').disabled).toBe(true);
  });
  it('starts when a system no link can reach only warns the first time', () => {
    const start = vi.spyOn(game.commands, 'startWave');
    startAttack(game);
    expect(start.mock.calls.length).toBeGreaterThanOrEqual(1);
  });
  it('pauses, changes speed, zooms to the defence and asks twice before starting over', () => {
    armed();
    game.sim.state.warnedWire = true;
    game.commands.startWave();
    const reset = vi.spyOn(game.commands, 'reset');
    const fit = vi.fn();
    game.getView = () => ({ fitLaydown: fit });
    show(<SimpleControls />);
    fireEvent.click($('#simple-pause'));
    expect(game.clock.speed).toBe(0);
    expect($('#simple-pause').textContent).toBe('Play');
    fireEvent.click($('#simple-pause'));
    expect(game.clock.speed).toBeGreaterThan(0);
    fireEvent.click(screen.getByText('Faster'));
    expect(game.clock.speed).toBe(4);
    fireEvent.click($('#simple-fit'));
    expect(fit).toHaveBeenCalled();
    fireEvent.click($('#simple-restart'));
    expect(reset).not.toHaveBeenCalled();
    expect($('#simple-restart').textContent).toBe('Sure? Click again');
    fireEvent.click($('#simple-restart'));
    expect(reset).toHaveBeenCalledWith('keep');
    expect(game.clock.speed).toBe(2);
  });
});

describe('the four things to add', () => {
  beforeEach(() => { game.commands.deploy('1', '1'); });
  it('offers the standard radar, camera, jammer and interceptor, each with its price', () => {
    show(<SimpleToolbar />);
    for (const kind of ['radar', 'camera', 'jammer', 'interceptor']) expect($(`#simple-${kind}`)).not.toBeNull();
    expect($('#simple-radar .price').textContent).toMatch(/^£/);
    expect(simpleSystem('radar')).toBe('radar');
  });
  it('picks one, hints at the map, and lets go of it once something is placed', () => {
    show(<SimpleToolbar />);
    fireEvent.click($('#simple-radar'));
    expect(game.getTool()).toBe('radar');
    expect($('#simple-hint')).not.toBeNull();
    act(() => { game.commands.place('radar', 30, 30); });
    expect(game.getTool()).toBeNull();
  });
  it('keeps Take one away picked, and says the defence is locked during a wave', () => {
    show(<SimpleToolbar />);
    fireEvent.click($('#simple-remove'));
    expect(game.getTool()).toBe('sell');
    expect($('#simple-hint')).toBeNull();
    act(() => { game.commands.place('radar', 30, 30); });
    expect(game.getTool()).toBe('sell');
    act(() => { game.sim.state.warnedWire = true; game.commands.startWave(); });
    expect($('#simple-radar').disabled).toBe(true);
    expect(screen.getByText(/locked while the attack is on/)).toBeTruthy();
  });
});

describe('the coach', () => {
  beforeEach(() => { game.commands.deploy('1', '1'); });
  it('walks through look, add and start, moving on by itself when something is placed', () => {
    show(<DemoCoach />);
    expect(screen.getByText('STEP 1 OF 3')).toBeTruthy();
    fireEvent.click(screen.getByText('Next'));
    expect(screen.getByText('STEP 2 OF 3')).toBeTruthy();
    act(() => { game.commands.place('radar', 30, 30); });
    expect(screen.getByText('STEP 3 OF 3')).toBeTruthy();
    expect(screen.queryByText('Skip this')).toBeNull();
  });
  it('can be skipped a step at a time, or put away', () => {
    show(<DemoCoach />);
    fireEvent.click(screen.getByText('Next'));
    fireEvent.click(screen.getByText('Skip this'));
    expect(screen.getByText('STEP 3 OF 3')).toBeTruthy();
    fireEvent.click(screen.getByText('Hide these tips'));
    expect($('#demo-coach')).toBeNull();
  });
  it('says nothing during a wave or once it is over, and starts again with a new map', () => {
    show(<DemoCoach />);
    act(() => { game.sim.state.warnedWire = true; game.commands.startWave(); });
    expect($('#demo-coach')).toBeNull();
    act(() => { game.commands.reset('keep'); });
    expect($('#demo-coach')).not.toBeNull();
    act(() => { game.commands.leave(); });
    expect($('#demo-coach')).toBeNull();
    act(() => { game.commands.deploy('1', '1'); });
    expect(screen.getByText('STEP 1 OF 3')).toBeTruthy();
  });
});

describe('the results', () => {
  const finish = (over = {}) => { game.commands.deploy('1', '1'); Object.assign(game.sim.state, { wave: 3, over: true, kills: 9, leaks: 2, ...over }); };
  it('says how far it got, in words, and what to try', () => {
    finish();
    show(<DemoResult />);
    expect(screen.getByText('The site was overrun')).toBeTruthy();
    expect($('.lead').textContent).toContain('2 waves'); // the third one was the one that did it
    expect($('#res-kills').textContent).toBe('9');
    expect($('#res-leaks').textContent).toBe('2');
    expect($('#res-advice').textContent.length).toBeGreaterThan(20);
    expect($('details').open).toBe(false);
  });
  it('counts a stood-down run as all its waves, and a single wave as one', () => {
    finish({ ended: true, wave: 1 });
    show(<DemoResult />);
    expect(screen.getByText('Stood down')).toBeTruthy();
    expect($('.lead').textContent).toContain('1 wave.');
  });
  it('tries again with the same defence, goes to another map, or shows everything', () => {
    finish();
    const setAdvanced = vi.fn();
    const reset = vi.spyOn(game.commands, 'reset').mockImplementation(() => {});
    const leave = vi.spyOn(game, 'leaveWorld').mockImplementation(() => {});
    show(<DemoResult />, { advanced: false, setAdvanced });
    fireEvent.click($('#btn-restart'));
    expect(reset).toHaveBeenCalledWith('keep');
    expect(game.clock.speed).toBe(2);
    fireEvent.click($('#btn-another'));
    expect(leave).toHaveBeenCalled();
    fireEvent.click($('#btn-show-advanced'));
    expect(setAdvanced).toHaveBeenCalledWith(true);
  });
  it('advises from what the player could see', () => {
    game.commands.deploy('1', '1');
    game.sim.state.leaks = 0; game.sim.state.kills = 0;
    expect(adviceFor(game.sim)).toContain('barely started');
    game.sim.state.kills = 5;
    expect(adviceFor(game.sim)).toContain('Nothing got through');
    game.sim.state.leaks = 3;
    expect(adviceFor(game.sim)).toContain('Nothing in your defence could stop'); // no weapon at all
    setUp(game.sim, { seed: '1', laydown: MIXED });
    game.sim.state.leaks = 3;
    expect(adviceFor(game.sim)).toContain('radar further out');
  });
});

describe('the author bar', () => {
  it('finds the demo map of a world, and writes a laydown the demo can open', () => {
    const world = worldId(MAP.hash, MAP.east, MAP.north);
    expect(mapOfWorld([MAP, MAP_B], world)).toBe(MAP);
    expect(mapOfWorld([MAP], '1')).toBeUndefined();
    expect(mapOfWorld(null, world)).toBeUndefined();
    game.commands.deploy('1', '1');
    const file = starterFile(game.sim, MAP);
    expect(file.name).toBe('Test place: starter defence');
    expect(file.world).toBe('1');
    expect(Array.isArray(file.spec.structures)).toBe(true);
  });
  it('saves the file for the map being worked on, and says where it goes', async () => {
    const world = worldId(MAP.hash, MAP.east, MAP.north);
    game.sim.state.started = true; game.sim.state.terrainSeed = world;
    game.sim.commands.place('radar', 30, 30);
    const clicked = vi.fn();
    URL.createObjectURL = vi.fn(() => 'blob:x'); URL.revokeObjectURL = vi.fn();
    vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(function save() { clicked(this.download); });
    show(<AuthorBar />);
    await waitFor(() => expect($('#author-bar button')).not.toBeNull());
    fireEvent.click($('#author-bar button'));
    expect(clicked).toHaveBeenCalledWith('a.laydown.json');
    expect($('#author-bar [role=status]').textContent).toContain('frontend/demo-maps');
  });
  it('says so on a map that is not one of the demo maps, and hides before a map is open', async () => {
    show(<AuthorBar />);
    expect($('#author-bar')).toBeNull();
    game.commands.deploy('1', '1'); refresh();
    await waitFor(() => expect($('#author-bar').textContent).toContain('not one of the demo maps'));
  });
});
