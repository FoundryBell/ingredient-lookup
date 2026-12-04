#!/usr/bin/env python
"""Edit gate for the food database (see EDIT-GATE.md).

Usage: edit_gate.py proposals.jsonl
Each line: {"upc": ..., "old": ..., "new": ..., "rule": "R1"|"R2"|"R3"|"R4"|"R5"|"R6",
            "source": "src/branded_food.csv" (R5/R6 only)}
Prints PASS/FAIL per proposal with the reason. Exit code 1 if any FAIL.
No proposal may be applied to the database unless it prints PASS.
"""
import json, re, sys

def lev(a, b):
    if abs(len(a) - len(b)) > 4:
        return 99
    row = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, cb in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (ca != cb))
    return row[len(b)]

def is_label_token(removed):
    """A field-initial label token: short, comma-free, and (allowing the
    source's own misspellings) a form of INGREDIENTS/INGREDIENTES, an
    'Other Ingredients' head, or a ## / ### markdown head."""
    t = removed.strip()
    if not t or len(t) > 34 or ',' in t:
        return False
    if t.startswith('#'):
        return 'ingredient' in t.lower()
    letters = re.sub(r'[^a-zà-ÿ]', '', t.lower())
    if letters.startswith('other'):
        letters = letters[5:]
    return min(lev(letters, 'ingredients'), lev(letters, 'ingredientes'),
               lev(letters, 'ingredient')) <= 3

DECODINGS = [('_x000D_', ' '), ('&NBSP;', ' '), ('&nbsp;', ' '),
             ('&amp;', '&'), ('&quot;', '"'), ('&gt;', '>'), ('&lt;', '<'),
             ('&#39;', "'"), ('&apos;', "'")]

def apply_decodings(s):
    for a, b in DECODINGS:
        s = s.replace(a, b)
    return s

def check_r1(old, new):
    if len(old) <= len(new) or not old.endswith(new):
        return False, 'new is not old-minus-a-head-token'
    removed = old[:len(old) - len(new)]
    if is_label_token(removed):
        return True, f'head token {removed!r} only'
    return False, f'removed head {removed!r} is not a label token'

def check_r2(old, new):
    if apply_decodings(old) == new:
        return True, 'only closed-list decodings applied'
    return False, 'difference is not explained by the closed decoding list'

def check_r3(old, new):
    if new and new in old:
        return True, 'contiguous substring of old (segment choice still requires a personal full read)'
    return False, 'new is not a contiguous substring of old'

def check_r4(old, new, upc):
    for line in open('fix_log.jsonl'):
        e = json.loads(line)
        if e.get('upc') == upc and e.get('old') == new:
            return True, 'restores a previously logged old field'
    return False, 'new does not match any logged old field for this UPC'

_source_cache = {}
def source_text(path):
    if path not in _source_cache:
        if path.endswith('.gz'):
            import gzip
            with gzip.open(path, 'rt', encoding='utf-8', errors='replace') as f:
                _source_cache[path] = f.read()
        else:
            with open(path, encoding='utf-8', errors='replace') as f:
                _source_cache[path] = f.read()
    return _source_cache[path]

def check_r5(old, new, source):
    if not source:
        return False, 'R5 requires a named source file'
    if new in source_text(source):
        return True, f'new is byte-identical to text in {source} (same-GTIN record must be cited in the log entry)'
    return False, 'new not found verbatim in the named source'

def check_r6(old, new, source):
    if not source:
        return False, 'R6 requires the source file holding the identical-list twin'
    m = list(re.finditer(r'_x[0-9A-Fa-f]{4}_', old))
    if len(m) != 1:
        return False, 'R6 covers exactly one artifact occurrence'
    i = m[0].start()
    # new must be old with only that occurrence replaced
    tail_old, tail_new = old[m[0].end():], None
    if not new.startswith(old[:i]):
        return False, 'text before the artifact differs'
    rest = new[i:]
    if not rest.endswith(tail_old):
        return False, 'text after the artifact differs'
    repl = rest[:len(rest) - len(tail_old)] if tail_old else rest
    if not repl or len(repl) > 4:
        return False, f'replacement {repl!r} is not a short slot rendering'
    # twin proof: the identical list, with the slot rendered as in new, must
    # appear in the source as ONE contiguous string spanning the slot
    # (60 chars each side). Separate left/right matches prove nothing.
    left = new[max(0, i - 60):i]
    right = new[i + len(repl):i + len(repl) + 60]
    joined = left + repl + right
    txt = source_text(source)
    if joined in txt:
        return True, f'identical-list twin in {source} renders the slot as {repl!r}'
    return False, 'no identical-list twin found in the named source'

MOJIBAKE_SIGNATURES = ['Ã', 'â€', 'Â ', 'Â ', 'ðŸ', '�']

def _mojibake_reversal(s):
    """The one admissible reversal: encode back under cp1252 (or Latin-1
    where actual C1 controls are present), then strict-decode as UTF-8.
    Returns the reversed string, or None when any step is lossy/impossible."""
    enc = 'latin-1' if any('\x80' <= ch <= '\x9f' for ch in s) else 'cp1252'
    try:
        raw = s.encode(enc)
    except (UnicodeEncodeError, LookupError):
        return None
    try:
        return raw.decode('utf-8')
    except UnicodeDecodeError:
        return None

def check_r7(old, new):
    if '�' in old:
        return False, 'U+FFFD present — reversal unprovable, row excluded from R7'
    if old == new:
        return False, 'no change proposed'
    rev = _mojibake_reversal(old)
    if rev is None:
        return False, 'encode-back/strict-decode round trip fails — reversal not provable'
    if rev != new:
        return False, 'proposed new is not the exact round-trip reversal of old'
    if any(sig in new for sig in MOJIBAKE_SIGNATURES):
        return False, 'result still carries a mojibake signature (double-encoded fields default to no-change)'
    rev2 = _mojibake_reversal(new)
    if rev2 is not None and rev2 != new:
        return False, 'result is itself reversible — double-encoded, defaults to no-change'
    return True, 'byte-exact single-step mojibake reversal, idempotent, no residual signature (coherence read still required)'

SEGMENT_TARGETS = {'allergens', 'may_contain', 'facility', 'other_information'}

def _remove_segment(s, seg):
    """Remove the first occurrence of seg from s, then repair ONLY the join
    point with the closed cleanup table. Returns the result, or None when
    the join cannot be repaired by the table."""
    i = s.find(seg)
    if i < 0:
        return None
    s = s[:i] + s[i + len(seg):]
    p = i  # join point
    changed = True
    while changed:
        changed = False
        if s[p:p + 2] == ', ' and p >= 2 and s[p - 2:p] == ', ':
            s = s[:p] + s[p + 2:]; changed = True; continue
        if s[p:p + 2] == '; ' and p >= 2 and s[p - 2:p] == '; ':
            s = s[:p] + s[p + 2:]; changed = True; continue
        if 0 < p < len(s) and s[p - 1] == ',' and s[p] == ',':
            s = s[:p] + s[p + 1:]; changed = True; continue
        if p == len(s) and p >= 2 and s[p - 2:p] in (', ', '; '):
            s = s[:p - 2]; p -= 2; changed = True; continue
        if p == len(s) and p >= 1 and s[p - 1] == ',':
            s = s[:p - 1]; p -= 1; changed = True; continue
        if p == 0 and s[:2] in (', ', '; '):
            s = s[2:]; changed = True; continue
        if p == 0 and s[:1] == ',':
            s = s[1:]; changed = True; continue
        if 0 < p < len(s) and s[p - 1] == ' ' and s[p] == ',':
            s = s[:p - 1] + s[p:]; p -= 1; changed = True; continue
        if 0 < p < len(s) and s[p - 1] == ' ' and s[p] == ' ':
            s = s[:p] + s[p + 1:]; changed = True; continue
        if 0 < p < len(s) and s[p - 1] == ' ' and s[p] == '.':
            s = s[:p - 1] + s[p:]; p -= 1; changed = True; continue
        if s.startswith(' '):
            s = s[1:]; p = max(0, p - 1); changed = True; continue
        if s.endswith(' ') and p >= len(s) - 1:
            s = s[:-1]; changed = True; continue
    return s

def check_r8(old, new, moves):
    if not moves:
        return False, 'R8 requires at least one segment move'
    cur = old
    for mv in moves:
        seg, tgt = mv.get('segment', ''), mv.get('target')
        if tgt not in SEGMENT_TARGETS:
            return False, f'target {tgt!r} is not one of the four destination fields'
        if not seg or seg not in cur:
            return False, f'segment {seg[:40]!r} is not an exact substring of the field at its move step'
        cur = _remove_segment(cur, seg)
        if cur is None:
            return False, f'join after removing {seg[:40]!r} cannot be repaired by the closed cleanup table'
    if cur != new:
        return False, 'removing the moved segments does not reproduce the proposed new field byte-exactly'
    return True, f'{len(moves)} segment(s) moved verbatim; kept text reproduced byte-exactly'

def gate(p):
    rule = p.get('rule')
    old, new, upc = p['old'], p['new'], p.get('upc')
    if rule == 'R1': return check_r1(old, new)
    if rule == 'R2': return check_r2(old, new)
    if rule == 'R3': return check_r3(old, new)
    if rule == 'R4': return check_r4(old, new, upc)
    if rule == 'R5': return check_r5(old, new, p.get('source'))
    if rule == 'R6': return check_r6(old, new, p.get('source'))
    if rule == 'R7': return check_r7(old, new)
    if rule == 'R8': return check_r8(old, new, p.get('moves'))
    return False, f'unknown rule {rule!r} — no rule, no edit'

def main():
    path = sys.argv[1]
    bad = 0
    with open(path) as f:
        for line in f:
            if not line.strip():
                continue
            p = json.loads(line)
            ok, why = gate(p)
            print(('PASS' if ok else 'FAIL'), p.get('rule'), p.get('upc'), '—', why)
            bad += 0 if ok else 1
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
