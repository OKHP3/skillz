import type { MoonPhase, MoonPhaseName, AstroSeason, ZodiacSign } from '../types'

// ─── Moon Phase (Julian day math — no external API) ──────────────────────────
// Convention: the calendar day (year, month, day) is read at 12:00 UT. The mean
// synodic month is up to about 14 hours from the true phase in 2026-2032, so a
// New or Full Moon date can be one day off.

// Julian date of 12:00 UT on the calendar day.

function toJulianDate(date: Date): number {
  const y = date.getFullYear()
  const m = date.getMonth() + 1
  const d = date.getDate()
  return (
    367 * y
    - Math.floor(7 * (y + Math.floor((m + 9) / 12)) / 4)
    + Math.floor(275 * m / 9)
    + d + 1721014
  )
}

// Each phase is an eighth of the cycle, centered on its own moment: Full Moon is
// centered on 0.5, not started at it.
const MOON_PHASES: { name: MoonPhaseName; emoji: string }[] = [
  { name: 'New Moon',        emoji: '🌑' },
  { name: 'Waxing Crescent', emoji: '🌒' },
  { name: 'First Quarter',   emoji: '🌓' },
  { name: 'Waxing Gibbous',  emoji: '🌔' },
  { name: 'Full Moon',       emoji: '🌕' },
  { name: 'Waning Gibbous',  emoji: '🌖' },
  { name: 'Last Quarter',    emoji: '🌗' },
  { name: 'Waning Crescent', emoji: '🌘' },
]

const KNOWN_NEW_MOON = 2451550.1  // Jan 6, 2000
const SYNODIC_MONTH  = 29.53058867

export function getMoonPhase(date: Date = new Date()): MoonPhase {
  const jd = toJulianDate(date)
  const raw = ((jd - KNOWN_NEW_MOON) % SYNODIC_MONTH) / SYNODIC_MONTH
  const phase = ((raw % 1) + 1) % 1
  const eighth = Math.floor(phase * 8 + 0.5)
  const current = MOON_PHASES[eighth % 8]
  const illumination = (1 - Math.cos(2 * Math.PI * phase)) / 2
  const daysUntilNext = Math.ceil(((eighth + 0.5) / 8 - phase) * SYNODIC_MONTH)
  return {
    name: current.name,
    emoji: current.emoji,
    illumination,
    daysUntilNext,
  }
}

// The new (even) or full (odd) moon number passed by a Julian date.
function halfMonthNumber(jd: number): number {
  return Math.floor((2 * (jd - KNOWN_NEW_MOON)) / SYNODIC_MONTH)
}

export function getNextLunarEvents(
  count: number = 3,
): { type: 'New Moon' | 'Full Moon'; date: Date; emoji: string }[] {
  const events: { type: 'New Moon' | 'Full Moon'; date: Date; emoji: string }[] = []
  const now = new Date()
  const d = new Date(now)
  while (events.length < count * 2) {
    d.setDate(d.getDate() + 1)
    const noon = toJulianDate(d)
    const passed = halfMonthNumber(noon + 0.5)
    if (passed === halfMonthNumber(noon - 0.5)) continue
    events.push(passed % 2 === 0
      ? { type: 'New Moon',  date: new Date(d), emoji: '🌑' }
      : { type: 'Full Moon', date: new Date(d), emoji: '🌕' })
  }
  return events.slice(0, count * 2)
}

// ─── Astrological Season ──────────────────────────────────────────────────────

const ASTRO_SEASONS: (AstroSeason & { startMD: number; endMD: number })[] = [
  { sign: 'Capricorn',   emoji: '♑', element: 'Earth', dates: 'Dec 22 – Jan 19', startMD: 1222, endMD: 119  },
  { sign: 'Aquarius',    emoji: '♒', element: 'Air',   dates: 'Jan 20 – Feb 18', startMD: 120,  endMD: 218  },
  { sign: 'Pisces',      emoji: '♓', element: 'Water', dates: 'Feb 19 – Mar 20', startMD: 219,  endMD: 320  },
  { sign: 'Aries',       emoji: '♈', element: 'Fire',  dates: 'Mar 21 – Apr 19', startMD: 321,  endMD: 419  },
  { sign: 'Taurus',      emoji: '♉', element: 'Earth', dates: 'Apr 20 – May 20', startMD: 420,  endMD: 520  },
  { sign: 'Gemini',      emoji: '♊', element: 'Air',   dates: 'May 21 – Jun 20', startMD: 521,  endMD: 620  },
  { sign: 'Cancer',      emoji: '♋', element: 'Water', dates: 'Jun 21 – Jul 22', startMD: 621,  endMD: 722  },
  { sign: 'Leo',         emoji: '♌', element: 'Fire',  dates: 'Jul 23 – Aug 22', startMD: 723,  endMD: 822  },
  { sign: 'Virgo',       emoji: '♍', element: 'Earth', dates: 'Aug 23 – Sep 22', startMD: 823,  endMD: 922  },
  { sign: 'Libra',       emoji: '♎', element: 'Air',   dates: 'Sep 23 – Oct 22', startMD: 923,  endMD: 1022 },
  { sign: 'Scorpio',     emoji: '♏', element: 'Water', dates: 'Oct 23 – Nov 21', startMD: 1023, endMD: 1121 },
  { sign: 'Sagittarius', emoji: '♐', element: 'Fire',  dates: 'Nov 22 – Dec 21', startMD: 1122, endMD: 1221 },
]

export function getAstroSeason(date: Date = new Date()): AstroSeason {
  const md = (date.getMonth() + 1) * 100 + date.getDate()
  const found = ASTRO_SEASONS.find(s => {
    if (s.startMD > s.endMD) return md >= s.startMD || md <= s.endMD
    return md >= s.startMD && md <= s.endMD
  })
  return found ?? ASTRO_SEASONS[0]
}

// ─── Mercury Retrograde (hardcoded 2026-2032) ─────────────────────────────────
// Convention: start and end are the UTC dates of the stations in geocentric
//   apparent ecliptic longitude, the measure that defines "retrograde" in
//   published calendars. Stations in right ascension fall up to 2 days away, so
//   do not mix them in.
// Source: computed for 2026-01-01 to 2032-12-31 with PyEphem 4 (VSOP87) from the
//   sign change of the daily motion in longitude; recomputed 2026-12-31.
// Update this array annually, with the same rows in scripts/check-date.cjs, then
//   run scripts/validate-mercury-dates.cjs. The 2029-12-22 entry crosses the year
//   boundary; ISO string comparison handles it.

export const MERCURY_RETROGRADE = [
  { start: '2026-02-26', end: '2026-03-20' },
  { start: '2026-06-29', end: '2026-07-23' },
  { start: '2026-10-24', end: '2026-11-13' },
  { start: '2027-02-09', end: '2027-03-03' },
  { start: '2027-06-10', end: '2027-07-04' },
  { start: '2027-10-07', end: '2027-10-28' },
  { start: '2028-01-24', end: '2028-02-14' },
  { start: '2028-05-21', end: '2028-06-14' },
  { start: '2028-09-19', end: '2028-10-11' },
  { start: '2029-01-07', end: '2029-01-27' },
  { start: '2029-05-01', end: '2029-05-25' },
  { start: '2029-09-02', end: '2029-09-25' },
  { start: '2029-12-22', end: '2030-01-11' },
  { start: '2030-04-13', end: '2030-05-06' },
  { start: '2030-08-16', end: '2030-09-08' },
  { start: '2030-12-06', end: '2030-12-25' },
  { start: '2031-03-26', end: '2031-04-18' },
  { start: '2031-07-29', end: '2031-08-22' },
  { start: '2031-11-19', end: '2031-12-09' },
  { start: '2032-03-07', end: '2032-03-30' },
  { start: '2032-07-10', end: '2032-08-03' },
  { start: '2032-11-02', end: '2032-11-22' },
]

export function getMercuryStatus(
  date: Date = new Date(),
): { retrograde: boolean; endDate: string | null } {
  const iso = date.toISOString().split('T')[0]

  // Warn when the queried date is within 60 days of the last covered date,
  // so callers notice before coverage silently runs out.
  const lastEnd = MERCURY_RETROGRADE[MERCURY_RETROGRADE.length - 1].end
  const msUntilLastEnd = new Date(lastEnd).getTime() - date.getTime()
  const daysUntilLastEnd = msUntilLastEnd / 86_400_000
  if (daysUntilLastEnd >= 0 && daysUntilLastEnd <= 60) {
    console.warn(
      `[getMercuryStatus] Mercury retrograde coverage expires in ` +
      `${Math.round(daysUntilLastEnd)} day(s) (last entry ends ${lastEnd}). ` +
      `Update MERCURY_RETROGRADE with the next year of ephemeris data.`
    )
  }

  const period = MERCURY_RETROGRADE.find(r => iso >= r.start && iso <= r.end)
  return { retrograde: !!period, endDate: period?.end ?? null }
}
