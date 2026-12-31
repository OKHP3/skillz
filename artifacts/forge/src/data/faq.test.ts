import { describe, expect, it } from 'vitest';
import { FAQ_GROUPS } from './faq';

describe('FAQ claims', () => {
  it('discloses AI-assisted drafting without promising human review of every file', () => {
    const answer = FAQ_GROUPS.flatMap(group => group.items)
      .find(item => item.id === 'where-content-from')!.answer;
    expect(answer).toContain('may be drafted with AI help');
    expect(answer).toContain('pull requests');
    expect(answer).not.toMatch(/generated automatically|reviewed by a human/i);
  });
});
