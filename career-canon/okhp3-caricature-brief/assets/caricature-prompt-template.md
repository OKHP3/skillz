# Caricature prompt template (v3)

Fill each bracketed field from the user's own facts. Delete any line whose
field is unknown or not requested. Do not replace a placeholder with a guess.

```text
Create a friendly professional caricature illustration.
Format: square 1:1, clean vector style, bright and uncluttered.
Layout: the subject at the center, with the elements below arranged in orbit around them.

Subject: a [ROLE] shown mid-task, expression [EXPRESSION, default: confident and approachable].

Work vignette: show what the subject does, not where. Use these symbols: [ROLE SYMBOLS].
No logos, brand names, product screens, or proprietary interfaces.

Home life (include only if requested): a small, private nod to [FAMILY-AND-PETS NOD, e.g. "family and a dog"].
Use silhouettes or generic figures. No names, no identifying text, and no specific count unless the user supplied one.

Hobby badges: [HOBBY 1], [HOBBY 2], [HOBBY 3], [HOBBY 4 optional], [HOBBY 5 optional]. One simple icon each.

Tagline (include only if supplied): "[TAGLINE]"

Quality rule: if any detail is unknown, simplify rather than fabricate.
```

## Reuse dials

| Dial | Adjust |
|---|---|
| More corporate | Muted palette, business attire, fewer hobby badges |
| More whimsical | Exaggerated proportions, playful props, brighter palette |
| More brand-forward | Use the user's own brand colors and tagline; still no employer marks |
| More private | Drop the home-life nod and keep hobbies generic |
