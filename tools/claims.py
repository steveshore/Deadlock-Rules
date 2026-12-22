"""Claim check for the review of the Deadlock rewrite (REVIEW_DESIGN.md, step 2).

Reads the facts the texts state about DEADLOCK.exe v1.31 and compares each with the exe and the
listing. Sources: the rules spec (spec.txt, place = block id), the UI doc (ui.txt, place = block
id), the tracker (inventory.tsv, the address and notes columns, place = row number),
exe_facts.md (place = line number) and the routine files' prose (What it does, How it is used;
place = file name and line). The pseudocode lines' own address citations are checked by
pseudocode.py --check and are left out here.

Kinds of claim:
  address  a hex number the text uses as an address of the exe (in the image; not after `+`,
           `offset`, `said`, `not`, `near` and the like, not before `..` or `inside`): an
           address in the code section must be an instruction start of a scanned routine
           (scan_all over the tracker's Function rows), a jump table, data inside a routine's
           range, the relocated 4-byte address operand of an instruction (lists of the places
           that hold an address cite those), padding between routines, or an instruction start
           of code.asm (a warning); the end of a range 0xA-0xB may also be an instruction end or
           its last byte. An address in a data section is accepted; one in no section is a
           difference. After `routine`, `procedure` or `proc` the address must be a routine
           start; after `call` or `calls` a routine start or a call instruction.
           Numbers after `=`, `value`, `bit`, `mask`, `flag`, `id`, `message` and the like, a range
           in round numbers or with neither end on an instruction boundary (a byte window), and an
           address that is a code.asm instruction start in a text speaking of code.asm are never
           a difference: when they are no address they are not checkable.
  call     `0xA calls 0xB[, 0xC]`, `0xA (calls 0xB)`, `0xA (call 0xB)`, `0xA, which calls 0xB`,
           `0xA calls 0xB at 0xS`, `0xB called by|called from|run by 0xA[, 0xC]`, `0xB callers
           0xA, 0xC`, `0xB (from 0xA)`, and in the tracker notes of a Function row and in a
           routine file `Called by ...`, `Run by ...`, `Callers ...`, `calls ...` at the start of a
           clause (the row's or the file's routine is the callee or the caller); `0xA reads|writes
           0xB`. The routine holding 0xA (its start or any instruction) must call or jump to 0xB
           (or to the routine holding the instruction 0xB) or refer to it; the texts' shorthand
           `0xA calls 0xB` / `0xA (call 0xB)` with 0xB a call site of 0xA, or the call right after
           the argument pushes at 0xA, also agrees. For reads and writes a reference up to 256
           bytes below 0xB is accepted when the text names a field (`+0x..`, field, record,
           entry, slot, table, `[`). A caller with indirect calls that has no direct call of the
           callee, and a reader that refers to no fixed data address, are not checkable.
  value    a quoted text beside its address (`"Text" (0xA)`, `0xA 'Text'`, `0xA: "Text"`):
           the Windows-1252 text at 0xA, the text a pointer at 0xA points to, or an entry of the
           pointer table at 0xA must begin with the quote (`...`, `..` and `…` match anything;
           runs of spaces count as one; printf fields match `<name>`, `n` or the same field); a
           quote that ends a text whose start an earlier quote of the same block gives agrees;
           when 0xA is code, a text the routine refers to must match (else not checkable).
           `0xA = N` with `in the file` in its clause, `0xA (N in the file)`, `0xA holds N in the
           file`, `0xA-0xB hold N in the file`: the 1-, 2- or 4-byte value at 0xA (each 4-byte
           value of the range) equals N. `the dword N at 0xA`, `byte 0xA = N` and the like: the
           value of that size. `table 0xA = n, n, ...`: the table's 1-, 2- or 4-byte values.
           `push N at 0xA`, `cmp reg, N at 0xA`, `push N (0xA)` and the like: the instruction at
           0xA (in the range 0xA-0xB, in the routine 0xA, or among the argument pushes before the
           call 0xA) has that mnemonic and that operand.
  id       rule ids F<n>.<n> and U<n>.<n> exist (spec_index.tsv, the ids that open spec and UI
           doc lines); block ids `.123456` and `mghqw6rscwp.123` exist (the [id] of each line of
           spec.txt and ui.txt, spec_index.tsv); tracker rows (`tracker row 1180`, `Tracker rev N:
           rows 925, 931`, `same ... as row 83`) exist; a routine name of routines.tsv or
           names.lock written beside an address (`Name 0xA`, `0xA Name`) is the routine there
           (0xA its start, an instruction of it, or a call of it). A rule that starts inside a
           block and has no spec_index.tsv row agrees, with a warning.
Each claim is agrees, difference or not checkable (counted, not printed).
Forms left out as too loose: `0xA = N` without `in the file` (mostly a condition or a store
while the game runs), `0xA -> 0xB` (data flow and calls alike), `N-byte records xM` (no bytes to
compare), and `0xA calls 0xB` when 0xA is not right before the verb.

Run (from rewrite\\tools, or from anywhere with --tools rewrite\\tools):
  python -I -X utf8 claims.py --check --exe DEADLOCK.exe --asm code.asm --spec spec.txt
      --ui ui.txt --spec-index spec_index.tsv --inventory inventory.tsv --facts exe_facts.md
      --pseudocode ..\\pseudocode [--tools DIR] [--out claims.tsv]
      [--spec-xml spec_doc.xml] [--exceptions ..\\review\\claims_exceptions.tsv]
      [--source spec|ui|tracker|facts|pseudocode] [--kind address|call|value|id]
Prints `DIFF <source> <place> <kind>: <what the text says> / <what the exe has>` per difference,
then `N differences, M warnings; claims checked: ...`. Exit 1 on any difference.
--spec-xml (session 175): the ids of spec_doc.xml (table cell paragraphs and text runs, which spec.txt
does not show) count as existing spec blocks.
--exceptions (session 175): a TSV (source, place, kind, claim, reason) of differences read by hand and
kept (a byte-level remark, a statement that a data file names a wrong address, a write through a
computed pointer); each is counted as an exception, and an exception that no longer matches a
difference is itself a difference (stale exception).
An unknown block id in exe_facts.md is a warning, not a difference: exe_facts.md is a dated log
whose old lines cite blocks of their time (session 175).
Needs the Python package capstone (through pseudocode.py, which it imports).
"""
import argparse
import bisect
import collections
import glob
import os
import re
import struct
import sys
import time

SOURCES = ('spec', 'ui', 'tracker', 'facts', 'pseudocode')
KINDS = ('address', 'call', 'value', 'id')
AGREES, DIFFERENCE, NOT_CHECKABLE = 'agrees', 'difference', 'not checkable'
FIELD_TOLERANCE = 256        # bytes below a named address that a record or table reference may start

HEX = r'0x[0-9a-fA-F]+'
HEX_RX = re.compile(r'(?<![0-9A-Za-z_])(0x[0-9a-fA-F]+)(?![0-9A-Za-z_])')
RANGE_RX = re.compile(r'(?<![0-9A-Za-z_])(0x[0-9a-fA-F]+)\s?[-–]\s?(0x[0-9a-fA-F]+)(?![0-9A-Za-z_])')
PLAIN_NUMBER = r'-?(?:0x[0-9a-fA-F]+|\d+)'
NUMBER = r'-?(?:0x[0-9a-fA-F]+|\d{1,3}(?:,\d{3})+(?!\d)|\d+)'     # 1,000 is one number; `0, 1` two


def import_pseudocode(tools):
    """pseudocode.py from --tools or from this script's own folder."""
    here = os.path.dirname(os.path.abspath(__file__))
    for p in (here, tools):
        if p and os.path.abspath(p) not in sys.path:
            sys.path.insert(0, os.path.abspath(p))
    sys.dont_write_bytecode = True
    import pseudocode
    return pseudocode


def number(text):
    t = text.replace(',', '')
    neg = t.startswith('-')
    t = t.lstrip('-')
    v = int(t, 16) if t.lower().startswith('0x') else int(t)
    return -v if neg else v


def hexa(v):
    return '0x%x' % v


# ---------------------------------------------------------------- the exe and its scan

class Exe:
    def __init__(self, P, a):
        self.P = P
        pe = self.pe = P.PE(a.exe)
        if not pe.sha.startswith(P.EXE_SHA):
            raise SystemExit('not DEADLOCK.exe v1.31 (sha256 %s)' % pe.sha)
        self.image_end = max(s[1] + max(s[2], s[4]) for s in pe.sections)
        self.first_section = min(s[1] for s in pe.sections)
        inv = P.load_inventory(a.inventory)
        self.starts = {int(r['address'], 16) for r in inv if r['layer'] == '7 Functions'}
        self.routines = P.scan_all(pe, self.starts)
        self.asm_starts, _ = P.read_asm(a.asm)
        self.names = {}                       # routine start -> name
        rows = P.read_tsv(os.path.join(a.pseudocode, 'routines.tsv'))
        for s, row in rows.items():
            if row.get('Name'):
                self.names[s] = row['Name']
        for s, n in P.load_lock(os.path.join(a.pseudocode, 'names.lock')).items():
            self.names.setdefault(s, n)
        self.by_name = collections.defaultdict(set)
        for s, n in self.names.items():
            self.by_name[n].add(s)
        self.insn = {}                        # instruction start -> (size, mnemonic, operands)
        self.insn_owner = collections.defaultdict(set)
        self.tables = []                      # (low, high, routine)
        self.calls = collections.defaultdict(set)      # routine -> direct call, jump, fall targets
        self.call_sites = collections.defaultdict(set)  # site -> targets
        self.indirect = set()                 # routines with an indirect call or jump
        self.refs = collections.defaultdict(set)       # routine -> referred values
        self.site_refs = collections.defaultdict(set)  # site -> referred values
        pieces = []
        for s, r in self.routines.items():
            for x, ins in r.insns.items():
                self.insn[x] = ins
                self.insn_owner[x].add(s)
            for t, n, k in r.tables:
                self.tables.append((t, t + n, s))
            for site, k, t in r.calls:
                if k in ('call', 'jmp', 'fall'):
                    self.calls[s].add(t)
                    self.call_sites[site].add(t)
                elif k == 'indirect':
                    self.indirect.add(s)
            for site, v in P.data_refs(pe, r):
                self.refs[s].add(v)
                self.site_refs[site].add(v)
            for site, v in r.refs:
                self.refs[s].add(v)
                self.site_refs[site].add(v)
            for site, (size, m, ops) in r.insns.items():      # immediates and displacements
                for mm in re.finditer(r'0x[0-9a-f]+', ops):
                    v = int(mm.group(0), 16)
                    if pe.base <= v < self.image_end:
                        self.refs[s].add(v)
                        self.site_refs[site].add(v)
            for lo, hi in r.pieces:
                pieces.append((lo, hi, s))
            if hasattr(r, 'data_tail'):
                self.tables.append((r.data_tail[0], r.data_tail[1], s))
        pieces.sort()
        self.pieces = pieces
        self.piece_lo = [p[0] for p in pieces]
        self.insn_sorted = sorted(self.insn)
        self.insn_ends = {x + ins[0] for x, ins in self.insn.items()}
        self.table_ends = {hi for lo, hi, s in self.tables}
        self.piece_ends = {hi for lo, hi, s in pieces}

    # -- places
    def section(self, v):
        return self.pe.section_of(v)

    def in_image(self, v):
        return self.pe.base <= v < self.image_end

    def is_code(self, v):
        return self.section(v) == 'CODE'

    def piece_holders(self, v):
        out = set()
        i = bisect.bisect_right(self.piece_lo, v)
        for lo, hi, s in self.pieces[max(0, i - 40):i]:
            if lo <= v < hi:
                out.add(s)
        return out

    def holders(self, v):
        """Routines whose start, instruction, table or range holds v."""
        if v in self.starts:
            return {v}
        if v in self.insn_owner:
            return set(self.insn_owner[v])
        out = {s for lo, hi, s in self.tables if lo <= v < hi}
        return out or self.piece_holders(v)

    def covering_insn(self, v):
        i = bisect.bisect_right(self.insn_sorted, v) - 1
        if i >= 0:
            x = self.insn_sorted[i]
            if x < v < x + self.insn[x][0]:
                return x
        return None

    def rname(self, s):
        n = self.names.get(s)
        return '%s %s' % (hexa(s), n) if n else hexa(s)

    def insn_text(self, x):
        """The instruction in Capstone's form, with the operand sizes in full words."""
        size, m, ops = self.insn[x]
        for k, w in (('qword ptr ', '8-byte '), ('dword ptr ', '4-byte '), ('word ptr ', '2-byte '),
                     ('byte ptr ', '1-byte ')):
            ops = ops.replace(k, w)
        return ('%s %s' % (m, ops)).strip()

    # -- bytes
    def file_bytes(self, v, n):
        o = self.pe.off(v)
        if o is None:
            return None
        sec = [s for s in self.pe.sections if s[1] <= v < s[1] + s[4]]
        if not sec or v + n > sec[0][1] + sec[0][4]:
            return None
        return self.pe.data[o:o + n]

    def text_at(self, v):
        """The NUL-terminated Windows-1252 text at v, or None when the bytes are no text."""
        b = self.file_bytes(v, 1)
        if b is None:
            return None
        o = self.pe.off(v)
        end = self.pe.data.find(b'\0', o, o + 1024)
        if end < 0:
            return None
        raw = self.pe.data[o:end]
        if not raw or not all(c >= 32 or c in (9, 10, 13) for c in raw) or any(c == 127 for c in raw):
            return None
        ascii_ = sum(1 for c in raw if 32 <= c < 127 or c in (9, 10, 13))
        if ascii_ < 0.8 * len(raw) or not any(chr(c).isalnum() or chr(c) in ' %' for c in raw if c < 127):
            return None
        return raw.decode('cp1252', errors='replace')

    def pointer_table_texts(self, v, limit=32):
        """(entry address, text address, text) of the relocated text pointers from v on."""
        out = []
        for k in range(limit):
            p, s = self.pointer_text(v + 4 * k)
            if s is None:
                break
            out.append((v + 4 * k, p, s))
        return out

    def pointer_text(self, v):
        """Text that a relocated pointer at v points to."""
        if v in self.pe.relocs:
            t = self.pe.dword(v)
            if self.in_image(t) and not self.is_code(t):
                return t, self.text_at(t)
        return None, None


def doc_form(s):
    return s.replace('\r', '\\r').replace('\n', '\\n').replace('\t', '\\t')


PRINTF_RX = re.compile(r'%[-+ 0#]*(?:\d+|\*)?(?:\.\d+)?[lhL]?[diouxXcsfeEgGp]')
PLACEHOLDER = '\x01'


def quote_pattern(q, s):
    """(pattern of the quote, the exe text) in one comparable form: runs of spaces and tabs count as
    one space; a printf field of the exe (%d, %s, %+d) matches a placeholder of the doc (<name>, n,
    %d); `...` and `…` in the quote match anything."""
    s = re.sub(r'[ \t]+', ' ', s)
    s = PRINTF_RX.sub(PLACEHOLDER, doc_form(s).replace('’', "'")).replace('%%', '%')
    q = q.strip().replace('’', "'").replace('‘', "'").replace('\\t', ' ')
    q = re.sub(r' +', ' ', q)
    if not q:
        return None, s
    q = PRINTF_RX.sub(PLACEHOLDER, q)
    q = re.sub(r'<[^<>]{1,40}>', PLACEHOLDER, q)
    q = re.sub(r'(?<![A-Za-z\\])[+]?n(?![A-Za-z])', PLACEHOLDER, q)
    q = q.replace('%%', '%')
    parts = re.split(r'\s?(?:\.{2,3}|…)\s?', q)
    return '.*'.join(re.escape(p) for p in parts), s


def quote_matches(q, s):
    """The quote is the whole text or its beginning."""
    p, s = quote_pattern(q, s)
    return p is not None and re.match(p, s, re.S) is not None


def quote_ends(q, s):
    """The quote is the end of the text."""
    p, s = quote_pattern(q, s)
    return p is not None and re.search('(?:' + p + r')\.?$', s, re.S) is not None


def quote_inside(q, s):
    """The quote stands inside the text (not at its start): a wording matter, still a difference."""
    q = q.strip().strip('.…').strip()
    return len(q) >= 3 and q in doc_form(s)


# ---------------------------------------------------------------- the texts

class Unit:
    """One piece of text with its source, place and the routine it is about (or None)."""
    __slots__ = ('source', 'place', 'text', 'subject', 'column')

    def __init__(self, source, place, text, subject=None, column=None):
        self.source, self.place, self.text, self.subject, self.column = source, place, text, subject, column


def load_doc(path, source, id_rx):
    units, ids = [], set()
    with open(path, encoding='utf8') as f:
        lines = f.read().split('\n')
    for ln in lines[1:]:
        m = re.match(r'^(?:#+ )?\[(%s)\] ?(.*)$' % id_rx, ln)
        if m:
            ids.add(m.group(1))
            units.append(Unit(source, m.group(1), m.group(2)))
            continue
        for mm in re.finditer(r'\{table (%s)\}' % id_rx, ln):
            ids.add(mm.group(1))
    return units, ids


def load_tracker(P, path):
    units, rows = [], {}
    for r in P.load_inventory(path):
        if not r.get('row', '').strip().isdigit():
            continue
        n = int(r['row'])
        rows[n] = r
        a = r['address'].strip()
        subj = int(a, 16) if r['layer'] == '7 Functions' and re.match(r'^0x[0-9a-f]+$', a) else None
        if a:
            units.append(Unit('tracker', 'row %d address' % n, a, subj, 'address'))
        if r['notes'].strip():
            units.append(Unit('tracker', 'row %d' % n, r['notes'], subj, 'notes'))
    return units, rows


def load_facts(path):
    units = []
    with open(path, encoding='utf8') as f:
        for i, ln in enumerate(f, 1):
            ln = ln.rstrip('\n')
            if ln.strip():
                units.append(Unit('facts', 'line %d' % i, ln))
    return units


def load_prose(pdir):
    units = []
    for p in sorted(glob.glob(os.path.join(pdir, '*', '0x*.md'))):
        fn = os.path.basename(p)
        m = re.match(r'^(0x[0-9a-f]+)_', fn)
        if not m:
            continue
        subj = int(m.group(1), 16)
        sec = None
        with open(p, encoding='utf8') as f:
            for i, ln in enumerate(f, 1):
                ln = ln.rstrip('\n')
                if ln.startswith('## '):
                    sec = ln[3:].strip()
                    continue
                if sec in ('What it does', 'How it is used') and ln.strip():
                    units.append(Unit('pseudocode', '%s line %d' % (fn, i), ln, subj))
    return units


# ---------------------------------------------------------------- the checker

class Checker:
    def __init__(self, exe, ids):
        self.x = exe
        self.ids = ids
        self.results = []          # (source, place, kind, claim, result, detail)
        self.warnings = []
        self.seen = set()

    def add(self, u, kind, claim, result, detail=''):
        key = (u.source, u.place, kind, claim)
        if key in self.seen:
            return
        self.seen.add(key)
        self.results.append((u.source, u.place, kind, claim, result, detail))

    # ------------------------------------------------ addresses
    def address_result(self, v, end=False, want=None):
        """(result, detail) for v used as an address. want: 'routine' or 'call'."""
        x = self.x
        if not x.in_image(v):
            return NOT_CHECKABLE, 'outside the image'
        sec = x.section(v)
        if sec is None:
            if v == x.pe.base:
                return AGREES, 'the image base (start of the file header)'
            if end and any(v == s[1] + max(s[2], s[4]) for s in x.pe.sections):
                return AGREES, 'the end of a section'
            if v < x.first_section:
                return DIFFERENCE, 'in the file header, in no section'
            return DIFFERENCE, 'in no section of the image'
        if end and v == x.pe.code_hi:
            return AGREES, 'the end of the code bytes in the file'
        if sec != 'CODE':
            return AGREES, 'in the %s section' % sec
        if want == 'routine':
            if v in x.starts:
                return AGREES, 'routine start %s' % x.rname(v)
            if v in x.insn:
                return DIFFERENCE, 'an instruction of %s (%s), not a routine start' % (
                    ', '.join(x.rname(s) for s in sorted(x.insn_owner[v])), x.insn_text(v))
        if want == 'call':
            if v in x.starts:
                return AGREES, 'routine start %s' % x.rname(v)
            if v in x.insn:
                if x.insn[v][1] == 'call':
                    return AGREES, 'call instruction of %s' % ', '.join(x.rname(s) for s in sorted(x.insn_owner[v]))
                return DIFFERENCE, 'an instruction of %s (%s), neither a routine start nor a call' % (
                    ', '.join(x.rname(s) for s in sorted(x.insn_owner[v])), x.insn_text(v))
        if v in x.insn:
            return AGREES, 'instruction of %s' % ', '.join(x.rname(s) for s in sorted(x.insn_owner[v]))
        if end and (v in x.insn_ends or v in x.table_ends or v in x.piece_ends):
            return AGREES, 'end of an instruction, table or routine'
        if end and (v + 1 in x.insn_ends or v + 1 in x.table_ends or v + 1 in x.piece_ends):
            return AGREES, 'last byte of an instruction, table or routine'
        for lo, hi, s in x.tables:
            if lo <= v < hi:
                return AGREES, 'table or data of %s' % x.rname(s)
        c = x.covering_insn(v)
        if c is not None and v in x.pe.relocs:
            # lists of the places that hold an address cite the relocated operand
            return AGREES, 'the relocated 4-byte address operand of the instruction %s (%s) of %s' % (
                hexa(c), x.insn_text(c), ', '.join(x.rname(s) for s in sorted(x.insn_owner[c])))
        if c is not None:
            return DIFFERENCE, 'inside the instruction %s (%s) of %s' % (
                hexa(c), x.insn_text(c), ', '.join(x.rname(s) for s in sorted(x.insn_owner[c])))
        if v in x.asm_starts:
            return AGREES, 'instruction start in code.asm (not reached by the scan)'
        h = x.piece_holders(v)
        if h:
            return AGREES, 'data inside the range of %s' % ', '.join(x.rname(s) for s in sorted(h))
        b = x.file_bytes(v, 1)
        if b is not None and b[0] in x.P.PAD:
            return AGREES, 'padding between routines (byte %02x)' % b[0]
        return DIFFERENCE, 'in the code section but in no routine and no code.asm instruction'

    WEAK_BEFORE = re.compile(
        r'(?:=|≠|<|>|≥|≤|\bvalues?|\bbits?|\bmask|\bflags?|\bid|\bWM_\w*|\bmessages?|\bmsg|\bseed|'
        r'\bxor|&|\||\^|\bconstant|\bmagic|\bversion|\boffset|\bsize|\bcount|×|\*|÷|/|\bis|\bbecomes|'
        r'\bsets? (?:it )?to|\bset to|\bbecomes|\bequals?|\bnumber|\bcode|\bcolou?r|\bkey)\s*$')
    SKIP_BEFORE = re.compile(r'(?:\+|\+\s|\bfile offset\s|\boffset\s|\bRVA\s|\bat file\s|'
                             # a corrected old value (`UI .99368 said 0x438700`, `not 0x459271`)
                             r'\bsaid\s|\bnot\s|\bwas\s|\bwere\s|\binstead of\s|\bformerly\s|'
                             # an approximate place
                             r'\bnear\s|\baround\s|\babout\s|\bapproximately\s|~\s?)$')
    SKIP_AFTER = re.compile(r'^(?:\.\.(?!\.?\s?0x)|\s(?:inside|is inside)\b)')

    def addresses(self, u):
        t = u.text
        ranges = {}
        rounded = set()
        for m in RANGE_RX.finditer(t):
            lo, hi = int(m.group(1), 16), int(m.group(2), 16)
            if lo <= hi:
                ranges[m.start(2)] = True
                if lo % 16 == 0 and (hi % 16 == 0 or (hi + 1) % 16 == 0):
                    rounded.add(m.start(1))      # a byte region in round numbers (`0x444a00-0x445400`)
                    rounded.add(m.start(2))
                elif self.x.is_code(lo) and self.address_result(lo)[0] == DIFFERENCE and \
                        self.address_result(hi, end=True)[0] == DIFFERENCE:
                    rounded.add(m.start(1))      # a byte window: neither end is on an instruction boundary
                    rounded.add(m.start(2))
        skip = set()
        for m in re.finditer(r'\b(?:file )?offsets? (0x[0-9a-fA-F]+)(?:\s?(?:to|-|–|and)\s?(0x[0-9a-fA-F]+))?', t):
            skip.add(m.start(1))
            if m.group(2):
                skip.add(m.start(2))
        for m in HEX_RX.finditer(t):
            v = int(m.group(1), 16)
            if not self.x.in_image(v) or m.start() in skip:
                continue
            before = t[max(0, m.start() - 24):m.start()]
            if self.SKIP_BEFORE.search(before) or re.search(r'[-−]\s?$', before) and m.start() not in ranges:
                continue
            if self.SKIP_AFTER.match(t[m.end():m.end() + 12]):
                continue
            want = None
            if re.search(r'\b(?:routine|procedure|proc)\s$', before) and not re.match(
                    r'\[|\s(?:inc|dec|mov|movzx|movsx|push|pop|call|cmp|test|jmp|j[a-z]{1,3}|add|sub|lea|ret|xor|and|or)\b',
                    t[m.end():m.end() + 8]):
                want = 'routine'         # not `proc 0x57e9d4[k]` (a pointer cell), not `procedure 0x436812 inc index`
            elif re.search(r'\b(?:call|calls)\s$', before) and not RANGE_RX.match(t, m.start()):
                want = 'call'
            weak = bool(self.WEAK_BEFORE.search(before.rstrip('(')))
            res, det = self.address_result(v, end=m.start() in ranges, want=want)
            if res == DIFFERENCE and weak:
                res, det = NOT_CHECKABLE, det + ' (used as a value)'
            if res == DIFFERENCE and m.start() in rounded:
                res, det = NOT_CHECKABLE, det + ' (a byte region: round numbers, or neither end on an instruction boundary)'
            if res == DIFFERENCE and v in self.x.asm_starts and re.search(r'code\.asm|misdecod|d\.sh', t):
                res, det = AGREES, det + '; an instruction start of code.asm, which the text speaks of'
            w = '%s %s address %s: %s' % (u.source, u.place, hexa(v), det)
            if res == AGREES and 'code.asm' in det and w not in self.warnings:
                self.warnings.append(w)
            claim = hexa(v) + {None: ' (address)', 'routine': ' (routine)', 'call': ' (call)'}[want]
            if m.start() in ranges:
                claim = hexa(v) + ' (end of a range)'
            self.add(u, 'address', claim, res, det)

    # ------------------------------------------------ calls and references
    ITEM = r'(0x[0-9a-fA-F]+)(?:\s?[-–]\s?0x[0-9a-fA-F]+)?(?:\s?\([^()]*\))?(?: [A-Z][A-Za-z0-9]+(?=[\s,;.)]|$))?'
    SEP = (r'(?:\s[a-z][\w-]*){0,3}'      # `0x436111 start, 0x4361b3 tick`
           r'(?:,\s*(?:and\s+)?|\s+and\s+(?:by\s+(?:(?!0x)[\w\'’-]+\s+){0,5})?|\s*/\s*|\s+or\s+)')
    # words between `called by` and the caller's address: a noun phrase (`the human Demolish click`),
    # not a verb or a clause word (`the readouts 0xB run by the commands reach 0xA`)
    LEAD = (r'(?:(?!0x|(?:calls?|and|which|when|while|if|reach(?:es)?|runs?|is|are|was|were|gets?|sets?|'
            r'pass(?:es)?|through|via|after|before|for|with|from|to|in|on|so|then|that|as|until|or|but)\b)'
            r'[A-Za-z][\w\'’-]*\s+){0,6}\(?')

    def hex_list(self, t, pos, lead):
        """Addresses of a list starting at pos (after optional lead words)."""
        out = []
        m = re.compile((self.LEAD if lead else '') + self.ITEM).match(t, pos)
        while m:
            out.append(int(m.group(1), 16))
            m2 = re.compile(self.SEP + self.ITEM).match(t, m.end())
            m = m2
        return out

    SUBJECT = (r'(0x[0-9a-fA-F]+)(?:\s?[-–]\s?0x[0-9a-fA-F]+)?(?:\([^()]*\))?(?: [A-Z][A-Za-z0-9]+)?'
               r'(?: \([^()]*\))?')
    CALLS_RX = re.compile(SUBJECT + r'(?:,? which| also| then| only| first)?,? \(?(calls|call|reads|writes|pushes) (?=0x)')
    CALLED_RX = re.compile(SUBJECT + r',? (?:(?:is|are|also|only|first|then|itself|which is)\s)*'
                           r'(called (?:only )?(?:from|by)|run (?:only )?by)\s|' +
                           SUBJECT.replace('(0x', '(?P<b2>0x', 1) +
                           r',? (?:\((?P<v3>from)|\(?(?:(?:its|the|only|two|three|four|five|\d+)\s)*'
                           r'(?P<v2>callers?):?)\s(?=0x)')
    CLAUSE_CALLED_RX = re.compile(r'(?:^|[;.]\s+|^\s*traced;\s*)(?:It is |it is |Also |also |Only |only )?'
                                  r'((?:[Cc]alled|[Rr]un) (?:only )?(?:from|by)|[Cc]alls|(?:[Oo]nly )?[Cc]allers?:?)\s')
    FIELD_HINT = re.compile(r'\+\s?0x|\bfield|\brecord|\bentr(?:y|ies)|\bslot|\btable|\barray|\[')

    def call_result(self, caller, callee, verb, text_after=''):
        x = self.x
        hs = x.holders(caller)
        if not hs or not x.is_code(caller):
            return NOT_CHECKABLE, '%s is in no routine' % hexa(caller)
        names = ', '.join(x.rname(s) for s in sorted(hs))
        if verb in ('reads', 'writes'):
            refs = set().union(*(x.refs[s] for s in hs))
            if callee in refs:
                return AGREES, '%s refers to %s' % (names, hexa(callee))
            near = [v for v in refs if callee - FIELD_TOLERANCE < v < callee]
            if near and self.FIELD_HINT.search(text_after[:40]):
                v = max(near)
                return AGREES, '%s refers to %s, %d bytes below (field tolerance %d bytes)' % (
                    names, hexa(v), callee - v, FIELD_TOLERANCE)
            if not any(x.in_image(v) and not x.is_code(v) for v in refs):
                return NOT_CHECKABLE, '%s refers to no fixed data address (it works through pointers)' % names
            return DIFFERENCE, '%s does not refer to %s%s' % (
                names, hexa(callee), (' (nearest reference below: %s)' % hexa(max(near))) if near else '')
        if verb == 'pushes':
            sites = [y for s in hs for y, ins in self.site_insns(s) if ins[1] == 'push']
            if any(callee in x.site_refs[y] for y in sites):
                return AGREES, '%s pushes %s' % (names, hexa(callee))
            return DIFFERENCE, '%s has no push of %s' % (names, hexa(callee))
        calls = set().union(*(x.calls[s] for s in hs))
        if callee in calls:
            return AGREES, '%s calls or jumps to %s' % (names, x.rname(callee))
        refs = set().union(*(x.refs[s] for s in hs))
        if callee in refs:
            return AGREES, '%s refers to %s (a pointer)' % (names, x.rname(callee))
        if callee in x.insn and callee not in x.starts:
            inner = x.holders(callee)
            if calls & inner:
                return AGREES, '%s calls %s, which holds the instruction %s' % (
                    names, ', '.join(x.rname(s) for s in sorted(calls & inner)), hexa(callee))
            if callee in x.call_sites:
                # the texts' `0xA calls 0xB` / `0xA (call 0xB)` with 0xB a call site of 0xA,
                # or the call that follows the argument pushes at 0xA
                if x.call_sites[callee] & (hs | {caller}):
                    return AGREES, '%s is a call of %s' % (hexa(callee), names)
                if inner & hs and callee > caller:
                    return AGREES, '%s is a call (%s) of the same routine, after %s' % (
                        hexa(callee), x.insn_text(callee), hexa(caller))
        if any(s in x.indirect for s in hs):
            return NOT_CHECKABLE, '%s has no direct call of %s but has indirect calls' % (names, hexa(callee))
        return DIFFERENCE, '%s neither calls nor refers to %s' % (names, x.rname(callee))

    def site_insns(self, s):
        r = self.x.routines[s]
        return sorted(r.insns.items())

    def calls(self, u):
        t = u.text
        for m in self.CALLS_RX.finditer(t):
            a = int(m.group(1), 16)
            verb = {'call': 'calls'}.get(m.group(2), m.group(2))
            targets = self.hex_list(t, m.end(), lead=False)
            for b in targets:
                if not self.x.in_image(b) or verb == 'pushes':
                    continue          # a push of an address or number: the value check
                if verb == 'calls' and not self.x.is_code(b):
                    continue          # a call through a pointer cell
                after = t[m.end():]
                k = after.lower().find(hexa(b))
                res, det = self.call_result(a, b, verb, after[k + len(hexa(b)):] if k >= 0 else '')
                self.add(u, 'call', '%s %s %s' % (hexa(a), verb, hexa(b)), res, det)
            # `0xA calls 0xB at 0xS`
            ms = re.compile(self.ITEM + r' at (0x[0-9a-fA-F]+)').match(t, m.end())
            if ms and verb == 'calls':
                b, site = int(ms.group(1), 16), int(ms.group(2), 16)
                if site in self.x.insn:
                    ok = b in self.x.call_sites[site] or b in self.x.site_refs[site]
                    self.add(u, 'call', '%s calls %s at %s' % (hexa(a), hexa(b), hexa(site)),
                             AGREES if ok else DIFFERENCE,
                             '%s: %s' % (hexa(site), self.x.insn_text(site)))
        for m in self.CALLED_RX.finditer(t):
            b = int(m.group(1) or m.group('b2'), 16)
            verb = m.group(2) or m.group('v2') or m.group('v3')
            if not self.x.is_code(b):
                continue
            for a in self.hex_list(t, m.end(), lead=verb not in ('caller', 'callers', 'from')):
                if not self.x.is_code(a):
                    continue
                if verb == 'from':
                    verb = 'called from'
                res, det = self.call_result(a, b, 'calls')
                self.add(u, 'call', '%s %s %s' % (hexa(b), verb, hexa(a)), res, det)
        if u.subject is not None and u.column != 'address':
            for m in self.CLAUSE_CALLED_RX.finditer(t):
                verb = m.group(1).lower()
                if verb == 'calls':
                    for b in self.hex_list(t, m.end(), lead=False):
                        if self.x.is_code(b):
                            res, det = self.call_result(u.subject, b, 'calls')
                            self.add(u, 'call', '%s calls %s' % (hexa(u.subject), hexa(b)), res, det)
                    continue
                for a in self.hex_list(t, m.end(), lead='caller' not in verb):
                    if not self.x.is_code(a):
                        continue
                    res, det = self.call_result(a, u.subject, 'calls')
                    self.add(u, 'call', '%s %s %s' % (hexa(u.subject), verb, hexa(a)), res, det)

    # ------------------------------------------------ values
    QUOTES = {'"': '"', "'": "'", '“': '”', '‘': '’'}

    def quote_after(self, t, pos):
        """(quote text, end) of a quote that starts at pos, else None."""
        if pos >= len(t) or t[pos] not in self.QUOTES:
            return None
        close = self.QUOTES[t[pos]]
        k = pos + 1
        while True:
            j = t.find(close, k)
            if j < 0:
                return None
            if close in "'’" and j + 1 < len(t) and t[j + 1].isalpha():
                k = j + 1
                continue
            return t[pos + 1:j], j + 1

    def quote_before(self, t, end):
        """Quote text that ends right before end (end points after the closing quote)."""
        if end <= 0:
            return None
        c = t[end - 1]
        opens = {v: k for k, v in self.QUOTES.items()}
        if c not in opens:
            return None
        op = opens[c]
        k = end - 2
        while k >= 0:
            j = t.rfind(op, 0, k + 1)
            if j < 0:
                return None
            if op in "'‘" and j > 0 and t[j - 1].isalpha():
                k = j - 1
                continue
            return t[j + 1:end - 1]
        return None

    def string_result(self, a, q, earlier):
        """earlier: the quotes before this one in the same text; when one of them is the start of the
        exe's text and this quote its end, the doc quotes the text in pieces."""
        r = self.string_result_alone(a, q)
        if r[0] == DIFFERENCE:
            for s in (self.x.pointer_text(a)[1], self.x.text_at(a)):
                if s and quote_ends(q, s) and any(quote_matches(e, s) for e in earlier):
                    return AGREES, 'the quote ends the text at %s, whose start a quote before it gives' % hexa(a)
        return r

    def string_result_alone(self, a, q):
        x = self.x
        if not x.in_image(a) or x.section(a) is None:
            return NOT_CHECKABLE, 'no section'
        if x.is_code(a):
            hs = x.holders(a)
            texts = []
            for s in hs:
                for v in x.refs[s]:
                    s1 = x.text_at(v) if not x.is_code(v) else None
                    if s1 is None:
                        _, s1 = x.pointer_text(v)
                    if s1:
                        texts.append((v, s1))
            for v, s1 in texts:
                if quote_matches(q, s1):
                    return AGREES, 'the routine refers to the text at %s' % hexa(v)
            return NOT_CHECKABLE, 'code address; no text the routine refers to matches'
        s1 = x.text_at(a)
        if s1 is not None and quote_matches(q, s1):
            return AGREES, 'text at %s' % hexa(a)
        p, s2 = x.pointer_text(a)
        if s2 is not None and quote_matches(q, s2):
            return AGREES, 'pointer at %s to the text at %s' % (hexa(a), hexa(p))
        for k, (e, p3, s3) in enumerate(x.pointer_table_texts(a)[1:], 1):
            if quote_matches(q, s3):
                return AGREES, 'entry %d of the pointer table at %s (%s) points to the text at %s' % (
                    k, hexa(a), hexa(e), hexa(p3))
        if s2 is not None:
            return DIFFERENCE, 'pointer at %s to the text %r%s' % (
                hexa(a), doc_form(s2)[:80], ' (the quote is a part inside it)' if quote_inside(q, s2) else '')
        if s1 is not None and len(s1) >= 2:
            return DIFFERENCE, 'the text at %s is %r%s' % (
                hexa(a), doc_form(s1)[:80], ' (the quote is a part inside it)' if quote_inside(q, s1) else '')
        b = x.file_bytes(a, 4)
        if b is None:
            return NOT_CHECKABLE, 'no bytes in the file at %s (uninitialised data)' % hexa(a)
        return NOT_CHECKABLE, 'no text at %s (bytes %s)' % (hexa(a), b.hex(' '))

    def value_match(self, a, n):
        """(result, detail): the 1-, 2- or 4-byte value at a equals n."""
        x = self.x
        b = x.file_bytes(a, 4)
        if b is None:
            b1 = x.file_bytes(a, 1)
            if b1 is None:
                if x.section(a) is not None:
                    return (AGREES, 'uninitialised data (0)') if n == 0 else \
                        (DIFFERENCE, 'no bytes in the file at %s: uninitialised data, 0 at the start' % hexa(a))
                return NOT_CHECKABLE, 'no section'
            b = b1 + b'\0\0\0'
        got = []
        for w, f in ((1, '<B'), (2, '<H'), (4, '<I')):
            u = struct.unpack_from(f, b)[0]
            s = u - (1 << (8 * w)) if u >= 1 << (8 * w - 1) else u
            got.append((w, u, s))
            if n in (u, s):
                return AGREES, '%d-byte value %s at %s' % (w, n, hexa(a))
        return DIFFERENCE, 'the exe has %s at %s (1-, 2- and 4-byte values %d, %d, %d)' % (
            b.hex(' '), hexa(a), got[0][1], got[1][1], got[2][1])

    IN_FILE = re.compile(r'\bin the file\b')

    def values(self, u):
        t = u.text
        x = self.x
        # quoted texts beside their address
        for m in HEX_RX.finditer(t):
            a = int(m.group(1), 16)
            if not x.in_image(a):
                continue
            before = t[max(0, m.start() - 3):m.start()]
            if before.endswith('+') or before.endswith('+ '):
                continue
            q = None
            mm = re.compile(r':?\s?(?:=\s?)?').match(t, m.end())
            # a quote needs a space, colon or `=` after the address (`0x413ee2's draws` is no quote)
            qa = self.quote_after(t, mm.end()) if mm.end() > m.end() else None
            if qa and not re.match(r'\s0x', t[qa[1]:qa[1] + 3]):    # `'Text' 0xB`: the text of 0xB
                q = qa[0]
            else:
                mb = re.search(r'\s?\(\s?$', t[:m.start()])
                # `'X' and 'Y' (0xA, 0xB)`: which text goes with which address is not plain
                if mb and not re.match(r'\s?[,/]\s?0x', t[m.end():m.end() + 4]):
                    q = self.quote_before(t, mb.start())
            if q is None or not q.strip():
                continue
            # a code address after a quote is the place that uses it
            earlier = [mq.group(1) or mq.group(2) for mq in re.finditer(r'"([^"]+)"|“([^”]+)”', t[:m.start()])]
            res, det = self.string_result(a, q, earlier)
            self.add(u, 'value', '%s %r' % (hexa(a), q[:60]), res, det)
        # values in the file
        for m in re.finditer(r'(0x[0-9a-fA-F]+)(?:\s?[-–]\s?(0x[0-9a-fA-F]+))?\s?(?:=\s?(' + NUMBER +
                             r')|\((' + NUMBER + r') in the file|holds? (' + NUMBER + r') in the file)', t):
            a = int(m.group(1), 16)
            if not x.in_image(a):
                continue
            nt = m.group(3) or m.group(4) or m.group(5)
            if m.group(3):
                # `0xA = N`: only with `in the file` in the same parenthesis or clause after it
                rest = t[m.end():]
                stop = re.search(r'[;)]|\.\s|$', rest)
                head = t[:m.start()]
                po = head.rfind('(')
                pc = head.rfind(')')
                inner = head[po + 1:] if po > pc else ''
                if not (self.IN_FILE.search(rest[:stop.start()]) or self.IN_FILE.search(inner)):
                    continue
                if re.match(r'\s?[-–+×*/÷]', rest) or re.match(r'\s?\[', rest):
                    continue      # an expression, not a stored value
            try:
                n = number(nt)
            except ValueError:
                continue
            lo = a
            hi = int(m.group(2), 16) if m.group(2) else a
            if hi > lo and hi - lo <= 4096:
                bad = []
                for v in range(lo, hi + 1, 4):
                    r, d = self.value_match(v, n)
                    if r == DIFFERENCE or (r == AGREES and not d.startswith('4-byte') and n != 0):
                        bad.append(hexa(v))
                self.add(u, 'value', '%s-%s hold %s in the file' % (hexa(lo), hexa(hi), nt),
                         DIFFERENCE if bad else AGREES,
                         ('4-byte values differ at %s' % ', '.join(bad[:6])) if bad else 'every 4-byte value is %s' % nt)
            else:
                r, d = self.value_match(a, n)
                self.add(u, 'value', '%s = %s in the file' % (hexa(a), nt), r, d)
        # `the dword 50 at 0xA`, `the 4-byte value 50 at 0xA`, `byte 0xA = 3`, `word at 0xA = 3`
        for m in re.finditer(r'\b(byte|word|dword|[124]-byte value|(?:8|16|32)-bit (?:number|value))(?: (' + NUMBER +
                             r') at (0x[0-9a-fA-F]+)\b| (?:at )?(0x[0-9a-fA-F]+) = (' + NUMBER + r'))(?![\w.\[(+×*-])', t):
            w = {'byte': 1, 'word': 2, 'dword': 4}.get(m.group(1)) or \
                {'1': 1, '2': 2, '4': 4, '8': 1, '16': 2, '32': 4}[re.match(r'\d+', m.group(1)).group(0)]
            a = int(m.group(3) or m.group(4), 16)
            nt = m.group(2) or m.group(5)
            if not x.in_image(a) or x.is_code(a):
                continue
            n = number(nt)
            claim = '%d-byte value %s at %s' % (w, nt, hexa(a))
            b = x.file_bytes(a, w)
            if b is None:
                self.add(u, 'value', claim, NOT_CHECKABLE, 'no bytes in the file at %s (set while the game runs)' % hexa(a))
                continue
            got = int.from_bytes(b, 'little')
            ok = n in (got, got - (1 << (8 * w)))
            self.add(u, 'value', claim, AGREES if ok else DIFFERENCE, 'the exe has %d (%s)' % (got, b.hex(' ')))
        # tables
        for m in re.finditer(r'\btable (0x[0-9a-fA-F]+)\s?[=:]\s?((?:' + PLAIN_NUMBER +
                             r'(?:,\s|$|(?=[;).…]))){2,})', t):
            a = int(m.group(1), 16)
            nums = [number(v) for v in re.findall(PLAIN_NUMBER, m.group(2))]
            if len(nums) < 2 or not x.in_image(a) or x.is_code(a):
                continue
            ok = None
            for w, f in ((1, 'B'), (2, 'H'), (4, 'I')):
                b = x.file_bytes(a, w * len(nums))
                if b is None:
                    continue
                us = struct.unpack('<%d%s' % (len(nums), f), b)
                ss = struct.unpack('<%d%s' % (len(nums), f.lower()), b)
                if all(n in (p, q) for n, p, q in zip(nums, us, ss)):
                    ok = w
                    break
            claim = 'table %s = %s' % (hexa(a), ', '.join(str(n) for n in nums))
            if ok:
                self.add(u, 'value', claim, AGREES, '%d-byte values' % ok)
            else:
                b = x.file_bytes(a, 4 * len(nums))
                if b is None:
                    self.add(u, 'value', claim, NOT_CHECKABLE, 'no bytes in the file')
                else:
                    self.add(u, 'value', claim, DIFFERENCE, 'the exe has %s' % b[:4 * len(nums)].hex(' '))
        # an instruction and its operand at an address
        for m in self.INSN_RX.finditer(t):
            mn = m.group(1) or m.group(3)
            opnd = m.group(4) or ''
            nt = m.group(2) or m.group(5)
            a = int(m.group(6), 16)
            hi = int(m.group(7), 16) if m.group(7) else a
            if not x.is_code(a) or hi < a or hi - a > 0x400:
                continue
            if '(' in t[m.start(6) - 5:m.start(6)] and t[m.end():m.end() + 1] not in (')', ','):
                continue          # `push N (0xA is its call)`: not the place of the push
            n = number(nt)
            claim = '%s %s%s at %s' % (mn, opnd + ', ' if opnd else '', nt, hexa(a) + ('-' + hexa(hi) if hi > a else ''))
            if hi > a:
                cand = [y for y in x.insn if a <= y <= hi]
                where = 'the instructions %s-%s' % (hexa(a), hexa(hi))
            elif a in x.starts:
                cand = list(x.routines[a].insns)
                where = 'the routine %s' % x.rname(a)
            elif a in x.insn and x.insn[a][1] == 'call' and mn == 'push':
                # `each push 1 (0x44ab1e, ...)`: the call site, with its argument pushes before it
                r = x.routines[min(x.insn_owner[a])]
                cand = [a] + [p[0] for p in x.P.prev_insns(r, a, 6)]
                where = 'the call %s and the 6 instructions before it' % hexa(a)
            elif a in x.insn:
                cand = [a]
                where = hexa(a)
            else:
                self.add(u, 'value', claim, DIFFERENCE, 'no instruction starts at %s' % hexa(a))
                continue
            hit = [y for y in cand if self.insn_has(y, mn, opnd, n)]
            if hit:
                self.add(u, 'value', claim, AGREES, '%s: %s' % (hexa(hit[0]), x.insn_text(hit[0])))
            else:
                self.add(u, 'value', claim, DIFFERENCE, 'no such instruction in %s%s' % (
                    where, (' (%s)' % x.insn_text(a)) if where == hexa(a) else ''))

    # `push N at 0xA`, `cmp eax, N at 0xA`, `(push N, 0xA)`; and, or, xor, add, sub and test only with a
    # register or memory operand, since they are also English words
    INSN_RX = re.compile(
        r'\b(?:(push) (' + NUMBER + r')|(cmp|mov|test|and|or|xor|add|sub|imul|shl|shr|sar|movzx|movsx)'
        r' ((?:e?[abcd]x|e?[sd]i|e?[bs]p|[abcd][lh]|(?:byte|word|dword) ptr \[[^\]]*\]|[bwd]?\[[^\]]*\]),\s?)(' + NUMBER +
        r'))(?: at |\s?\((?:at )?)(0x[0-9a-fA-F]+)(?:\s?[-–]\s?(0x[0-9a-fA-F]+))?(?![0-9A-Za-z_])')

    def insn_has(self, y, mn, opnd, n):
        size, m2, ops = self.x.insn[y]
        if m2 != mn:
            return False
        vals = {int(v, 16) for v in re.findall(r'-?0x[0-9a-f]+', ops)} | \
            {int(v) for v in re.findall(r'(?<![\w])-?\d+(?![\w])', ops)}
        vals |= {v - (1 << 32) for v in vals if v >= 1 << 31} | {v - 256 for v in vals if 128 <= v < 256} | \
            {v & 0xffffffff for v in vals if v < 0}
        if n not in vals and (n & 0xffffffff) not in vals:
            return False
        if opnd:
            reg = re.match(r'^(e?[abcd]x|e?[sd]i|e?[bs]p|[abcd][lh])$', opnd)
            if reg and not ops.startswith(reg.group(1)):
                return False
        return True

    # ------------------------------------------------ ids
    def idcheck(self, u):
        t = u.text
        x = self.x
        for m in re.finditer(r'(?<![\w.])([FU]\d+\.\d+)(?![\w]|\.\d)', t):
            r = m.group(1)
            if r in self.ids['rules']:
                self.add(u, 'id', 'rule %s' % r, AGREES, 'a rule id')
            elif r in self.ids['inline']:
                self.add(u, 'id', 'rule %s' % r, AGREES, 'starts inside block %s' % self.ids['inline'][r])
                w = 'rule %s starts inside block %s and has no row in spec_index.tsv' % (r, self.ids['inline'][r])
                if w not in self.warnings:
                    self.warnings.append(w)
            else:
                self.add(u, 'id', 'rule %s' % r, DIFFERENCE, 'no rule %s in spec_index.tsv, spec.txt or ui.txt' % r)
        for m in re.finditer(r'(?<![\w.])(mghqw6rscwp\.\d+|\.\d{2,7})(?![\w.]|\.\d|%|,\d)', t):
            b = m.group(1)
            if b.startswith('.'):
                if re.search(r'(?:\d\s?|\blike |e\.g\. |example )$', t[:m.start()]):
                    continue
                ok = b in self.ids['spec'] or ('mghqw6rscwp' + b) in self.ids['ui']
                where = 'spec block' if b in self.ids['spec'] else 'UI doc block'
            else:
                ok = b in self.ids['ui']
                where = 'UI doc block'
            if not ok and u.source == 'facts':
                self.warnings.append('%s %s: block %s is in none of the texts (a dated log line)' % (u.source, u.place, b))
                continue
            self.add(u, 'id', 'block %s' % b, AGREES if ok else DIFFERENCE,
                     where if ok else 'no block %s in spec.txt, spec_index.tsv or ui.txt' % b)
        rows = self.ids['rows']
        for m in re.finditer(r'(?:\b[Tt]racker (?:rev \d+(?:-\d+)?[:,]? \(?)?rows?|\b(?:same [\w ]{0,20}as|notes on) rows?)'
                             r' (\d+(?:-\d+)?(?:(?: \([^()]*\))?(?:,| and) \d+(?:-\d+)?)*)', t):
            for part in re.findall(r'(?<![\w(])\d+(?:-\d+)?', re.sub(r'\([^()]*\)', '', m.group(1))):
                ends = [int(v) for v in part.split('-')]
                bad = [v for v in ends if v not in rows]
                self.add(u, 'id', 'tracker row %s' % part, DIFFERENCE if bad else AGREES,
                         ('no tracker row %s (rows %d to %d)' % (', '.join(map(str, bad)), min(rows), max(rows)))
                         if bad else 'tracker row')
        for m in re.finditer(r'\b([A-Z][a-z0-9]+(?:[A-Z][A-Za-z0-9]*)+)\b', t):
            name = m.group(1)
            if name not in x.by_name:
                continue
            near = []
            ma = re.compile(r' (0x[0-9a-fA-F]+)\b').match(t, m.end())
            if ma:
                near.append(int(ma.group(1), 16))
            mb = re.search(r'(?<![\w+])(0x[0-9a-fA-F]+)(?:\([^()]*\))? $', t[:m.start()])
            if mb:
                near.append(int(mb.group(1), 16))
            if not near:
                continue
            own = x.by_name[name]
            ok = None
            for a in near:
                if a in own or (x.is_code(a) and (x.holders(a) & own or x.call_sites.get(a, set()) & own
                                                  or x.site_refs.get(a, set()) & own)):
                    ok = a
                    break
            if ok is not None:
                self.add(u, 'id', '%s %s' % (name, hexa(ok)), AGREES, 'routine %s' % ', '.join(hexa(s) for s in sorted(own)))
            else:
                a = near[0]
                h = x.holders(a) if x.is_code(a) else set()
                self.add(u, 'id', '%s %s' % (name, hexa(a)), DIFFERENCE,
                         '%s is %s; %s is %s' % (name, ', '.join(hexa(s) for s in sorted(own)), hexa(a),
                                                 ', '.join(x.rname(s) for s in sorted(h)) if h else 'in no routine'))

    def run(self, units, kinds):
        for u in units:
            if 'address' in kinds:
                self.addresses(u)
            if u.column == 'address':
                continue
            if 'call' in kinds:
                self.calls(u)
            if 'value' in kinds:
                self.values(u)
            if 'id' in kinds:
                self.idcheck(u)


def rule_ids(spec_index, spec_units, ui_units):
    ids = set()
    with open(spec_index, encoding='utf8') as f:
        for ln in f:
            p = ln.rstrip('\n').split('\t')
            if p and p[0] and not p[0].startswith('#'):
                ids.add(p[0])
    inline = {}
    for u in spec_units + ui_units:
        m = re.match(r'^(?:- |\| )?([FU]\d+\.\d+)\b', u.text)
        if m:
            ids.add(m.group(1))
        # a rule that starts inside a block: `... F14.1 Mercenaries (Exe; ...`
        for m in re.finditer(r'(?:^|[.;:]\s)([FU]\d+\.\d+) [A-Z][^()]{0,80}\((?:Exe|Orig|Q)\b', u.text):
            if m.group(1) not in ids:
                inline.setdefault(m.group(1), u.place)
    return ids, inline


def spec_index_blocks(path):
    out = set()
    with open(path, encoding='utf8') as f:
        for ln in f:
            for m in re.finditer(r'(?<![\w.])(\.\d+)\b', ln):
                out.add(m.group(1))
    return out


def main():
    ap = argparse.ArgumentParser(description='claim check (REVIEW_DESIGN.md step 2)')
    ap.add_argument('--check', action='store_true', required=True)
    ap.add_argument('--exe', required=True)
    ap.add_argument('--asm', required=True)
    ap.add_argument('--spec', required=True)
    ap.add_argument('--ui', required=True)
    ap.add_argument('--spec-index', required=True)
    ap.add_argument('--inventory', required=True)
    ap.add_argument('--facts', required=True)
    ap.add_argument('--pseudocode', required=True, help='rewrite\\pseudocode (routines.tsv, names.lock, routine files)')
    ap.add_argument('--tools', help='the folder of pseudocode.py (default: this script\'s folder)')
    ap.add_argument('--out', help='write every checked claim as TSV')
    ap.add_argument('--spec-xml', help='spec_doc.xml: its ids (cells, text runs) count as spec blocks')
    ap.add_argument('--exceptions', help='TSV of differences read by hand and kept: source, place, kind, claim, reason')
    ap.add_argument('--source', choices=SOURCES, action='append')
    ap.add_argument('--kind', choices=KINDS, action='append')
    a = ap.parse_args()
    t0 = time.time()
    P = import_pseudocode(a.tools)
    exe = Exe(P, a)
    spec_units, spec_ids = load_doc(a.spec, 'spec', r'\.\d+')
    ui_units, ui_ids = load_doc(a.ui, 'ui', r'mghqw6rscwp\.\d+')
    tracker_units, rows = load_tracker(P, a.inventory)
    rules, inline = rule_ids(a.spec_index, spec_units, ui_units)
    ids = {'rules': rules, 'inline': inline,
           'spec': spec_ids | spec_index_blocks(a.spec_index), 'ui': ui_ids, 'rows': set(rows)}
    if a.spec_xml:
        with open(a.spec_xml, encoding='utf8') as f:
            ids['spec'] |= set(re.findall(r"id=['\"][\w-]*?(\.\d+)['\"]", f.read()))
    units = spec_units + ui_units + tracker_units + load_facts(a.facts) + load_prose(a.pseudocode)
    sources = a.source or SOURCES
    kinds = a.kind or KINDS
    units = [u for u in units if u.source in sources]
    ch = Checker(exe, ids)
    ch.run(units, kinds)
    res = [r for r in ch.results if r[2] in kinds]
    excepted = []
    if a.exceptions:
        with open(a.exceptions, encoding='utf8') as f:
            rows_x = [l.rstrip('\n').split('\t') for l in f if l.strip() and not l.startswith('#')]
        table = {tuple(r[:4]): r[4] for r in rows_x[1:]}
        used = set()
        for i, r in enumerate(res):
            if r[4] == DIFFERENCE and tuple(r[:4]) in table:
                used.add(tuple(r[:4]))
                res[i] = r[:4] + ('exception', table[tuple(r[:4])])
                excepted.append(res[i])
        for k in table:
            if k not in used and k[0] in sources and k[2] in kinds:
                res.append(k + (DIFFERENCE, 'stale exception: no such difference now'))
    diffs = [r for r in res if r[4] == DIFFERENCE]
    for s, place, kind, claim, result, detail in diffs:
        print('DIFF %s %s %s: %s / %s' % (s, place, kind, claim, detail))
    for w in ch.warnings:
        print('warning', w)
    if a.out:
        with open(a.out, 'w', encoding='utf8', newline='\n') as f:
            f.write('source\tplace\tkind\tclaim\tresult\tdetail\n')
            for r in res:
                f.write('\t'.join(c.replace('\t', ' ').replace('\n', ' ') for c in r) + '\n')
    cnt = collections.Counter((r[0], r[2], r[4]) for r in res)
    for s in sources:
        parts = []
        for k in kinds:
            n = sum(cnt[(s, k, x)] for x in (AGREES, DIFFERENCE, NOT_CHECKABLE))
            parts.append('%s %d checked, %d differences, %d not checkable' % (
                k, cnt[(s, k, AGREES)] + cnt[(s, k, DIFFERENCE)], cnt[(s, k, DIFFERENCE)], cnt[(s, k, NOT_CHECKABLE)]))
        print('source %s: %s' % (s, '; '.join(parts)))
    print('run time %.0f seconds' % (time.time() - t0))
    per = ', '.join('%s %d' % (k, sum(1 for r in res if r[2] == k and r[4] != NOT_CHECKABLE)) for k in kinds)
    nc = sum(1 for r in res if r[4] == NOT_CHECKABLE)
    print('%d differences, %d warnings, %d exceptions; claims checked: %s (not checkable: %d)'
          % (len(diffs), len(ch.warnings), len(excepted), per, nc))
    sys.exit(1 if diffs else 0)


if __name__ == '__main__':
    main()
