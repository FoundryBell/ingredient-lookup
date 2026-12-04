# The edit gate

Every edit to the database must pass this gate before it is applied. The
gate exists because a fix made by guessing is worse than the defect it
removes: it looks clean and it is wrong, and nobody can tell afterwards.

## Rules

1. **Evidence or no edit.** An edit is applied only when the replacement
   text is proven by one of:
   - the source's own literal for the same product (a twin record with an
     identical ingredient list in USDA or Open Food Facts),
   - the same field on the same product from the other source,
   - a mechanical decoding of an encoding artifact, where the decoded form
     is attested elsewhere in the same field or file.
2. **Never guess a character.** If a garbled string could be two things,
   restore the source literal or leave the row alone and flag it.
3. **Presence is presence.** A trace ingredient is still in the product.
   Threshold phrases (`CONTAINS 2% OR LESS OF ...`) stay verbatim in the
   ingredient field. Nothing stated is ever dropped or downgraded.
4. **Quarantine, don't delete.** A row that cannot be fixed on evidence is
   moved to the quarantine file with a reason. It is preserved, and it can
   come back if evidence turns up.
5. **Log the whole change.** Every applied edit records the complete old
   text and the complete new text, not a summary.
6. **Re-read cold.** After an edit pass, every edited row is re-read from
   the finished file, and a sample of rejected candidates is re-read too.
   The check is done on the file itself, not on the edit script's output.

`src/edit_gate.py` implements the mechanical checks. The judgement calls
(which evidence rule applies, whether a twin is really a twin) are made by
a person reading the rows, one candidate at a time.
