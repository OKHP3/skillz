import { describe, expect, it } from 'vitest';
import { activeCatalogFilterCount, copyFeedback, favoriteFeedback, shareFeedback, stackAddAllFeedback, stackAddFeedback } from './feedback';

describe('accessible action feedback', () => {
  it('describes both successful and failed clipboard outcomes', () => {
    expect(copyFeedback('Skill URL', true)).toBe('Skill URL copied to clipboard.');
    expect(copyFeedback('Skill URL', false)).toBe('Could not copy skill url to the clipboard.');
  });

  it('distinguishes opening a native share sheet, copying a link, and failure', () => {
    expect(shareFeedback('Example skill', 'shared')).toBe('Share options opened for Example skill.');
    expect(shareFeedback('Example skill', 'copied')).toBe('Share link for Example skill copied to clipboard.');
    expect(shareFeedback('Example skill', 'failed')).toBe('Could not prepare a share link for Example skill.');
  });

  it('describes saved, removed, and failed favorite changes', () => {
    expect(favoriteFeedback('Example skill', 'saved')).toBe('Example skill saved to favorites.');
    expect(favoriteFeedback('Example skill', 'removed')).toBe('Example skill removed from favorites.');
    expect(favoriteFeedback('Example skill', 'failed')).toBe('Could not update favorites for Example skill.');
  });

  it('never claims a skill was added to a full stack', () => {
    const full = Array.from({ length: 8 }, (_, i) => `skill-${i}`);
    expect(stackAddFeedback(full, 'extra', false)).toBe('Your stack holds 8 skills. Remove one to add extra.');
    expect(stackAddFeedback(full, 'skill-0', true)).toBe('skill-0 and its guidance are in your stack.');
    expect(stackAddFeedback([], 'extra', false)).toBe('extra added to stack.');
  });

  it('reports how many skills Add all really added', () => {
    expect(stackAddAllFeedback(8, 9)).toBe('Added 8 of 9 skills. Your stack holds 8 skills at most.');
    expect(stackAddAllFeedback(3, 3)).toBe('Added 3 skills to your stack.');
    expect(stackAddAllFeedback(1, 1)).toBe('Added 1 skill to your stack.');
  });

  it('counts release-readiness as an active catalog filter', () => {
    expect(activeCatalogFilterCount({
      family: '',
      maturity: '',
      evidence: '',
      releaseReadiness: 'ready-for-peer-review',
    })).toBe(1);
  });
});