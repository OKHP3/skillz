import { spawn, execFileSync } from 'node:child_process';
import { setTimeout as delay } from 'node:timers/promises';
import { chromium } from 'playwright';

const port = Number(process.env.FORGE_BROWSER_PORT || 5173);
const baseUrl = `http://127.0.0.1:${port}`;
const forgeDir = new URL('..', import.meta.url).pathname;

function chromiumExecutable() {
  if (process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH) return process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH;
  for (const name of ['chromium', 'chromium-browser', 'google-chrome']) {
    try { return execFileSync('which', [name], { encoding: 'utf8' }).trim(); } catch {}
  }
  throw new Error('Chromium is required. Set PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH or install Chromium.');
}

async function waitForServer() {
  for (let attempt = 0; attempt < 60; attempt += 1) {
    try { if ((await fetch(`${baseUrl}/data/catalog.json`)).ok) return; } catch {}
    await delay(100);
  }
  throw new Error('Timed out waiting for the Forge test server.');
}

function route(skill) {
  return `${baseUrl}/#/skills/${encodeURIComponent(skill.family)}/${encodeURIComponent(skill.name)}`;
}

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

async function text(page, selector) {
  return (await page.locator(selector).innerText()).trim();
}

async function expectNoHorizontalOverflow(page, label) {
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  assert(overflow <= 1, `${label} has horizontal overflow (${overflow}px).`);
}

async function expectVisibleWithinViewport(locator, label) {
  assert(await locator.count() > 0, `${label} is missing.`);
  for (let index = 0; index < await locator.count(); index += 1) {
    const item = locator.nth(index);
    assert(await item.isVisible(), `${label} is not visible.`);
    await item.scrollIntoViewIfNeeded();
    const bounds = await item.boundingBox();
    const viewport = await item.page().evaluate(() => ({ width: window.innerWidth, height: window.innerHeight }));
    assert(bounds && bounds.x >= 0 && bounds.x + bounds.width <= viewport.width
      && bounds.y >= 0 && bounds.y + bounds.height <= viewport.height,
      `${label} is clipped outside the viewport.`);
  }
}

async function expectReflowedWithinViewport(locator, label) {
  assert(await locator.count() > 0, `${label} is missing.`);
  for (let index = 0; index < await locator.count(); index += 1) {
    const item = locator.nth(index);
    await item.scrollIntoViewIfNeeded();
    const layout = await item.evaluate(element => {
      const rect = element.getBoundingClientRect();
      return {
        visible: rect.width > 0 && rect.height > 0,
        withinHorizontalViewport: rect.left >= 0 && rect.right <= window.innerWidth,
        hasHorizontalOverflow: element.scrollWidth > element.clientWidth + 1,
        scrollWidth: element.scrollWidth,
        clientWidth: element.clientWidth,
        overflowingDescendants: [...element.querySelectorAll('*')]
          .filter(child => child.scrollWidth > child.clientWidth + 1)
          .slice(0, 8)
          .map(child => `${child.tagName.toLowerCase()}.${String(child.className || '').trim().replaceAll(' ', '.')}:${child.scrollWidth}/${child.clientWidth}`),
      };
    });
    assert(layout.visible, `${label} is not visible.`);
    assert(layout.withinHorizontalViewport, `${label} is clipped outside the viewport.`);
    assert(!layout.hasHorizontalOverflow,
      `${label} has horizontal overflow (${layout.scrollWidth}/${layout.clientWidth}px; descendants: ${layout.overflowingDescendants.join(', ') || 'none'}).`);
  }
}

async function expectKeyboardFocus(page, locator, label) {
  await locator.scrollIntoViewIfNeeded();
  await locator.focus();
  assert(await locator.evaluate(element => document.activeElement === element), `${label} could not receive keyboard focus.`);
  const focus = await locator.evaluate(element => {
    const style = getComputedStyle(element);
    const rect = element.getBoundingClientRect();
    return {
      outline: style.outlineStyle !== 'none' && parseFloat(style.outlineWidth) > 0,
      withinViewport: rect.left >= 0 && rect.right <= window.innerWidth && rect.top >= 0 && rect.bottom <= window.innerHeight,
    };
  });
  assert(focus.outline, `${label} has no visible focus indicator.`);
  assert(focus.withinViewport, `${label} is clipped outside the viewport.`);
}

async function expectEvidenceRow(rows, label, passed, value, skill) {
  const row = rows.filter({ hasText: label });
  assert(await row.count() === 1, `${skill.name} must show one "${label}" row.`);
  const shown = await row.locator('strong').innerText();
  assert(shown === value && await row.evaluate(element => element.classList.contains('is-passed')) === passed,
    `${skill.name} "${label}" row must restate the recorded evidence, got "${shown}".`);
}

// An evaluation that was designed but never run is not evidence, on the
// checkpoints or on the Validation tab.
async function expectNotRunStaysOpen(browser, skill) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  await page.goto(route(skill), { waitUntil: 'domcontentloaded' });
  await expectReviewSurface(page, skill);
  await page.getByRole('tab', { name: 'Validation' }).click();
  const rows = page.locator('.skill-validation-list .skill-validation-row');
  await rows.first().waitFor();
  await expectEvidenceRow(rows, 'Evidence recorded', false, 'not-run', skill);
  await expectEvidenceRow(rows, 'Graded live run', false, 'not recorded', skill);
  await page.close();
}

// Rows, count, and bar must all restate the catalog record. Nothing in this
// section may run a check or change what is recorded.
async function expectRecordedCheckpoints(page, skill) {
  const grid = page.getByRole('region', { name: 'Review checkpoints' });
  assert(await grid.getByRole('button').count() === 0, `${skill.name} review checkpoints must not offer a simulated control.`);
  const rows = grid.locator('.skill-validation-rows > div');
  const total = await rows.count();
  const passed = await grid.locator('.skill-validation-rows > .is-passed').count();
  assert((await text(page, '.skill-validation-card .skill-panel-heading span:last-child')).toLowerCase() === `${passed} / ${total} ready`,
    `${skill.name} checkpoint count must match its rows.`);
  const width = await grid.locator('.skill-gate-progress span').evaluate(element => parseFloat(element.style.width));
  assert(Math.abs(width - (passed / total) * 100) < 0.1, `${skill.name} progress bar must match its rows.`);
  const status = skill.evidence.status;
  await expectEvidenceRow(rows, 'Graded live run', status === 'live', status === 'live' ? 'recorded' : 'not recorded', skill);
  await expectEvidenceRow(rows, 'Evidence recorded', !['none', 'not-run'].includes(status), status, skill);
  assert(!/supervised run/i.test(await grid.innerText()), `${skill.name} must not claim a supervised run, which nothing records.`);
  const contract = await rows.filter({ hasText: 'Contract' }).locator('strong').innerText();
  assert((contract === 'complete') === !['placeholder', 'skeleton'].includes(skill.maturity),
    `${skill.name} contract checkpoint must follow its maturity, got "${contract}".`);
}

// Every element that holds its own text, on the colors painted behind it.
// Decoration hidden from assistive technology is left out.
async function expectReadableText(page, label, { required = [] } = {}) {
  const found = await page.locator('body').evaluate(root => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
    const rgba = color => {
      context.clearRect(0, 0, 1, 1);
      context.fillStyle = color;
      context.fillRect(0, 0, 1, 1);
      const [r, g, b, a] = context.getImageData(0, 0, 1, 1).data;
      return [r, g, b, a / 255];
    };
    const over = (top, under) => top.slice(0, 3).map((value, index) => value * top[3] + under[index] * (1 - top[3]));
    const luminance = color => {
      const [r, g, b] = color.map(value => {
        const channel = value / 255;
        return channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;
      });
      return 0.2126 * r + 0.7152 * g + 0.0722 * b;
    };
    const background = element => {
      if (!element) return [255, 255, 255];
      const color = rgba(getComputedStyle(element).backgroundColor);
      return color[3] === 1 ? color.slice(0, 3) : over(color, background(element.parentElement));
    };
    return [...root.querySelectorAll('*')]
      .filter(element => [...element.childNodes].some(node => node.nodeType === Node.TEXT_NODE && node.data.trim())
        && !element.closest('[aria-hidden="true"]') && element.checkVisibility())
      .map(element => {
        const behind = background(element);
        const color = rgba(getComputedStyle(element).color);
        for (let node = element; node; node = node.parentElement) color[3] *= Number(getComputedStyle(node).opacity);
        const [light, dark] = [luminance(over(color, behind)), luminance(behind)].sort((x, y) => y - x);
        const classes = [...element.classList].map(name => `.${name}`).join('');
        const within = classes ? '' : `${element.parentElement.className.toString().split(' ')[0]} > `;
        return { name: element.localName + classes, within, ratio: (light + 0.05) / (dark + 0.05) };
      });
  });
  for (const name of required) {
    assert(found.some(entry => entry.name === name), `${label} must include ${name} for the contrast check.`);
  }
  const unreadable = new Map(found.filter(entry => entry.ratio < 4.5).map(entry => [entry.within + entry.name, entry.ratio.toFixed(2)]));
  assert(unreadable.size === 0,
    `${label} has unreadable text (${[...unreadable].map(([name, ratio]) => `${name} ${ratio}`).join(', ')}).`);
}

// The whole skill page, in both themes, on skills that between them show
// every kind of label, link, and status.
async function expectReadablePages(browser, fixtures) {
  for (const theme of ['dark', 'light']) {
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 }, reducedMotion: 'reduce' });
    await page.addInitScript(value => localStorage.setItem('skillz-forge-theme', value), theme);
    for (const { skill, required } of fixtures) {
      await page.goto(route(skill));
      await page.locator('.detail-header h1').filter({ hasText: skill.displayName || skill.name }).waitFor();
      await page.getByRole('tab', { name: 'Raw markdown' }).click();
      await page.locator('.full-contract-body').waitFor();
      assert(await page.locator('html').getAttribute('data-theme') === theme, `The ${theme} theme must be active for the contrast check.`);
      await expectReadableText(page, `${skill.name} (${theme})`, { required });
      await page.getByRole('tab', { name: 'Validation' }).click();
      await page.locator('.skill-validation-list').waitFor();
      await expectReadableText(page, `${skill.name} Validation tab (${theme})`);
    }
    await page.close();
  }
}

async function expectReadableContract(browser, skills) {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  const skill = skills.find(candidate => candidate.name === 'okhp3-mermaid-governance');
  assert(skill, 'Catalog must include the contract table fixture.');
  await page.goto(route(skill), { waitUntil: 'domcontentloaded' });
  const table = page.locator('.full-contract-body table').first();
  await table.waitFor();
  assert(await table.locator('th[scope="col"]').count() > 1, 'Contract tables need column headers.');
  assert(await table.locator('tbody tr').count() > 0, 'Contract tables need rows.');
  assert(!/\|\s*-{3}/.test((await page.locator('.full-contract-body > p').allInnerTexts()).join('\n')), 'Contract shows a raw table delimiter row.');
  await expectKeyboardFocus(page, page.locator('.full-contract-table').last(), 'Contract table');
  await expectNoHorizontalOverflow(page, 'narrow contract with tables');
  await page.close();
}

async function expectFamilyNarrative(browser, families) {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  const family = families.find(candidate => candidate.name === 'notion');
  assert(family?.narrativeBody?.includes('|---|'), 'Catalog must include a family narrative with a table.');
  await page.goto(`${baseUrl}/#/families/${family.name}`, { waitUntil: 'domcontentloaded' });
  const narrative = page.locator('.family-narrative');
  await narrative.locator('table').waitFor();
  assert(!/`|\|---/.test(await narrative.innerText()), 'Family narrative shows raw markdown.');
  assert(await page.getByRole('heading', { name: 'Purpose' }).count() === 0,
    'Family page must not repeat its narrative as the purpose.');
  await expectNoHorizontalOverflow(page, 'narrow family narrative');
  await page.close();
}

async function expectHonestLimits(browser, skills) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  const announcement = page.locator('.sr-only[role="status"]');
  await page.goto(`${baseUrl}/#/stacks/governed-mermaid`, { waitUntil: 'domcontentloaded' });
  const button = page.getByRole('button', { name: 'Add all to my stack' });
  await button.waitFor();
  const requested = Number((await page.getByRole('button', { name: /^Copy all \d+ skill URLs$/ }).innerText()).match(/\d+/)[0]);
  const seeded = skills.slice(0, 6).map(({ name }) => ({ name, optional: false, note: '' }));
  await page.evaluate(items => localStorage.setItem('skillz-forge-composer-v1', JSON.stringify({ version: 1, items })), seeded);
  await page.reload({ waitUntil: 'domcontentloaded' });
  await button.click();
  await page.waitForFunction(() => document.querySelector('.sr-only[role="status"]')?.textContent);
  assert((await announcement.textContent()) === `Added 2 of ${requested} skills. Your stack holds 8 skills at most.`,
    `Add all must report what it added, got "${await announcement.textContent()}".`);

  const extra = skills[4];
  await page.evaluate(names => sessionStorage.setItem('skillz-forge-compare', JSON.stringify(names)), skills.slice(0, 4).map(({ name }) => name));
  await page.goto(route(extra));
  await page.getByRole('button', { name: 'Compare', exact: true }).click();
  await page.getByRole('heading', { name: 'Compare Skills' }).waitFor();
  assert((await announcement.textContent()) === `Compare holds 4 skills. Remove one to add ${extra.name}.`,
    `A full comparison must be announced, got "${await announcement.textContent()}".`);
  assert(await page.getByText('Compare holds 4 skills. Remove one to add another.').isVisible(),
    'A full comparison must explain its limit on the page.');
  await page.close();
}

async function expectShortcutAndDrawer(browser, skill) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  await page.goto(`${baseUrl}/#/`, { waitUntil: 'domcontentloaded' });
  await page.locator('[data-page="home"]').waitFor();
  await page.evaluate(name => localStorage.setItem('skillz-forge-composer-v1',
    JSON.stringify({ version: 1, items: [{ name, optional: false, note: '' }] })), skill.name);
  await page.reload({ waitUntil: 'domcontentloaded' });
  const search = page.locator('[data-page="home"] input[type="search"]').first();
  await search.waitFor();
  await page.keyboard.press('Control+/');
  assert(!await search.evaluate(element => document.activeElement === element), 'Ctrl+/ must stay with the browser.');
  await page.locator('.composer-toggle').click();
  const note = page.locator('.composer-item').first().locator('textarea');
  await note.focus();
  await page.keyboard.type('a/b');
  assert(await note.inputValue() === 'a/b', 'Typing a slash in a note must not jump to search.');
  await page.locator('.composer-item-name').click();
  await page.locator('[data-page="skill-detail"]').waitFor();
  assert(await page.locator('.composer-backdrop').count() === 0, 'Following a drawer link must close the drawer.');
  await page.goto(`${baseUrl}/#/`);
  await search.waitFor();
  await page.keyboard.press('/');
  assert(await search.evaluate(element => document.activeElement === element), 'The slash shortcut must focus search.');
  await page.close();
}

async function expectReviewSurface(page, skill) {
  await page.locator('[data-page="skill-detail"]').waitFor();
  await page.getByRole('heading', { name: 'Trust summary', exact: false }).waitFor();
  await page.getByRole('region', { name: 'Skill status' }).waitFor();
  await page.getByRole('heading', { name: 'Evidence and release state' }).waitFor();
  await page.getByRole('heading', { name: 'Full contract' }).waitFor();
  await page.getByRole('tab', { name: 'Raw markdown' }).waitFor();
  await page.getByRole('tab', { name: 'Validation' }).waitFor();
  await page.getByRole('link', { name: 'View raw SKILL.md' }).first().waitFor();
  await page.getByRole('link', { name: 'View in repository' }).waitFor();
  assert((await text(page, '.detail-header h1')).length > 0, `No title rendered for ${skill.name}.`);
  assert((await text(page, '.skill-gate-panel h2')) === 'Blocked', `Expected blocked release gate for ${skill.name}.`);
  await expectRecordedCheckpoints(page, skill);
  assert(await page.getByText('Request final review').count() === 0, 'Blocked gate must not offer a final review.');
}

async function expectEvidenceSummaryAtLargeText(page, skill) {
  const summary = page.locator('.detail-evidence-release');
  await summary.waitFor();
  await page.evaluate(() => {
    document.documentElement.style.fontSize = '200%';
  });

  const statusValue = summary.locator('dt').filter({ hasText: 'Evidence status (v2)' }).locator('xpath=following-sibling::dd[1]');
  assert((await statusValue.innerText()).includes(skill.evidence.status),
    `${skill.name} evidence status value is missing at 200% text.`);
  await expectVisibleWithinViewport(statusValue, `${skill.name} evidence status value at 200% text`);

  const blockers = summary.locator('.detail-evidence-blockers li');
  assert(await blockers.count() > 0, `${skill.name} promotion blocker text is missing from the large-text fixture.`);
  await expectReflowedWithinViewport(blockers, `${skill.name} promotion blocker text at 200% text`);

  const rawLink = summary.getByRole('link', { name: 'View raw SKILL.md' });
  const repositoryLink = summary.getByRole('link', { name: 'View in repository' });
  assert(await rawLink.count() === 1 && await repositoryLink.count() === 1,
    `${skill.name} evidence links are missing at 200% text.`);
  await expectVisibleWithinViewport(rawLink, `${skill.name} raw SKILL.md evidence link at 200% text`);
  await expectVisibleWithinViewport(repositoryLink, `${skill.name} repository evidence link at 200% text`);

  await expectKeyboardFocus(page, rawLink, `${skill.name} raw SKILL.md evidence link at 200% text`);
  await page.keyboard.press('Tab');
  assert(await repositoryLink.evaluate(element => document.activeElement === element),
    `${skill.name} keyboard navigation does not reach the repository evidence link at 200% text.`);
  await expectKeyboardFocus(page, repositoryLink, `${skill.name} repository evidence link at 200% text`);
  await expectReflowedWithinViewport(summary, `${skill.name} evidence/release summary at 200% text`);
  await expectNoHorizontalOverflow(page, `${skill.name} evidence/release summary at 200% text`);
}

async function expectApprovedCompanionDetail(page, skill, kind, { narrow = false, largeText = false } = {}) {
  const diagnostic = skill.companionDiagnostics?.approved?.find(entry => entry.kind === kind);
  assert(diagnostic, `${kind} approved companion diagnostic is missing for ${skill.name}.`);

  await page.goto(route(skill), { waitUntil: 'domcontentloaded' });
  const pathway = page.locator('.skill-pathway');
  await pathway.waitFor();
  const context = page.locator('[data-section="approved-companion-context"]');
  await context.waitFor();
  const item = context.locator(`[data-companion-kind="${kind}"]`);
  await item.waitFor();

  if (largeText) {
    await page.evaluate(() => {
      document.documentElement.style.fontSize = '200%';
    });
  }

  assert((await item.locator('.detail-companion-context-status').textContent()).trim() === diagnostic.label,
    `${skill.name} must render the ${kind} approved companion status label.`);
  assert((await item.locator('code').innerText()).trim() === diagnostic.name,
    `${skill.name} must render the ${kind} approved companion name.`);
  assert((await item.locator('p').innerText()).trim() === diagnostic.explanation,
    `${skill.name} must render the builder-provided ${kind} explanation.`);

  const sourceLink = context.getByRole('link', { name: /Review the source contract/ });
  assert(await sourceLink.count() === 1,
    `${skill.name} must link reviewers to the declaring source contract.`);
  assert(await sourceLink.getAttribute('href') === `https://github.com/OKHP3/skillz/blob/main/${skill.path}`,
    `${skill.name} source-contract link must target its declaring SKILL.md.`);

  if (narrow || largeText) {
    await expectVisibleWithinViewport(
      item.locator('.detail-companion-context-status'),
      `${skill.name} ${kind} approved companion status`,
    );
    await expectReflowedWithinViewport(
      item.locator('p'),
      `${skill.name} ${kind} approved companion explanation`,
    );
    await expectVisibleWithinViewport(
      sourceLink,
      `${skill.name} ${kind} source-contract link`,
    );
    await expectKeyboardFocus(page, sourceLink, `${skill.name} ${kind} source-contract link`);
    await expectNoHorizontalOverflow(
      page,
      `${largeText ? 'large-text' : 'narrow'} approved companion context for ${skill.name}`,
    );
  }

  assert(await pathway.locator('.skill-pathway__branch--broken').count() === 0,
    `${skill.name} approved companion context must not use unresolved-warning presentation.`);
}

async function expectUnresolvedCompanionDetail(page, skill, unresolvedName) {
  await page.goto(route(skill), { waitUntil: 'domcontentloaded' });
  const pathway = page.locator('.skill-pathway');
  await pathway.waitFor();

  const warning = pathway.locator('[data-companion-kind="unresolved"]');
  await warning.waitFor();
  assert(await warning.count() === 1,
    `${skill.name} must render exactly one unresolved companion warning.`);
  assert((await warning.innerText()).trim() === '⚠ 1',
    `${skill.name} unresolved companion warning must show the warning count.`);
  assert(await warning.getAttribute('title') === `Unresolved companion reference: ${unresolvedName}`,
    `${skill.name} unresolved companion warning must identify the missing reference in its title.`);
  assert(await warning.getAttribute('aria-label') === `1 unresolved companion reference on this skill: ${unresolvedName}`,
    `${skill.name} unresolved companion warning must expose the missing reference to assistive technology.`);

  const unresolvedNode = pathway.locator('.skill-pathway__node--unresolved');
  await unresolvedNode.waitFor();
  const unresolvedCopy = await unresolvedNode.innerText();
  assert(unresolvedCopy.includes(unresolvedName),
    `${skill.name} unresolved pathway stop must show the missing companion name.`);
  assert(unresolvedCopy.includes('Not found — check for a typo or renamed skill'),
    `${skill.name} unresolved pathway stop must explain how to interpret the warning.`);
  assert((await unresolvedNode.getAttribute('title')).includes(
    "does not match any skill in the catalog — likely a misspelling or a rename that wasn't updated everywhere.",
  ), `${skill.name} unresolved pathway stop must explain the broken-reference cause.`);
  assert(await pathway.locator('.skill-pathway__branch--broken').count() === 1,
    `${skill.name} genuine unresolved companion must use unresolved-warning presentation.`);
  assert(await pathway.locator('[data-section="approved-companion-context"]').count() === 0,
    `${skill.name} genuine unresolved companion must not render approved-exception context.`);
}

async function expectExpandedBranchUnresolvedDetail(page, skill, branchSkill, unresolvedName, { narrow = false } = {}) {
  await page.goto(route(skill), { waitUntil: 'domcontentloaded' });
  const pathway = page.locator('.skill-pathway');
  await pathway.waitFor();

  const branchNode = pathway.locator('.skill-pathway__fork-node').filter({
    hasText: branchSkill.displayName || branchSkill.name,
  });
  await branchNode.waitFor();
  assert(await branchNode.getAttribute('href') === `#/skills/${branchSkill.family}/${branchSkill.name}`,
    `${skill.name} resolved branch must remain a navigable link.`);

  const expand = pathway.getByRole('button', {
    name: `Expand downstream pathway from ${branchSkill.displayName || branchSkill.name}`,
  });
  await expand.click();
  const subPathway = pathway.locator('.skill-pathway__sub-pathway');
  await subPathway.waitFor();

  const resolvedSubNode = subPathway.locator('a.skill-pathway__sub-node');
  assert(await resolvedSubNode.count() === 1,
    `${skill.name} expanded branch must retain its resolved downstream link.`);
  assert(await resolvedSubNode.getAttribute('href') === `#/skills/${branchSkill.family}/${branchSkill.name}`,
    `${skill.name} expanded branch must link to the resolved branch skill.`);

  const unresolvedNode = subPathway.locator('[data-companion-kind="unresolved"]');
  await unresolvedNode.waitFor();
  assert(await unresolvedNode.count() === 1,
    `${skill.name} expanded branch must render exactly one unresolved stop.`);
  assert(await unresolvedNode.evaluate(element => element.classList.contains('skill-pathway__sub-node--unresolved')),
    `${skill.name} expanded unresolved stop must use distinct warning styling.`);
  const unresolvedCopy = await unresolvedNode.innerText();
  assert(unresolvedCopy.includes(unresolvedName),
    `${skill.name} expanded unresolved stop must show the missing companion name.`);
  assert(unresolvedCopy.includes('Not found — check for a typo or renamed skill'),
    `${skill.name} expanded unresolved stop must explain how to interpret the warning.`);
  assert(await unresolvedNode.getAttribute('aria-label') ===
    `Unresolved downstream companion reference: ${unresolvedName}. This branch stops because the companion is not in the catalog.`,
  `${skill.name} expanded unresolved stop must expose explanatory copy to assistive technology.`);
  assert((await unresolvedNode.getAttribute('title')).includes(
    "does not match any skill in the catalog — likely a misspelling or a rename that wasn't updated everywhere.",
  ), `${skill.name} expanded unresolved stop must explain the broken-reference cause.`);

  if (narrow) {
    await expectReflowedWithinViewport(
      unresolvedNode,
      `${skill.name} expanded unresolved stop`,
    );
    await expectVisibleWithinViewport(
      unresolvedNode.locator('.skill-pathway__node-name--unresolved'),
      `${skill.name} expanded unresolved warning name`,
    );
    await expectVisibleWithinViewport(
      unresolvedNode.locator('.skill-pathway__sub-node-unresolved-label'),
      `${skill.name} expanded unresolved warning explanation`,
    );
    await expectNoHorizontalOverflow(
      page,
      `narrow expanded unresolved pathway for ${skill.name}`,
    );
  }
}

async function main() {
  const server = spawn('pnpm', ['exec', 'vite', '--host', '127.0.0.1', '--port', String(port), '--strictPort'], {
    cwd: forgeDir,
    env: { ...process.env, PORT: String(port), BASE_PATH: '/' },
    stdio: 'ignore',
  });
  let browser;
  try {
    await waitForServer();
    const catalog = await (await fetch(`${baseUrl}/data/catalog.json`)).json();
    const skills = catalog.skills;
    const stale = skills.find(s => s.evidence.status === 'historical' && s.version && s.evidence.evaluatedSkillVersion !== s.version);
    const blocked = skills.find(s => s.evidence.status === 'none' && s.evidence.blockers.length > 0 && s.companions.length > 0)
      || skills.find(s => s.evidence.status === 'none' && s.evidence.blockers.length > 0);
    // Named, because a benchmark can hold runs without claiming a live outcome.
    const unlocked = skills.find(s => s.name === 'okhp3-replit-canvas-board' && s.evidence.status === 'live' && s.evidence.blockers.length === 0);
    const predecessorNames = new Set(skills.flatMap(s => s.companions));
    const unresolvedFixture = skills.find(s => s.companions.length > 0 && !predecessorNames.has(s.name));
    const unresolvedName = 'okhp3-browser-regression-unresolved-companion';
    const approvedCompanions = [
      { skill: skills.find(s => s.companionDiagnostics?.deferred?.length), kind: 'deferred' },
      { skill: skills.find(s => s.companionDiagnostics?.projectLocal?.length), kind: 'project-local' },
    ].filter(({ skill }) => skill);
    assert(stale && blocked && unlocked && unresolvedFixture && approvedCompanions.length === 2,
      'Catalog must contain historical, blocked, live-evidence, unresolved, deferred, and project-local companion skills.');

    browser = await chromium.launch({ headless: true, executablePath: chromiumExecutable() });
    const desktop = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    const capture = skills.find(s => s.name === 'okhp3-capture-intake');
    assert(capture, 'Catalog must include the packaged-reference regression fixture.');
    await desktop.goto(route(capture), { waitUntil: 'domcontentloaded' });
    const evaluationLink = desktop.locator('.full-contract-body').getByRole('link', { name: /^evals\/evals\.json/ });
    await evaluationLink.waitFor();
    assert(await evaluationLink.getAttribute('href') === new URL('evals/evals.json', capture.githubUrl).href,
      'Packaged evaluation link must resolve against its canonical SKILL.md, not the Forge route.');
    assert(await evaluationLink.getAttribute('target') === '_blank'
      && (await evaluationLink.getAttribute('rel')).includes('noopener'),
      'Resolved source links must retain external-link isolation.');
    const detailAsset = `**/data/skills/${blocked.family}/${blocked.name}.json`;
    const detailBody = await (await fetch(`${baseUrl}/data/skills/${blocked.family}/${blocked.name}.json`)).text();
    let releaseContract;
    const contractHeld = new Promise(resolve => { releaseContract = resolve; });
    const delayedContract = async request => {
      await contractHeld;
      await request.fulfill({ status: 200, contentType: 'application/json', body: detailBody });
    };
    await desktop.route(detailAsset, delayedContract);
    await desktop.goto(route(blocked), { waitUntil: 'domcontentloaded' });
    await desktop.locator('[role="status"]').filter({ hasText: 'Loading contract' }).waitFor();
    await expectReviewSurface(desktop, blocked);
    await desktop.getByRole('tab', { name: 'Validation' }).click();
    await desktop.getByRole('tabpanel').waitFor();
    const contractRow = desktop.locator('.skill-validation-row').filter({ hasText: 'Contract body loaded' });
    assert((await contractRow.innerText()).includes('pending') && await contractRow.evaluate(row => !row.classList.contains('is-passed')),
      'Validation must not pass a contract that is still loading.');
    releaseContract();
    await contractRow.filter({ hasText: 'passed' }).waitFor();
    await expectNoHorizontalOverflow(desktop, 'desktop review surface');

    for (const { skill, kind } of approvedCompanions) {
      await expectApprovedCompanionDetail(desktop, skill, kind);
    }

    const unresolved = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    await unresolved.route('**/data/catalog.json', async requestRoute => {
      const response = await requestRoute.fetch();
      const fixtureCatalog = await response.json();
      const fixtureSkill = fixtureCatalog.skills.find(candidate => candidate.name === unresolvedFixture.name);
      assert(fixtureSkill, `Could not create unresolved companion fixture for ${unresolvedFixture.name}.`);
      fixtureSkill.companions = [unresolvedName];
      delete fixtureSkill.companionDiagnostics;
      await requestRoute.fulfill({
        status: response.status(),
        headers: { ...response.headers(), 'content-type': 'application/json' },
        body: JSON.stringify(fixtureCatalog),
      });
    });
    await expectUnresolvedCompanionDetail(unresolved, unresolvedFixture, unresolvedName);
    await unresolved.close();

    const expandedBranch = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    await expandedBranch.route('**/data/catalog.json', async requestRoute => {
      const response = await requestRoute.fetch();
      const fixtureCatalog = await response.json();
      const fixtureSkill = fixtureCatalog.skills.find(candidate => candidate.name === unresolvedFixture.name);
      const branchSkill = fixtureCatalog.skills.find(candidate =>
        candidate.name !== unresolvedFixture.name && candidate.companions.length === 0,
      );
      const mainSkill = fixtureCatalog.skills.find(candidate =>
        candidate.name !== unresolvedFixture.name && candidate.name !== branchSkill?.name,
      );
      assert(fixtureSkill && branchSkill && mainSkill,
        `Could not create expanded unresolved branch fixture for ${unresolvedFixture.name}.`);

      fixtureSkill.companions = [mainSkill.name, branchSkill.name];
      branchSkill.companions = [unresolvedName];
      mainSkill.companions = [];
      delete fixtureSkill.companionDiagnostics;
      delete branchSkill.companionDiagnostics;
      delete mainSkill.companionDiagnostics;

      await requestRoute.fulfill({
        status: response.status(),
        headers: { ...response.headers(), 'content-type': 'application/json' },
        body: JSON.stringify(fixtureCatalog),
      });
    });
    const expandedBranchSkill = skills.find(candidate =>
      candidate.name !== unresolvedFixture.name && candidate.companions.length === 0,
    );
    assert(expandedBranchSkill, 'Catalog must contain a resolved skill for the expanded branch fixture.');
    await expectExpandedBranchUnresolvedDetail(
      expandedBranch,
      unresolvedFixture,
      expandedBranchSkill,
      unresolvedName,
    );
    await expandedBranch.close();

    const narrowExpandedBranch = await browser.newPage({ viewport: { width: 390, height: 844 } });
    await narrowExpandedBranch.route('**/data/catalog.json', async requestRoute => {
      const response = await requestRoute.fetch();
      const fixtureCatalog = await response.json();
      const fixtureSkill = fixtureCatalog.skills.find(candidate => candidate.name === unresolvedFixture.name);
      const branchSkill = fixtureCatalog.skills.find(candidate =>
        candidate.name !== unresolvedFixture.name && candidate.companions.length === 0,
      );
      const mainSkill = fixtureCatalog.skills.find(candidate =>
        candidate.name !== unresolvedFixture.name && candidate.name !== branchSkill?.name,
      );
      assert(fixtureSkill && branchSkill && mainSkill,
        `Could not create narrow expanded unresolved branch fixture for ${unresolvedFixture.name}.`);

      fixtureSkill.companions = [mainSkill.name, branchSkill.name];
      branchSkill.companions = [unresolvedName];
      mainSkill.companions = [];
      delete fixtureSkill.companionDiagnostics;
      delete branchSkill.companionDiagnostics;
      delete mainSkill.companionDiagnostics;

      await requestRoute.fulfill({
        status: response.status(),
        headers: { ...response.headers(), 'content-type': 'application/json' },
        body: JSON.stringify(fixtureCatalog),
      });
    });
    await expectExpandedBranchUnresolvedDetail(
      narrowExpandedBranch,
      unresolvedFixture,
      expandedBranchSkill,
      unresolvedName,
      { narrow: true },
    );
    await narrowExpandedBranch.close();

    for (const { skill: approved, kind } of approvedCompanions) {
      const narrowApproved = await browser.newPage({ viewport: { width: 390, height: 844 } });
      await expectApprovedCompanionDetail(narrowApproved, approved, kind, { narrow: true, largeText: true });
      const narrowPathway = narrowApproved.locator('.skill-pathway');
      const narrowLabels = narrowPathway.locator('[data-companion-kind="deferred"], [data-companion-kind="project-local"]');
      await expectVisibleWithinViewport(narrowLabels, `Approved companion diagnostics for ${approved.name}`);
      assert(await narrowPathway.locator('.skill-pathway__branch--broken').count() === 0,
        'Narrow approved companion diagnostics must not use the unresolved warning presentation.');
      await expectNoHorizontalOverflow(narrowApproved, `narrow approved-companion pathway for ${approved.name}`);
      await narrowApproved.close();
    }

    const missing = await browser.newPage({ viewport: { width: 390, height: 844 } });
    await missing.route('**/*.json', requestRoute => (
      requestRoute.request().url().includes('/data/skills/')
        ? requestRoute.fulfill({ status: 404, body: 'missing' })
        : requestRoute.continue()
    ));
    await missing.goto(route(blocked), { waitUntil: 'domcontentloaded' });
    const failedPanel = missing.getByRole('tabpanel', { name: 'Raw markdown' });
    await failedPanel.filter({ hasText: 'Could not load the full contract' }).waitFor();
    const failureAlert = failedPanel.getByRole('alert');
    assert(await failureAlert.isVisible(), 'Failed contract state is not announced to assistive technology.');
    assert((await failureAlert.innerText()).includes('Could not load the full contract'), 'Failure announcement does not explain the contract load failure.');
    const fallbackLink = failureAlert.getByRole('link', { name: 'View raw SKILL.md instead' });
    assert(await fallbackLink.isVisible(), 'Missing-contract fallback link is inaccessible.');
    await failedPanel.focus();
    assert(await failedPanel.evaluate(element => document.activeElement === element), 'Failed contract panel could not receive keyboard focus.');
    await missing.keyboard.press('Tab');
    assert(await fallbackLink.evaluate(element => document.activeElement === element), 'Keyboard navigation does not reach the missing-contract fallback link.');
    await expectKeyboardFocus(missing, fallbackLink, 'Missing-contract fallback link');
    await expectNoHorizontalOverflow(missing, 'narrow missing-contract surface');
    await missing.getByRole('tab', { name: 'Validation' }).click();
    const failedRow = missing.locator('.skill-validation-row').filter({ hasText: 'Contract body loaded' });
    assert((await failedRow.innerText()).includes('failed') && await failedRow.evaluate(row => !row.classList.contains('is-passed')),
      'Validation must report a contract that failed to load.');
    await missing.close();

    await desktop.goto(route(stale), { waitUntil: 'domcontentloaded' });
    await desktop.locator('.detail-evidence-stale-warning').waitFor();
    assert((await text(desktop, '.evidence-chip--warn')) === 'stale evidence', 'Stale evidence chip is missing.');
    await expectNoHorizontalOverflow(desktop, 'stale-evidence surface');

    const largeEvidence = await browser.newPage({ viewport: { width: 390, height: 844 } });
    await largeEvidence.goto(route(blocked), { waitUntil: 'domcontentloaded' });
    await expectEvidenceSummaryAtLargeText(largeEvidence, blocked);
    await largeEvidence.close();

    const narrow = await browser.newPage({ viewport: { width: 390, height: 844 } });
    await narrow.goto(route(unlocked), { waitUntil: 'domcontentloaded' });
    await narrow.getByRole('heading', { name: 'Full contract' }).waitFor();
    await narrow.evaluate(() => {
      document.documentElement.style.fontSize = '200%';
    });
    const tabs = narrow.getByRole('tab');
    const rawTab = narrow.getByRole('tab', { name: 'Raw markdown' });
    const validationTab = narrow.getByRole('tab', { name: 'Validation' });
    const rawPanel = narrow.getByRole('tabpanel', { name: 'Raw markdown' });
    const validationPanel = narrow.getByRole('tabpanel', { name: 'Validation' });
    await rawPanel.waitFor();
    assert(await tabs.first().isVisible() && await tabs.last().isVisible(), 'Raw markdown or Validation tab is inaccessible at 200% text.');
    assert((await rawPanel.locator('.full-contract-body').innerText()).trim().length > 0,
      'Raw markdown panel content is missing at 200% text.');
    await expectVisibleWithinViewport(rawTab, 'Raw markdown tab label at 200% text');
    await expectVisibleWithinViewport(validationTab, 'Validation tab label at 200% text');
    await expectReflowedWithinViewport(rawPanel, 'Raw markdown panel at 200% text');
    await expectNoHorizontalOverflow(narrow, 'Raw markdown tab at 200% text');

    await expectKeyboardFocus(narrow, rawTab, 'Raw markdown tab at 200% text');
    await narrow.keyboard.press('Tab');
    assert(await validationTab.evaluate(element => document.activeElement === element),
      'At 200% text, Tab navigation does not reach Validation after Raw markdown.');
    await narrow.keyboard.press('Enter');
    assert(await validationTab.getAttribute('aria-selected') === 'true',
      'At 200% text, keyboard activation does not select Validation.');
    assert(await validationPanel.isVisible(), 'Keyboard-selected Validation panel is not visible at 200% text.');
    assert((await validationPanel.locator('.skill-validation-row').count()) > 0,
      'Validation panel content is missing at 200% text.');
    await expectReflowedWithinViewport(validationPanel, 'Validation panel at 200% text');
    await expectNoHorizontalOverflow(narrow, 'Validation tab at 200% text');
    await narrow.keyboard.press('Shift+Tab');
    assert(await rawTab.evaluate(element => document.activeElement === element),
      'At 200% text, reverse Tab navigation does not reach Raw markdown from Validation.');
    await narrow.keyboard.press('Enter');
    assert(await rawTab.getAttribute('aria-selected') === 'true',
      'At 200% text, keyboard activation does not return to Raw markdown.');
    assert(await rawPanel.isVisible(), 'Keyboard-selected Raw markdown panel is not visible at 200% text.');
    await expectRecordedCheckpoints(narrow, unlocked);
    assert((await text(narrow, '.skill-gate-panel h2')) === 'Reviewable', 'Recorded live evidence must read as reviewable.');
    const finalReview = narrow.getByRole('link', { name: 'Request final review on GitHub' });
    const reviewUrl = new URL(await finalReview.getAttribute('href'));
    assert(reviewUrl.origin + reviewUrl.pathname === 'https://github.com/OKHP3/skillz/issues/new',
      'Final review must open a prefilled GitHub issue.');
    assert(reviewUrl.searchParams.get('title') === `Final review: ${unlocked.name}`
      && reviewUrl.searchParams.get('body').includes(unlocked.path),
      'Final review issue must name the skill and its file.');
    await expectKeyboardFocus(narrow, finalReview, 'Final review link');
    await expectNoHorizontalOverflow(narrow, 'narrow review surface');

    await narrow.goto(route(blocked));
    await narrow.locator('.detail-header h1').filter({ hasText: blocked.displayName || blocked.name }).waitFor();
    await expectReviewSurface(narrow, blocked);
    console.log(`✓ review surface covers loading, stale, blocked, validation, and recorded live states (${blocked.name}, ${stale.name}, ${unlocked.name})`);

    const notRun = skills.find(s => s.evidence.status === 'not-run');
    assert(notRun, 'Catalog must contain a skill whose evaluation has not run.');
    await expectNotRunStaysOpen(browser, notRun);
    const named = name => {
      const found = skills.find(candidate => candidate.name === name);
      assert(found, `Catalog must include the contrast fixture ${name}.`);
      return found;
    };
    await expectReadablePages(browser, [
      { skill: named('okhp3-tradition-observance-calendar'), required: ['blockquote.full-contract-quote', 'span.full-contract-link-domain'] },
      { skill: named('breakdown-test'), required: ['h5'] },
      { skill: named('okhp3-mermaid-governance'), required: ['td'] },
      { skill: unlocked },
      { skill: notRun, required: ['span.meta-pending'] },
      ...approvedCompanions.map(({ skill }) => ({ skill, required: ['a.detail-companion-context-source'] })),
    ]);
    await expectReadableContract(browser, skills);
    await expectFamilyNarrative(browser, catalog.families);
    await expectHonestLimits(browser, skills);
    await expectShortcutAndDrawer(browser, blocked);
    console.log('✓ contract tables, family narratives, stack and compare limits, search shortcut, and drawer links behave as described');
  } finally {
    await browser?.close();
    server.kill('SIGTERM');
  }
}

main().catch(error => {
  console.error(`✗ ${error.message}`);
  process.exitCode = 1;
});
