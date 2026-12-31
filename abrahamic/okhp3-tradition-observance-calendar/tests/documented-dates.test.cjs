'use strict';

// Run: node --test tests/documented-dates.test.cjs
// Expected dates were computed with pyluach (Hebrew calendar) and hijridate
// (Umm al-Qura calendar). They are daytime civil dates.

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { test } = require('node:test');

const root = path.resolve(__dirname, '..');
const read = (file) => fs.readFileSync(path.join(root, file), 'utf8').replace(/\r\n/g, '\n');
const skill = read('SKILL.md');
const api = read('references/api-reference.md');
const ics = read('references/ics-spec.md');

test('the validation table lists the correct High Holy Days for 2026', () => {
  assert.match(skill, /\| Rosh Hashanah \| 2026 \| September 12.13 \|/);
  assert.match(skill, /\| Yom Kippur \| 2026 \| September 21 \|/);
});

test('Hebcal samples date 1 Tishrei 5787 correctly', () => {
  for (const text of [skill, api]) {
    const sample = text.match(/"date": "([^"]+)",\n\s*"hdate": "1 Tishrei 5787"/);
    assert.equal(sample?.[1], '2026-09-12');
  }
});

test('AlAdhan samples pair the first day of Ramadan 1447 with its civil date', () => {
  for (const text of [skill, api]) {
    const sample = text.match(/"gregorian": \{\n\s*"date": "([^"]+)"[\s\S]*?"month": \{([^}]*)\},\n\s*"day": "(\d+)"[\s\S]*?"hijri": \{\n\s*"date": "([^"]+)"/);
    assert.deepEqual([sample?.[1], sample?.[3], sample?.[4]], ['18-02-2026', '18', '01-09-1447']);
    assert.match(sample[2], /"en": "February"/);
  }
});

test('the iCalendar sample spans both days with an exclusive end', () => {
  assert.match(ics, /DTSTART;VALUE=DATE:20260912\nDTEND;VALUE=DATE:20260914\n/);
});
