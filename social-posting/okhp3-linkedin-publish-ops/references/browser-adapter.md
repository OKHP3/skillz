# Browser adapter (operator mode)

Host adapter for an agent browser tool that can read the DOM, find elements by
accessible name, click by element reference, and type into a focused editor in
the user's signed-in session. The core skill never depends on it; when any
check below fails, fall back to the manual handoff.

## Public artifact boundary

Identity-agnostic. Labels are platform interface text, not account data.

## Freshness

| Field | Value |
|---|---|
| `observed_on` | 2026-11-09 |
| `ui_locale` | en-US, desktop web |
| `audience_menu_observed_on` | 2027-01-01, same locale, three desktop browsers on one account |
| `revalidate_after` | 2027-02-01 |

Past `revalidate_after`, run every expected-label precheck before acting and
record the result. A missing label is a stop, not a guess.

## Rules for every step

1. **Precheck the label.** Find the control by its accessible name before
   using it (for example the composer's contenteditable textbox, a comment
   textbox named "Text editor for creating comment", or the "Schedule",
   "Comment", "Modify schedule", and "Delete post" controls). If it is absent,
   stop and hand off.
2. **Click by reference, not coordinates.** Emulated viewports and screenshot
   scaling can make a coordinate land on a different element. If only a
   coordinate is available, take a fresh screenshot at the current viewport
   first.
3. **Clear fields by selecting, not by counting.** Focus the field, select all
   (or use the DOM to select its contents), delete, type, then read the value
   back. Never rely on a fixed number of Backspace presses.
4. **Read back before confirming.** Compare editor `innerText` with the bundle
   text, the dialog's "posting at" text with the bundle schedule, and the
   visibility menu's selected option with the bundle audience.
5. **Verify after acting** from the DOM: the scheduled list, the post body, or
   the rendered comment's full text (expand "more" or read the node's text).

## Composer

- Type each paragraph, then press Enter twice. Pasting into the editor can drop
  apostrophes and paragraph breaks; typed text keeps them.
- To replace all text in an existing editor: select the editor's contents
  through the DOM, press Backspace, then type. Read back the result.
- Typing a hashtag or `@` opens a suggestion list. Finish the token with a
  space and check the read-back so a suggestion did not replace it.

## Audience (who can see the post)

- As of 2027-01-01 the menu lists only Anyone and Connections only. A group is
  not a choice here. Open the group's page to post to it, and never pick
  another audience as a stand-in. The group notes below were observed earlier
  in 2026-12 and apply only if the menu lists Group again.
- The visibility control sits under the author name. Its label can be wrong:
  observed 2026-12, it read "Post to Anyone" while the menu had the last-used
  group selected. Open the menu and read the selected radio option. Close the
  menu by selecting the intended option again, not with Escape, which can
  close the composer.
- Signs a group is selected: the avatar carries a small group badge and
  "Add collaborators" is disabled. Signs of Anyone: a plain avatar and an
  enabled "Add collaborators". Use these only as hints; the menu is the proof.
- On a scheduled post that has media, opening the menu asks to remove the
  media first. Cancel if you are only checking. To change the audience of a
  post with images or video, remove the media, set the audience, confirm it,
  re-attach the same files and alt text, read the text back, then save. Never
  remove a document this way: a scheduled post cannot take it back. Recreate
  the post with the new audience and the document, verify it, then delete the
  old copy only with separate approval.
- In the scheduled list, a globe icon marks Anyone and a people icon marks a
  group.

## Feed post with an image

- Attach the image first, then type. The page creates its file input only
  when **Media** is activated, which normally opens the operating system's
  picker. A page script that intercepts the file input's click, keeps the
  input in the page, and skips the picker lets a browser tool's file-upload
  action target it. If the browser tool has no upload action (some embedded
  browser panes do not), use a browser tool that has one or hand the step to
  the user.
- Add alt text in the image editor (the "Alternative text" control) before
  selecting **Next**.

## Document attach

- Open the composer's more (+) menu, then the document option. The file picker
  belongs to the operating system: ask the user to choose `<DOCUMENT_PATH>`,
  then type the document title and select Done.
- A scheduled post cannot take a document. Recreate it (Step 3 approvals
  apply), verify the new entry, then ask before deleting the old one.

## Group posts with images

- Group posts go out live. Observed 2027-01-01: the group page's composer has
  no clock icon. At the planned time, confirm the user is present and still
  wants the post, check the group's feed and the account's recent activity for
  an existing copy, then post once.
- Open the composer from the group page (see the group composer notes in
  `okhp3-linkedin-browser-ops`) and confirm the dialog names the group.
- Attach media before typing. Observed 2026-12: attaching or re-attaching an
  image after typing can restore an earlier draft state and silently drop
  text. If media changes after text exists, read the full editor text back and
  repair it before posting.
- Upload images only when the browser tool has a file-upload action for a
  file input and the file is one the user approved. The page may create the
  input only when **Add media** is activated, and activating it normally opens
  the operating system's picker. A page script can capture the created input
  so the upload action can target it without the picker. If the tool has no
  upload action, hand the step to the user.
- Upload all images of a set in one selection. Adding one later inserts it
  after the selected thumbnail, which can scramble the order.
- After **Post**, read the toast: "Post successful" means live; "submitted to
  the group admin for approval" means pending. Record which.

## Scheduling

- Feed posts only, unless the audience menu lists groups again. A bundle that
  pairs a group with a schedule goes back to the user (Step 1).
- Confirm the audience first (see Audience). Then the clock icon and the date
  and time fields. Use the field's own format (it
  can be locale-dependent; en-US showed `mm/dd/yyyy` and `h:mm AM`). Close any
  open time list by moving focus, then read the "posting at" line.
- Scheduled list: composer, clock icon, the "Scheduled" tab. Each entry's
  "..." menu offers Post now, Modify schedule, Edit post, and Delete post.
  Each entry also shows an **Edit post** link.
- Right after scheduling, the list can still show the old count. Reload the
  page and reopen the list before deciding an entry is missing. Never
  reschedule to "fix" a missing entry until the reloaded list proves it.

## First comment

- Open the comment box under the live post, focus the comment editor by
  reference, and type. Use Shift+Enter twice between paragraphs; plain Enter
  submits.
- Before submitting, read the editor's `innerText` and compare it with the
  bundle. Find the submit button inside the same comment form, not the post's
  action bar, which also has a button named "Comment".
- After submitting, confirm exactly one new comment by the account with the
  full text. If the result is unclear, check the page or the account's
  comments activity before any retry.

## Pop-ups and interruptions

- Close a messaging window or prompt that covers the target with its close
  control. Never accept anything inside it.
- If the page shows a sign-in screen, a verification challenge, or a
  CAPTCHA, stop and hand back to the user.
- If an operating-system dialog appears, stop; it can block the page until the
  user dismisses it.
