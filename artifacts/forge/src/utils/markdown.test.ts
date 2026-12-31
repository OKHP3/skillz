import { describe, expect, it } from 'vitest';
import { parseMarkdownSubset, parseInline, sanitizeHref } from './markdown';

describe('parseMarkdownSubset (Full Contract safe renderer)', () => {
  it('parses headings into a heading-based TOC, preserving unknown depths', () => {
    const { blocks, toc } = parseMarkdownSubset('# Title\n\nSome text.\n\n## Section\n\nMore.\n\n#### Deep heading\n');
    const headings = blocks.filter(b => b.kind === 'heading');
    expect(headings).toHaveLength(3);
    expect(headings[2]).toMatchObject({ depth: 4, text: 'Deep heading' });
    // TOC includes depth 1-3 only, but the depth-4 heading still rendered above.
    expect(toc.map(t => t.text)).toEqual(['Title', 'Section']);
  });

  it('never interprets raw HTML — script tags render as literal text, not executable markup', () => {
    const { blocks } = parseMarkdownSubset('Some text with <script>alert(1)</script> inline.');
    expect(blocks).toHaveLength(1);
    expect(blocks[0].kind).toBe('paragraph');
    const flat = (blocks[0] as { children: { kind: string; value?: string }[] }).children
      .map(c => ('value' in c ? c.value : ''))
      .join('');
    expect(flat).toContain('<script>alert(1)</script>');
  });

  it('renders outbound links with a visible href, not a hidden one', () => {
    const nodes = parseInline('See the [docs](https://example.com/guide) for more.');
    const link = nodes.find(n => n.kind === 'link');
    expect(link).toBeDefined();
    expect(link).toMatchObject({ kind: 'link', href: 'https://example.com/guide' });
  });

  it('parses fenced code blocks verbatim without inline-processing their contents', () => {
    const { blocks } = parseMarkdownSubset('```js\nconst x = **not bold**;\n```');
    expect(blocks).toHaveLength(1);
    expect(blocks[0]).toMatchObject({ kind: 'code', lang: 'js', value: 'const x = **not bold**;' });
  });

  it('parses unordered and ordered lists', () => {
    const { blocks } = parseMarkdownSubset('- one\n- two\n\n1. first\n2. second\n');
    expect(blocks[0]).toMatchObject({ kind: 'list', ordered: false });
    expect(blocks[1]).toMatchObject({ kind: 'list', ordered: true });
  });

  it('keeps wrapped lines inside their list item', () => {
    const { blocks } = parseMarkdownSubset('1. first line\n   wraps here\n2. second\n\n- bullet\n  wraps too\n');
    expect(blocks).toHaveLength(2);
    expect(blocks[0]).toMatchObject({ ordered: true, items: [
      { children: [{ kind: 'text', value: 'first line wraps here' }], lists: [] },
      { children: [{ kind: 'text', value: 'second' }], lists: [] },
    ] });
    expect(blocks[1]).toMatchObject({ ordered: false, items: [{ children: [{ kind: 'text', value: 'bullet wraps too' }], lists: [] }] });
  });

  it('nests indented items so they never join the parent count', () => {
    const { blocks } = parseMarkdownSubset('4. four\n   1. sub one\n      wraps\n   2. sub two\n      - deep\n5. five\n   - bullet\n6. six\n');
    expect(blocks).toHaveLength(1);
    const text = (value: string) => [{ kind: 'text', value }];
    expect(blocks[0]).toEqual({ kind: 'list', ordered: true, start: 4, items: [
      { children: text('four'), lists: [{ kind: 'list', ordered: true, items: [
        { children: text('sub one wraps'), lists: [] },
        { children: text('sub two'), lists: [{ kind: 'list', ordered: false, items: [{ children: text('deep'), lists: [] }] }] },
      ] }] },
      { children: text('five'), lists: [{ kind: 'list', ordered: false, items: [{ children: text('bullet'), lists: [] }] }] },
      { children: text('six'), lists: [] },
    ] });
  });

  it('ends an indented list at a shallower item instead of counting it', () => {
    const { blocks } = parseMarkdownSubset('   2. sub two\n2. two\n');
    expect(blocks).toMatchObject([{ kind: 'list', start: 2, items: [{}] }, { kind: 'list', start: 2, items: [{}] }]);
  });

  it('nests a deeper list that follows a blank line, and leaves a sibling after one alone', () => {
    const { blocks } = parseMarkdownSubset('1. one\n\n   - a\n   - b\n2. two\n\n3. three\n');
    expect(blocks).toMatchObject([
      { ordered: true, items: [{ lists: [{ ordered: false, items: [{}, {}] }] }, { lists: [] }] },
      { ordered: true, start: 3, items: [{}] },
    ]);
  });

  it('closes a code fence only at a bare fence at least as long', () => {
    const { blocks } = parseMarkdownSubset('````md\n```js\ncode\n```\n~~~~\n````\nAfter\n\n```\n```js\nx\n`````\nEnd');
    expect(blocks).toMatchObject([
      { kind: 'code', lang: 'md', value: '```js\ncode\n```\n~~~~' },
      { kind: 'paragraph' },
      { kind: 'code', lang: null, value: '```js\nx' },
      { kind: 'paragraph' },
    ]);
  });

  it('keeps underscores inside words and still reads emphasis around them', () => {
    expect(parseInline('Set PROJECT_TYPE_NAME and __init__x here')).toEqual([{ kind: 'text', value: 'Set PROJECT_TYPE_NAME and __init__x here' }]);
    expect(parseInline('an _italic_ and __bold__ word').map(node => node.kind)).toEqual(['text', 'italic', 'text', 'bold', 'text']);
  });

  it('keeps the source number of an ordered list that resumes after another block', () => {
    const { blocks } = parseMarkdownSubset('1. one\n\n   ```sh\n   run --me\n   ```\n\n2. two\n3. three\n');
    expect(blocks.map(b => b.kind)).toEqual(['list', 'code', 'list']);
    expect(blocks[1]).toMatchObject({ lang: 'sh', value: 'run --me' });
    expect(blocks[2]).toMatchObject({ ordered: true, start: 2 });
  });

  it('parses a pipe table into header cells and rows', () => {
    const { blocks } = parseMarkdownSubset('Intro\n| Name | Use |\n|---|:--|\n| `a` | x \\| y |\n| b |\n\nAfter');
    expect(blocks.map(b => b.kind)).toEqual(['paragraph', 'table', 'paragraph']);
    expect(blocks[1]).toEqual({
      kind: 'table',
      header: [[{ kind: 'text', value: 'Name' }], [{ kind: 'text', value: 'Use' }]],
      rows: [
        [[{ kind: 'code', value: 'a' }], [{ kind: 'text', value: 'x | y' }]],
        [[{ kind: 'text', value: 'b' }], []],
      ],
    });
  });

  it('leaves text with a pipe but no delimiter row as a paragraph', () => {
    expect(parseMarkdownSubset('a | b\nc | d').blocks.map(b => b.kind)).toEqual(['paragraph']);
  });

  it('parses bold, italic, and inline code without dropping surrounding text', () => {
    const nodes = parseInline('a **bold** b *italic* c `code` d');
    const kinds = nodes.map(n => n.kind);
    expect(kinds).toContain('bold');
    expect(kinds).toContain('italic');
    expect(kinds).toContain('code');
  });
});

describe('sanitizeHref (Full Contract link safety)', () => {
  const sourceUrl = 'https://github.com/OKHP3/skillz/blob/main/knowledge-operations/okhp3-capture-intake/SKILL.md';

  it('resolves packaged references against the canonical contract, not the Forge route', () => {
    expect(sanitizeHref('evals/evals.json', sourceUrl)).toBe('https://github.com/OKHP3/skillz/blob/main/knowledge-operations/okhp3-capture-intake/evals/evals.json');
    expect(sanitizeHref('../okhp3-triage-and-file/SKILL.md', sourceUrl)).toBe('https://github.com/OKHP3/skillz/blob/main/knowledge-operations/okhp3-triage-and-file/SKILL.md');
    expect(sanitizeHref('./references/guide.md#scope', sourceUrl)).toBe('https://github.com/OKHP3/skillz/blob/main/knowledge-operations/okhp3-capture-intake/references/guide.md#scope');
  });

  it('keeps source-aware links safe and same-page anchors local', () => {
    expect(sanitizeHref('javascript:alert(1)', sourceUrl)).toBe('#');
    expect(sanitizeHref('data:text/html,bad', sourceUrl)).toBe('#');
    expect(sanitizeHref('#inputs-and-output', sourceUrl)).toBe('#inputs-and-output');
    expect(sanitizeHref('/explore', sourceUrl)).toBe('/explore');
    expect(sanitizeHref('https://example.com/guide', sourceUrl)).toBe('https://example.com/guide');
    expect(sanitizeHref('mailto:team@example.com', sourceUrl)).toBe('mailto:team@example.com');
    expect(sanitizeHref('evals/evals.json', 'javascript:bad')).toBe('#');
    expect(sanitizeHref('evals/evals.json', 'not a source URL')).toBe('#');
  });

  it('neutralizes javascript: and other dangerous schemes to a harmless target', () => {
    expect(sanitizeHref('javascript:alert(1)')).toBe('#');
    expect(sanitizeHref('JavaScript:alert(1)')).toBe('#');
    expect(sanitizeHref('data:text/html,<script>alert(1)</script>')).toBe('#');
    expect(sanitizeHref('vbscript:msgbox(1)')).toBe('#');
  });

  it('allows http(s) and mailto links through unchanged', () => {
    expect(sanitizeHref('https://example.com/guide')).toBe('https://example.com/guide');
    expect(sanitizeHref('http://example.com')).toBe('http://example.com');
    expect(sanitizeHref('mailto:team@example.com')).toBe('mailto:team@example.com');
  });

  it('allows relative and same-page references through unchanged', () => {
    expect(sanitizeHref('#section')).toBe('#section');
    expect(sanitizeHref('/explore')).toBe('/explore');
    expect(sanitizeHref('../other')).toBe('../other');
  });
});
