'use strict';

// Expected dates are hard-coded from PyEphem 4 (geocentric, UTC), not from the skill.
process.env.TZ = 'UTC';

const assert = require('node:assert/strict');
const test = require('node:test');

const engine = () => import('../references/celestial.ts');
const noon = (iso) => new Date(iso + 'T12:00:00Z');
const DAY = 86400000;

const NEW_MOONS = [
  '2026-01-18', '2026-02-17', '2026-03-19', '2026-04-17', '2026-05-16', '2026-06-15',
  '2026-07-14', '2026-08-12', '2026-09-11', '2026-10-10', '2026-11-09', '2026-12-09',
  '2027-01-07', '2027-02-06', '2027-03-08', '2027-04-06', '2027-05-06', '2027-06-04',
  '2027-07-04', '2027-08-02', '2027-08-31', '2027-09-30', '2027-10-29', '2027-11-28',
  '2027-12-27',
];
const FULL_MOONS = [
  '2026-01-03', '2026-02-01', '2026-03-03', '2026-04-02', '2026-05-01', '2026-05-31',
  '2026-06-29', '2026-07-29', '2026-08-28', '2026-09-26', '2026-10-26', '2026-11-24',
  '2026-12-24', '2027-01-22', '2027-02-20', '2027-03-22', '2027-04-20', '2027-05-20',
  '2027-06-19', '2027-07-18', '2027-08-17', '2027-09-15', '2027-10-15', '2027-11-14',
  '2027-12-13',
];
// Illuminated fraction at 12:00 UTC.
const ILLUMINATION = [
  ['2026-01-10', 0.517],
  ['2026-04-25', 0.651],
  ['2026-08-20', 0.538],
  ['2026-11-05', 0.144],
  ['2027-02-14', 0.520],
  ['2027-09-08', 0.572],
];

test('names every real new and full moon day of 2026 and 2027', async () => {
  const { getMoonPhase } = await engine();
  for (const [name, dates] of [['New Moon', NEW_MOONS], ['Full Moon', FULL_MOONS]]) {
    for (const date of dates) assert.equal(getMoonPhase(noon(date)).name, name, date);
  }
});

test('illumination follows the real lit fraction', async () => {
  const { getMoonPhase } = await engine();
  for (const [date, expected] of ILLUMINATION) {
    const { illumination } = getMoonPhase(noon(date));
    assert.ok(Math.abs(illumination - expected) < 0.09, `${date}: ${illumination} vs ${expected}`);
  }
});

test('daysUntilNext reaches the day the phase name changes', async () => {
  const { getMoonPhase } = await engine();
  for (let i = 0; i < 60; i++) {
    const date = new Date(noon('2026-08-01').getTime() + i * DAY);
    const { name, daysUntilNext } = getMoonPhase(date);
    const at = (days) => getMoonPhase(new Date(date.getTime() + days * DAY)).name;
    assert.equal(at(daysUntilNext - 1), name);
    assert.notEqual(at(daysUntilNext), name);
  }
});

test('upcoming lunar events fall within a day of the real ones', async (t) => {
  const { getNextLunarEvents } = await engine();
  t.mock.timers.enable({ apis: ['Date'], now: noon('2026-01-01') });
  const real = [
    ...NEW_MOONS.map((date) => ({ type: 'New Moon', date })),
    ...FULL_MOONS.map((date) => ({ type: 'Full Moon', date })),
  ].sort((a, b) => (a.date < b.date ? -1 : 1));
  const events = getNextLunarEvents(24);
  assert.equal(events.length, 48);
  events.forEach((event, i) => {
    assert.equal(event.type, real[i].type);
    const off = Math.abs(event.date - noon(real[i].date)) / DAY;
    assert.ok(off <= 1, `${event.type} ${event.date.toISOString()} vs ${real[i].date}`);
  });
});
