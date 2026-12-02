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

## Mentions

Type the at-sign and name, wait about three seconds, screenshot the dropdown,
and choose the entry whose headline confirms identity. If results are stale,
Backspace and retype the last letter. Select by dispatching pointer and mouse
events on the `[role=option]` element, then confirm a `span[data-type=mention]`.
A comma directly after a mention can render as "Name , text"; type the body
first, then place the comma, and verify with `innerText`. Names carrying
credentials after a comma break mentions; trim the mention back to the first name.

## Connection requests

- Profiles with Follow as the primary action put Connect under the More menu.
  Other profiles show Connect directly on the top card. Check both.
- The invite control's accessible name reads like "Invite <Name> to connect".
  Suggestion cards on the same page use the same pattern, so require the
  profile heading's name inside that label before clicking. Match with a
  substring test, because names can start with emoji or other symbols.
- When a page tool reports a zero-size viewport, coordinate clicks fail.
  Dispatch the click on the element itself and verify the result in the DOM.
- The Add a note dialog shows a live counter. One account showed 0/200. Trust the
  counter over any documented number.
- Note editor: a contenteditable element inside the dialog. Insert the approved
  text as one operation, then read it back and compare it character for
  character with the approved text before clicking Send.
- Confirmation: a toast reading "Invitation sent," and the profile button changing
  to Pending. A dialog still present after clicking Send means it did not send.
- Withdraw: the Pending control's label offers to withdraw the invitation, then a
  confirm dialog. Use it only to undo a mistake or on the sender's approval.

## Reply popups

New message popups can arrive during typing. Close them before typing, and read
them after the action because they are often new replies worth surfacing.
