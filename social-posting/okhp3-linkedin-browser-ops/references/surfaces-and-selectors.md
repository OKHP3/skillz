# Surfaces and selectors

Observed 2026-11. These are volatile. Treat them as starting points, and trust
the page.

## Messaging

- Composer: a contenteditable element with class `msg-form__contenteditable`.
  An overlay composer opened from a profile may not match that selector; use a
  screenshot and a coordinate click inside the box.
- Send button: `button.msg-form__send-button`; disabled when the composer is empty.
- Sent items: list elements with class `msg-s-event-listitem`.
- Paragraphs: each Shift+Return pair produces an empty paragraph between text
  paragraphs, so a three-paragraph message reads as seven paragraph elements.
- Verification read: composer `innerText` before sending, last list item after.

## Post comments

- Editor: a ProseMirror element (`.tiptap.ProseMirror`).
- Limit: LinkedIn caps comments at 1,250 characters. Over the limit the editor
  shows a red outline and the Comment button stays disabled.
- Identifiers: a post can be addressed as an activity or a share URN. If one
  form shows "Post not found," try the other.
- Posting from a signed-out public view shows only a sign-in prompt; sign in first.
- Observed 2026-12: the editor also matches `div[contenteditable=true][role=textbox]`.
  A coordinate click can miss it when the box sits near the viewport edge.
  Call `scrollIntoView`, `click()` and `focus()` on the element, and confirm it
  is `document.activeElement` before typing.
- Type with keyboard input rather than a scripted insert, then read
  `innerText` back. Click submit only when the opening and closing phrases
  match the approved text.
- Submit is the button whose visible text is exactly `Comment` (sometimes
  `Post`). Class names are hashed and change. After clicking, wait a few
  seconds and confirm the closing phrase appears on the page and the editor is
  empty. Reload once to confirm the comment persisted.
- Group posts open at the activity URL form, the same as feed posts.

## Group post composer

Observed 2026-12. Mechanics for an approved group post belong to
`okhp3-linkedin-publish-ops`; these are the selectors it relies on.

- Opener: a button reading "Start a post in this group" in private groups and
  "Start a public post" in public groups. Match both.
- More than one dialog can hold an editor: a messaging overlay is also a
  dialog. Scope every query to the dialog whose text contains "Post to", and
  confirm that line names the intended group before typing.
- Media: the composer's "Add media" control takes images or one video. Group
  composers showed no document option, so a carousel goes up as several
  images.
- Observed 2027-01-01: this composer has no clock icon, so a group post goes
  out live. The feed composer no longer offers groups either (see Post composer
  audience).
- Outcome: a toast reads "Post successful" when the post is live, or "submitted
  to the group admin for approval" when the group moderates posts.

## Post composer audience

Observed in the feed composer, on desktop web.

- The visibility control under the author name opens "Who can see your post?".
  On 2026-12-31 and 2027-01-01 it listed only Anyone and Connections only, in
  three browsers on one account. To post to a group, open the group's page.
- Earlier in 2026-12 the menu also listed Group, and the notes on groups below
  come from then. They apply only if the option returns. The composer remembered
  the last group posted to, and the button label could still read "Post to Anyone".
  The selected radio option in the open menu is the only reliable readout.
- Hints only: with a group selected the avatar shows a small group badge and
  "Add collaborators" is disabled; with Anyone the avatar is plain and the
  control is enabled.
- Close the menu by selecting the intended option again. Escape can close the
  whole composer.
- Scheduled list entries show a globe icon for Anyone and a people icon for a
  group. A past-due entry with a people icon may be waiting on the group admin.

## Mentions

Type the at-sign and name, wait about three seconds, screenshot the dropdown,
and choose the entry whose headline confirms identity. If results are stale,
Backspace and retype the last letter. Select by dispatching pointer and mouse
events on the `[role=option]` element, then confirm a `span[data-type=mention]`.
A comma directly after a mention can render as "Name , text"; type the body
first, then place the comma, and verify with `innerText`. Names carrying
credentials after a comma break mentions; trim the mention back to the first name.

## Reply popups

New message popups can arrive during typing. Close them before typing, and read
them after the action because they are often new replies worth surfacing.
