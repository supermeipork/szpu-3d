const icons = {
  stacked:
    'M3 3h18v7H3zM3 14h18v7H3zM6 8l2-2 2 2 2-1 2 1m-8 11 2-2 2 2 2-1 2 1',
  compare: 'M9 4H3v16h6M15 4h6v16h-6M12 2v20M5 17l4-6m6 2 4 4',
  split: 'M9 7l-5 5 5 5M15 7l5 5-5 5',
  model: 'M12 2 3 7v10l9 5 9-5V7l-9-5ZM3 7l9 5 9-5M12 12v10M7.6 4.6l9 5',
  camera:
    'M4 6.5h3.2L9 3.8h6l1.8 2.7H20a2 2 0 0 1 2 2v9.7a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V8.5a2 2 0 0 1 2-2ZM16 13a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z',
  path: 'M6 19h11a3.5 3.5 0 1 0 0-7H7a3.5 3.5 0 1 1 0-7h7M18 2.6a2.4 2.4 0 1 1-.01 4.8A2.4 2.4 0 0 1 18 2.6ZM4 16.8a2.2 2.2 0 1 1-.01 4.4A2.2 2.2 0 0 1 4 16.8Z',
  northeast: 'M5 19 19 5 M7 5h12v12',
  plan: 'M3 5.7 9 3l6 2.7L21 3v15.3L15 21l-6-2.7L3 21ZM9 3v15.3M15 5.7V21',
  walk: 'M14 3.5a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0ZM5 13l2-4 5-2 3 4 4 1M12 7l-2 7 5 3 1 5M10 14l-1 4-4 4',
  down: 'M6 9l6 6 6-6',
  right: 'M9 5l7 7-7 7',
  external:
    'M10 4H5a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h13a2 2 0 0 0 2-2v-5M14 3h7v7M21 3 10 14',
  left: 'M15 5l-7 7 7 7',
  plus: 'M5 12h14M12 5v14',
  minus: 'M5 12h14',
  close: 'M5 5l14 14M5 19L19 5',
  full: 'M9 4H4v5M15 4h5v5M4 15v5h5M20 15v5h-5',
  shrink: 'M4 9h5V4M20 9h-5V4M9 20v-5H4M15 20v-5h5',
  info: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM12 11v6M12 7.2v.25',
  pin: 'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0ZM15 10a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z',
  sun: 'M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0ZM12 1.4v2.25M12 20.35v2.25M1.4 12h2.25M20.35 12h2.25M4.6 4.6l1.6 1.6M17.8 17.8l1.6 1.6M4.6 19.4l1.6-1.6M17.8 6.2l1.6-1.6',
  sunset:
    'M6 16a6 6 0 0 1 12 0M2 16h20M5 20h14M12 2v4m-8 1 2 2m14-2-2 2M2 12l1 .3M22 12l-1 .3',
  moon: 'M20.9 14.5A9.4 9.4 0 0 1 9.5 3.1 9.4 9.4 0 1 0 20.9 14.5Z',
  label:
    'M4 5h16a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1h-5l-3 4-3-4H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1ZM7 11h10',
  off: 'M3 3l18 18M3 7v10h6l3 4 2.6-3.6M9 5h12v11M7 11h4',
  home: 'M3 10l9-7 9 7v10H3ZM9 20v-7h6v7',
  route: 'M4 5l10 7L4 19zM14 5l7 7-7 7',
  play: 'M7 4.5a1 1 0 0 1 1.53-.85l11.17 7.5a1 1 0 0 1 0 1.7L8.53 20.35A1 1 0 0 1 7 19.5Z',
  pause: 'M6 4h4v16H6ZM14 4h4v16h-4Z',
  check: 'M4.5 12.5l5 5L20 6.7',
  share:
    'M9 11l6-4m-6 6 6 4M9 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0ZM21 5a3 3 0 1 1-6 0 3 3 0 1 1 6 0ZM21 19a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z',
  cube: 'M12 2l9 5v10l-9 5-9-5V7Zm0 20V12m-9-5 9 5 9-5',
  map: 'M2 6l6-3 8 3 6-3v15l-6 3-8-3-6 3ZM8 3v15m8-12v15',
  rotate: 'M4 14a8.5 8.5 0 1 0 2-8.4L3 9m0-6v6h6',
  sphere:
    'M4 17.6A10 10 0 1 1 19.64 18.4M7.5 20.7a10 10 0 0 0 9.1-.14M2.3 10.7c.3 4 18.9 4 19.4 0M12 2c-5.2 3-5.2 12.1-2.8 15.1M12 2c5.2 3 5.2 12.1 2.8 15.1',
  eye: 'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12ZM15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z',
}
export function icon(name) {
  return (
    '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="' +
    (['play', 'pause'].includes(name) ? 'currentColor' : 'none') +
    '" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="' +
    icons[name] +
    '"/></svg>'
  )
}
