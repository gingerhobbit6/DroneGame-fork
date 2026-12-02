// @vitest-environment jsdom
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { act, cleanup, renderHook } from '@testing-library/react';
import { placeBeside, useBeside } from '../src/ui/beside.js';

let pane;

beforeEach(() => {
  document.body.innerHTML = '<nav id="controls"></nav><section></section>';
  vi.stubGlobal('innerHeight', 800);
  vi.stubGlobal('innerWidth', 1280);
  vi.stubGlobal('matchMedia', () => ({ matches: false }));
  vi.spyOn(document.getElementById('controls'), 'getBoundingClientRect')
    .mockReturnValue({ left: 300, right: 500, top: 600 });
  pane = document.querySelector('section');
  Object.defineProperty(pane, 'offsetWidth', { value: 200 });
});

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
  document.body.replaceChildren();
});

it('lifts a desktop popup just enough to show all its content', () => {
  Object.defineProperty(pane, 'scrollHeight', { value: 300 });
  placeBeside(pane, 'controls');
  expect(pane.style.top).toBe('488px');
  expect(pane.style.left).toBe('510px');
  expect(pane.style.maxHeight).toBe('300px');
});

it('caps an oversized popup to the viewport with a margin at both ends', () => {
  Object.defineProperty(pane, 'scrollHeight', { value: 1500 });
  placeBeside(pane, 'controls');
  expect(pane.style.top).toBe('12px');
  expect(pane.style.maxHeight).toBe('776px');
});

it('clears desktop inline positioning after switching to the compact layout', () => {
  placeBeside(pane, 'controls');
  expect(pane.style.top).toBe('600px');
  vi.stubGlobal('matchMedia', () => ({ matches: true }));
  placeBeside(pane, 'controls');
  for (const key of ['left', 'right', 'top', 'bottom', 'maxHeight']) expect(pane.style[key]).toBe('');
});

it('keeps a stretched pane aligned with the anchor and preserves its bottom edge', () => {
  pane.style.bottom = '16px';
  Object.defineProperty(pane, 'scrollHeight', { value: 900 });
  placeBeside(pane, 'controls', 'left', { stretch: true });
  expect(pane.style.top).toBe('600px');
  expect(pane.style.left).toBe('90px');
  expect(pane.style.bottom).toBe('16px');
  expect(pane.style.maxHeight).toBe('');
});

it('repositions an open pane when the viewport switches between desktop and compact layouts', () => {
  pane.id = 'weather';
  renderHook(() => useBeside('weather', 'controls', 'right', []));
  expect(pane.style.left).toBe('510px');
  act(() => {
    vi.stubGlobal('matchMedia', () => ({ matches: true }));
    window.dispatchEvent(new Event('resize'));
  });
  expect(pane.style.left).toBe('');
  act(() => {
    vi.stubGlobal('matchMedia', () => ({ matches: false }));
    window.dispatchEvent(new Event('resize'));
  });
  expect(pane.style.left).toBe('510px');
});
