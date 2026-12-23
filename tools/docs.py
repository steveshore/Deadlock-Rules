"""docs.py - build the docs by game system (rewrite/docs) from the rules spec and the UI doc.

The spec (spec.txt) and the UI doc (ui.txt) stay master: every block is copied word for word with its id.
plan.json maps every heading of both documents to a system (or 'out' with a reason) and may move single
blocks or whole tables (block_overrides). Only the overviews are hand-written (plan.json).

Run:  python -I -X utf8 docs.py --spec spec.txt --ui ui.txt --inventory inventory.tsv --spec-index spec_index.tsv
          --data <rewrite/data> --plan <rewrite/docs/plan.json> --out <rewrite/docs> [--check] [--only N ...]
Without --check it writes the files of the systems listed in plan.json 'built' (or --only).
With --check it builds them in memory and compares: coverage, fidelity (parse the built file back and compare
every block with its source), rebuild == file on disk, tracker resolution (every row in a system; when
inventory.tsv has a 'system' column, the tracker's column I, each row equal to it), data objects, overviews,
references.
Each system file and index.md point to the system's pseudocode README (pseudocode/<system folder>/README.md);
index.md also points to the record-layout pages (pseudocode/layouts/). A system's Data table lists its own data
objects, and each data object of another system that a routine of the system reads, with the reading routines:
from the routines.tsv Data cells, a single object ("file#key") or a whole CSV file ("units.csv"). --pseudocode: the
rewrite/pseudocode folder (default: next to --out).
Prints every difference; exit 1 if any. Python standard library only.
"""
import sys, os, re, json, argparse, csv

sys.dont_write_bytecode = True

# ---------------------------------------------------------------- source parsing

HEAD_RE = re.compile(r'^(#+) \[([^\]]+)\] (.*)$')
BLOCK_RE = re.compile(r'^\[([^\]]+)\] ?(.*)$')
TABLE_RE = re.compile(r'^\{table ([^}]+)\}$')
CODE_RE = re.compile(r'^\{codeBlock ([^}]+)\}$')
MARKER_RE = re.compile(r'^\{not in local copy: .*\}$')


class Item:
    """One unit of a source document: heading, para, table (with rows) or code."""
    def __init__(self, src, kind, bid, text, level=0):
        self.src, self.kind, self.id, self.text, self.level = src, kind, bid, text, level
        self.rows = []        # for tables: [(row id, row text)]
        self.lines = []       # for code blocks
        self.section = None   # heading id of the section it lies in
        self.top = None       # the level-2 heading above it (spec part)
        self.system = None

    def block_ids(self):
        if self.kind == 'table':
            return [self.id] + [r for r, _ in self.rows]
        return [self.id]


def parse_source(path, src):
    lines = open(path, encoding='utf8').read().split('\n')
    m = re.match(r'^rev (\d+)$', lines[0])
    if not m:
        raise SystemExit(f'{path}: first line is not "rev N"')
    rev = int(m.group(1))
    items, markers = [], 0
    section = top = None
    i = 1
    while i < len(lines):
        ln = lines[i]
        i += 1
        if not ln.strip():
            continue
        h = HEAD_RE.match(ln)
        if h:
            it = Item(src, 'heading', h.group(2), h.group(3), len(h.group(1)))
            section = it.id
            if it.level <= 2:
                top = it.id
            it.section, it.top = section, top
            items.append(it)
            continue
        t = TABLE_RE.match(ln)
        if t:
            it = Item(src, 'table', t.group(1), '')
            while i < len(lines):
                b = BLOCK_RE.match(lines[i])
                if not b or not b.group(2).startswith('|'):
                    break
                it.rows.append((b.group(1), b.group(2)))
                i += 1
            if not it.rows:
                raise SystemExit(f'{path}: table {it.id} has no rows')
            it.section, it.top = section, top
            items.append(it)
            continue
        c = CODE_RE.match(ln)
        if c:
            it = Item(src, 'code', c.group(1), '')
            while i < len(lines) and lines[i] != '{/codeBlock}':
                it.lines.append(lines[i])
                i += 1
            if i >= len(lines):
                raise SystemExit(f'{path}: code block {it.id} not closed')
            i += 1
            it.section, it.top = section, top
            items.append(it)
            continue
        if MARKER_RE.match(ln):
            markers += 1      # page-join remnant of a cut view read; the text goes on after it
            continue
        b = BLOCK_RE.match(ln)
        if b:
            if b.group(2).startswith('|'):
                raise SystemExit(f'{path}: table row {b.group(1)} outside a table')
            it = Item(src, 'para', b.group(1), b.group(2))
            it.section, it.top = section, top
            items.append(it)
            continue
        raise SystemExit(f'{path}: line {i} has an unknown form: {ln[:80]}')
    return rev, items, markers


# ---------------------------------------------------------------- assignment

SPEC_PARTS = {'.46995': 'formulas', '.93067': 'assets', '.122976': 'assets', '.117230': 'appendix'}
PART_TITLES = [('rules', 'Rules (spec catalog)'), ('formulas', 'Code behavior (spec Formulas)'),
               ('assets', 'Assets (spec)'), ('appendix', 'Program and files (spec Appendix)'),
               ('ui', 'Interface, art and sound (UI doc)')]


def part_of(it):
    if it.src == 'ui':
        return 'ui'
    return SPEC_PARTS.get(it.top, 'rules')


def assign(items, plan, diffs):
    smap = dict(plan['spec_sections'])
    smap.update(plan['ui_sections'])
    over = plan['block_overrides']
    headings = {it.id for it in items if it.kind == 'heading'}
    all_ids = {}
    for it in items:
        for b in it.block_ids():
            if b in all_ids:
                diffs.append(f'coverage: block id {b} appears twice in the sources')
            all_ids[b] = it
    for h in headings:
        if h not in smap:
            diffs.append(f'coverage: heading {h} is not in plan.json spec_sections / ui_sections')
    for k in smap:
        if k not in headings:
            diffs.append(f'coverage: plan maps {k}, which is not a heading of the sources')
    for k, v in smap.items():
        if v == 'out' and k not in plan['out_reasons']:
            diffs.append(f'coverage: {k} is left out without a reason in out_reasons')
    for k, v in over.items():
        it = all_ids.get(k)
        if it is None:
            diffs.append(f'coverage: block_overrides names {k}, not a block of the sources')
        elif it.kind == 'heading':
            diffs.append(f'coverage: block_overrides moves heading {k}; map it in the sections instead')
        elif it.id != k:
            diffs.append(f'coverage: block_overrides names table row {k}; move the whole table {it.id}')
    for it in items:
        it.system = over.get(it.id, smap.get(it.section))
    return all_ids


# ---------------------------------------------------------------- rendering

def row_cells(text):
    return text.strip()


def render_item(it, out):
    """Append the markdown of one source item to out (a list of lines)."""
    if it.kind == 'para':
        out += [f'[{it.id}] {it.text}', '']
    elif it.kind == 'table':
        ids = ' '.join(r for r, _ in it.rows)
        out.append(f'<!-- table {it.id} rows {ids} -->')
        first = it.rows[0][1]
        ncol = first.count('|') - 1
        out.append(first)
        out.append('|' + ' --- |' * ncol)
        for _, t in it.rows[1:]:
            out.append(t)
        out.append('')
    elif it.kind == 'code':
        out.append(f'<!-- code {it.id} -->')
        out.append('```')
        out += it.lines
        out += ['```', '']


def heading_line(it, context=False):
    lvl = max(3, it.level + (1 if it.src == 'ui' else 0))
    lvl = min(lvl, 6)
    tail = ' (part)' if context else ''
    return f'{"#" * lvl} [{it.id}] {it.text}{tail}'


def render_system(sysrec, items, extra, revs):
    n = sysrec['num']
    out = [f'# {n} {sysrec["title"]}', '',
           f'<!-- made by rewrite/tools/docs.py from spec rev {revs["spec"]}, UI doc rev {revs["ui"]}, '
           f'tracker rev {revs["tracker"]}; do not edit: change rewrite/docs/plan.json or the source documents -->', '',
           f'Pseudocode of this system: [pseudocode/{extra["folder"]}/README.md](../pseudocode/{extra["folder"]}/README.md) '
           '(entry routines, call tree, build order; one file per routine in that folder).', '']
    ov = extra['overview']
    out += ['## Overview', '']
    if ov:
        for p in ov:
            out += [p, '']
    else:
        out += ['(no overview yet)', '']
    by_id = {it.id: it for it in items}
    for part, title in PART_TITLES:
        mine = [it for it in items if part_of(it) == part and it.system == n]
        if not mine:
            continue
        out += [f'## {title}', '']
        shown = set()
        for it in mine:
            if it.kind == 'heading':
                out += [heading_line(it), '']
                shown.add(it.id)
                continue
            if it.section not in shown:
                # a block moved here from a section of another system: show that section's heading as context
                out += [heading_line(by_id[it.section], context=True), '']
                shown.add(it.section)
            render_item(it, out)
    out += ['## See also', '']
    if extra['see_also']:
        out += ['Blocks of other systems that name this system\'s rules or code:', '']
        for line in extra['see_also']:
            out.append(f'- {line}')
        out.append('')
    else:
        out += ['(none)', '']
    out += ['## Data', '']
    if extra['data']:
        out += ['| File | Object | Address | Spec |', '| --- | --- | --- | --- |']
        out += extra['data']
        out.append('')
    else:
        out += ['(no data file object)', '']
    out += ['## Code map', '']
    if extra['code']:
        out += ['Tracker rows of this system (by their Spec ref, else by their address in this system\'s blocks).', '',
                '| Row | Address | Item | Status | Spec ref |', '| --- | --- | --- | --- | --- |']
        out += extra['code']
        out.append('')
    else:
        out += ['(no tracker row)', '']
    while out and out[-1] == '':
        out.pop()
    return '\n'.join(out) + '\n'


def first_words(text, n=14):
    w = re.sub(r'\s+', ' ', text).strip().split(' ')
    s = ' '.join(w[:n])
    return s + (' ...' if len(w) > n else '')


def md_cell(s):
    return s.replace('|', '/').replace('\n', ' ')


# ---------------------------------------------------------------- parse a built file back (fidelity)

def parse_built(text):
    """Return {block id: text} for every block a built file holds, and the list of heading ids."""
    got, heads = {}, []
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        ln = lines[i]
        h = re.match(r'^#{3,6} \[([^\]]+)\] (.*?)( \(part\))?$', ln)
        if h:
            heads.append((h.group(1), h.group(2), bool(h.group(3))))
            i += 1
            continue
        t = re.match(r'^<!-- table (\S+) rows (.*) -->$', ln)
        if t:
            ids = t.group(2).split(' ')
            rows = [lines[i + 1]] + lines[i + 3:i + 2 + len(ids)]
            got[t.group(1)] = ''
            for rid, rt in zip(ids, rows):
                got[rid] = rt
            i += 2 + len(ids)
            continue
        c = re.match(r'^<!-- code (\S+) -->$', ln)
        if c:
            j = i + 2
            body = []
            while lines[j] != '```':
                body.append(lines[j])
                j += 1
            got[c.group(1)] = '\n'.join(body)
            i = j + 1
            continue
        p = re.match(r'^\[([^\]]+)\] (.*)$', ln)
        if p and (p.group(1).startswith('.') or p.group(1).startswith('mghqw6rscwp.')):
            got[p.group(1)] = p.group(2)
        i += 1
    return got, heads


def source_text(it, bid):
    if it.kind == 'para':
        return it.text
    if it.kind == 'code':
        return '\n'.join(it.lines)
    if it.kind == 'table':
        if bid == it.id:
            return ''
        return dict(it.rows)[bid]
    return it.text


# ---------------------------------------------------------------- tracker resolution

def load_inventory(path):
    rows = []
    with open(path, encoding='utf8', newline='') as f:
        r = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        head = next(r)
        for rec in r:
            rec += [''] * (len(head) - len(rec))
            rows.append(dict(zip(head, rec)))
    return rows


def load_rule_index(path):
    """rule id (B8, F24.1, U3 ...) -> block id, from spec_index.tsv."""
    idx = {}
    with open(path, encoding='utf8') as f:
        next(f)
        for ln in f:
            p = ln.rstrip('\n').split('\t')
            if len(p) >= 3 and p[0] and not p[0].startswith('#') and p[2]:
                idx[p[0]] = p[2]
    return idx


class Resolver:
    def __init__(self, items, all_ids, rule_idx):
        self.all_ids, self.rule_idx = all_ids, rule_idx
        self.heads = [it for it in items if it.kind == 'heading']
        self.formulas = {}
        self.ui = {}
        for it in self.heads:
            m = re.match(r'^(\d+)\. ', it.text)
            if it.src == 'spec' and m and it.top == '.46995':
                self.formulas[m.group(1)] = it.id
            m = re.match(r'^(U\d+(?:\.\d+)?) ', it.text)
            if it.src == 'ui' and m:
                self.ui[m.group(1)] = it.id

    def system_of_block(self, bid):
        it = self.all_ids.get(bid)
        return None if it is None else it.system

    def head_by_title(self, title, under=None):
        title = title.strip().lower()
        cand = [it for it in self.heads if it.src == 'spec' and (not under or it.top == under)]
        hits = [it.id for it in cand if it.text.lower() == title]
        if len(hits) == 1:
            return hits[0]
        hits = [it.id for it in cand if it.text.lower().startswith(title)]
        if len(hits) != 1:
            for it in self.heads:     # a word inside the title, if that alone is unique
                if it.src == 'spec' and (not under or it.top == under) and title in it.text.lower():
                    hits.append(it.id)
            hits = list(dict.fromkeys(hits))
        return hits[0] if len(hits) == 1 else None

    def token(self, tok):
        """Block id one spec-ref token stands for, or None."""
        tok = tok.strip()
        if not tok:
            return None
        m = re.search(r'\((\.\d+)\)|(?:^|\s)(\.\d+)$', tok)
        if m:
            b = m.group(1) or m.group(2)
            if b in self.all_ids:
                return b
        m = re.match(r'^UI (U\d+(?:\.\d+)?)', tok)
        if m:
            return self.ui.get(m.group(1)) or self.ui.get(m.group(1).split('.')[0])
        m = re.match(r'^Formulas (\d+)', tok)
        if m:
            return self.formulas.get(m.group(1))
        m = re.match(r'^(F\d+\.\d+)', tok)
        if m:
            if m.group(1) in self.rule_idx:
                return self.rule_idx[m.group(1)]
            return self.formulas.get(m.group(1)[1:].split('.')[0])
        m = re.match(r'^F(\d+)$', tok)
        if m:
            return self.formulas.get(m.group(1))
        m = re.match(r'^([A-Z]+-?\d+)$', tok)
        if m and m.group(1) in self.rule_idx:
            return self.rule_idx[m.group(1)]
        m = re.match(r'^U(\d+(?:\.\d+)?)$', tok)
        if m:
            return self.ui.get('U' + m.group(1))
        m = re.match(r'^(Appendix|Assets)\s*:?\s*(.*)$', tok)
        if m:
            under = '.117230' if m.group(1) == 'Appendix' else None
            rest = re.sub(r'\s*\(.*$', '', m.group(2)).strip()
            if not rest:
                return '.117230' if under else '.93067'
            if m.group(1) == 'Assets':
                return self.head_by_title(rest, '.93067') or self.head_by_title(rest, '.122976') \
                    or self.head_by_title(rest)
            return self.head_by_title(rest, under)
        t = re.sub(r'\s*\(.*$', '', tok)
        h = self.head_by_title(t)
        if h:
            return h
        leads = [b for b, it in self.all_ids.items()
                 if it.kind == 'para' and it.id == b and it.text.startswith(t + ' (')]
        return leads[0] if len(leads) == 1 else None

    def row_system(self, row, addr_systems, row_over):
        """(system, how) for one tracker row."""
        if row['row'] in row_over:
            return row_over[row['row']][0], 'override'
        ref = row.get('specref', '')
        toks = [t for t in re.split(r'[;,]', ref) if t.strip()]
        for t in toks:
            b = self.token(t)
            if b:
                s = self.system_of_block(b)
                if s is not None:
                    return s, 'ref'
        addrs = re.findall(r'0x[0-9a-f]+', row.get('address', '').lower())
        sy = set()
        for a in addrs:
            sy |= addr_systems.get(a, set())
        sy.discard('out')
        if len(sy) == 1:
            return sy.pop(), 'address'
        return None, ('unresolved ref' if toks else ('several' if sy else 'none'))


# ---------------------------------------------------------------- data objects

def data_objects(data_dir):
    """[(file, object key, address, spec)] for every data file; a CSV is one object."""
    objs = []
    for f in sorted(os.listdir(data_dir)):
        p = os.path.join(data_dir, f)
        if f.endswith('.csv'):
            head = [l for l in open(p, encoding='utf8').read().split('\n') if l.startswith('#')]
            hd = ' '.join(head)
            addrs = list(dict.fromkeys(re.findall(r'0x[0-9a-f]{6}', hd)))
            m = re.search(r'\(spec ([^)]*)\)|spec (Formulas \d+|\.\d+)', hd)
            objs.append((f, '(whole file)', ' '.join(addrs[:3]), m.group(1) or m.group(2) if m else ''))
        elif f.endswith('.json'):
            j = json.load(open(p, encoding='utf8'))
            for k, v in j.items():
                if k in ('file', 'source', 'made_by', 'notes', 'about', 'counts'):
                    continue
                if k == 'tables' and isinstance(v, dict):
                    for tk, tv in v.items():
                        objs.append((f, f'tables.{tk}', obj_addr(tv), obj_spec(tv)))
                else:
                    objs.append((f, k, obj_addr(v), obj_spec(v)))
    return objs


def obj_addr(v):
    if isinstance(v, dict):
        for k in ('address', 'addresses', 'table'):
            a = v.get(k)
            if isinstance(a, str) and a.startswith('0x'):
                return a
            if isinstance(a, list) and a and isinstance(a[0], str):
                return ' '.join(x for x in a[:3] if isinstance(x, str))
    return ''


def obj_spec(v):
    if isinstance(v, dict):
        s = v.get('spec') or v.get('spec_ref') or ''
        return s if isinstance(s, str) else ''
    return ''


def routine_data_reads(path):
    """[(routine address, system number, token)] for every data object a Data cell of routines.tsv names: a single
    object ("file#key"), or a whole CSV file ("units.csv", given as the token "units.csv#(whole file)", the one
    object of a CSV file). A whole JSON file (a token "file.json" without "#") names no single object and is
    left out."""
    out = []
    head = None
    with open(path, encoding='utf8', newline='') as f:
        for ln in f.read().split('\n'):
            ln = ln.rstrip('\r')
            if not ln or ln.startswith('#'):
                continue
            cells = ln.split('\t')
            if head is None:
                head = cells
                continue
            r = dict(zip(head, cells))
            if not re.match(r'^\d+$', r.get('System', '')):
                continue
            for tok in r.get('Data', '').split(';'):
                tok = tok.strip()
                if '#' in tok:
                    out.append((r['Address'], int(r['System']), tok))
                elif tok.endswith('.csv'):
                    out.append((r['Address'], int(r['System']), tok + '#(whole file)'))
    return out


def object_of_token(tok, obj_sys):
    """The data object key ("file#key") a Data cell token names: the object itself, or the object holding
    the named part (dialogs.json#dialogs.10200 -> dialogs.json#dialogs); None if no object holds it."""
    best = None
    for key in obj_sys:
        if tok == key or tok.startswith(key + '.'):
            if best is None or len(key) > len(best):
                best = key
    return best


def system_folder(sysrec):
    """The system's pseudocode folder, named like its docs file (09_battles.md -> 09_battles)."""
    return sysrec['file'][:-3] if sysrec['file'].endswith('.md') else sysrec['file']


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    for a in ('spec', 'ui', 'inventory', 'spec-index', 'data', 'plan', 'out'):
        ap.add_argument('--' + a, required=True)
    ap.add_argument('--tracker-rev', type=int, required=True)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--only', type=int, nargs='*')
    ap.add_argument('--pseudocode', help='rewrite/pseudocode (routines.tsv, system READMEs, layouts); '
                    'default: the pseudocode folder next to --out')
    args = ap.parse_args()
    if not args.pseudocode:
        args.pseudocode = os.path.join(os.path.dirname(os.path.abspath(args.out)), 'pseudocode')
    diffs = []
    plan = json.load(open(args.plan, encoding='utf8'))
    srev, sitems, _ = parse_source(args.spec, 'spec')
    urev, uitems, _ = parse_source(args.ui, 'ui')
    items = sitems + uitems
    all_ids = assign(items, plan, diffs)
    systems = {s['num']: s for s in plan['systems']}
    for it in items:
        if it.system not in systems and it.system != 'out':
            diffs.append(f'coverage: block {it.id} has system {it.system!r}, which plan.json does not list')
    revs = {'spec': srev, 'ui': urev, 'tracker': args.tracker_rev}
    nblocks = {'spec': 0, 'ui': 0}
    for it in items:
        nblocks[it.src] += len(it.block_ids())

    # addresses named per system (for rows without a spec ref, and for see-also)
    addr_systems = {}
    for it in items:
        txt = it.text + ' ' + ' '.join(t for _, t in it.rows) + ' '.join(it.lines)
        for a in set(re.findall(r'0x[0-9a-f]{5,6}\b', txt.lower())):
            addr_systems.setdefault(a, set()).add(it.system)

    res = Resolver(items, all_ids, load_rule_index(args.spec_index))
    inv = load_inventory(args.inventory)
    row_over = plan.get('row_overrides', {})
    inv_rows = {r['row'] for r in inv}
    for k, v in row_over.items():
        if k not in inv_rows:
            diffs.append(f'tracker: row_overrides names row {k}, which inventory.tsv lacks')
        if not (isinstance(v, list) and len(v) == 2 and v[0] in systems and v[1]):
            diffs.append(f'tracker: row_overrides {k} must be [system, reason]')
    row_sys, how_count = {}, {}
    for r in inv:
        s, how = res.row_system(r, addr_systems, row_over)
        if how == 'unresolved ref':
            diffs.append(f'tracker: row {r["row"]} spec ref {r["specref"]!r} resolves to no block')
        if s == 'out':                        # its spec ref is a left-out block: no system file shows the row
            s, how = None, 'left-out ref'
        if s is None:
            diffs.append(f'tracker: row {r["row"]} is in no system ({how}; plan.json row_overrides)')
        if 'system' in r and r['system'] != ('' if s is None else str(s)):
            diffs.append(f'tracker: row {r["row"]} System column (I) is {r["system"]!r}, docs.py gives {s}')
        row_sys[r['row']] = s
        how_count[how] = how_count.get(how, 0) + 1

    objs = data_objects(args.data)
    obj_sys = {}
    for f, k, a, sp in objs:
        key = f'{f}#{k}'
        s = plan['data_objects'].get(key, plan['data_files'].get(f))
        if s is None:
            diffs.append(f'data: {key} is in no system (plan.json data_files / data_objects)')
        obj_sys[key] = s
    for key in plan['data_objects']:
        if key not in obj_sys:
            diffs.append(f'data: plan.json data_objects names {key}, which no data file has')
    for f in plan['data_files']:
        if not os.path.exists(os.path.join(args.data, f)):
            diffs.append(f'data: plan.json data_files names {f}, which is not in --data')
    # the data objects of another system that a system's routines read: single objects ("file#key") and whole
    # CSV files, from the routines.tsv Data cells (the plan.json data_also list of whole files is replaced by them)
    if 'data_also' in plan:
        diffs.append('data: plan.json has data_also; the reads of whole CSV files now come from the routines.tsv '
                     'Data cells: remove it')
    obj_read = {}          # system -> {object key: [routine addresses]}
    for addr, rsys, tok in routine_data_reads(os.path.join(args.pseudocode, 'routines.tsv')):
        key = object_of_token(tok, obj_sys)
        if key is None:
            diffs.append(f'data: routines.tsv Data cell of {addr} names {tok}, which is no data object')
            continue
        if rsys in systems and obj_sys[key] != rsys:
            reads = obj_read.setdefault(rsys, {}).setdefault(key, [])
            if addr not in reads:
                reads.append(addr)

    built = args.only if args.only else plan['built']
    outputs = {}
    for n in built:
        sysrec = systems[n]
        mine = [it for it in items if it.system == n]
        # keys of this system: its rule ids, its Formulas sections, the addresses of its tracker rows
        keys = set()
        for it in mine:
            m = re.match(r'^(F\d+\.\d+) ', it.text)
            if m:
                keys.add(m.group(1))
            if it.kind == 'heading' and it.top == '.46995':
                m = re.match(r'^(\d+)\. ', it.text)
                if m:
                    keys.add('Formulas ' + m.group(1))
        for rid, bid in res.rule_idx.items():
            if bid in all_ids and all_ids[bid].system == n and not rid.startswith('GAP-'):
                keys.add(rid)
        mine_rows = [r for r in inv if row_sys[r['row']] == n]
        for r in mine_rows:
            for a in re.findall(r'0x[0-9a-f]+', r['address'].lower()):
                keys.add(a)
        extra_keys = plan.get('see_also_keys', {}).get(str(n), [])
        keys |= set(extra_keys)
        pats = [re.compile(r'(?<![\w.])' + re.escape(k) + r'(?![\w])' if not k.startswith('Formulas')
                           else re.escape(k) + r'(?!\d)') for k in sorted(keys)]
        see, used_keys = [], set()
        for it in items:
            if it.system in (n, 'out') or it.kind == 'heading':
                continue
            cand = [(it.id, it.text)] if it.kind == 'para' else \
                [(r, t) for r, t in it.rows] if it.kind == 'table' else []
            for bid, txt in cand:
                # U1 to U10 are also section numbers of the UI doc: a text of the UI doc, "UI U6" and "U6.3" mean those
                hit = [k for k, p in zip(sorted(keys), pats) if p.search(txt) and not (
                    re.fullmatch(r'U\d+', k) and (bid.startswith('mghqw6rscwp') or not re.search(
                        r'(?<![\w.])(?<!UI )' + k + r'(?![\w])(?!\.\d)', txt)))]
                for k in hit:
                    used_keys.add(k)
                if hit:
                    sec = all_ids[it.section] if it.section in all_ids else None
                    see.append(f'[{bid}] system {it.system}, {md_cell(sec.text if sec else "")}: '
                               f'{md_cell(first_words(txt.strip("| ")))} (names {", ".join(hit[:4])})')
        for k in extra_keys:
            if k not in used_keys:
                diffs.append(f'see also {n}: see_also_keys {k!r} names no block of another system')
        data = []
        for f, k, a, sp in objs:
            if obj_sys[f'{f}#{k}'] == n:
                data.append(f'| {f} | {k} | {a} | {md_cell(sp)} |')
        reads = obj_read.get(n, {})
        for f, k, a, sp in objs:
            by = reads.get(f'{f}#{k}')
            if by:
                data.append(f'| {f} | {k}, also read here by {", ".join(sorted(by))} '
                            f'(listed under system {obj_sys[f"{f}#{k}"]}) | {a} | {md_cell(sp)} |')
        code = []
        for r in sorted(mine_rows, key=lambda r: int(r['row'])):
            code.append(f'| {r["row"]} | {r["address"]} | {md_cell(r["item"])} | {r["status"]} | {md_cell(r["specref"])} |')
        ov = plan['overviews'].get(str(n), [])
        # overview check: every address, rule id, block id and data file named must exist
        for p in ov:
            for a in re.findall(r'0x[0-9a-f]+', p):
                if a not in addr_systems and not any(a in r['address'] for r in inv):
                    diffs.append(f'overview {n}: address {a} is in no source block and no tracker row')
            for rid in re.findall(r'\bF\d+\.\d+\b', p):
                if rid not in res.rule_idx:
                    diffs.append(f'overview {n}: rule {rid} is not in spec_index.tsv')
            for b in re.findall(r'(?<![\w])(\.\d{3,})\b', p):
                if b not in all_ids:
                    diffs.append(f'overview {n}: block {b} is not in the sources')
            for fm in re.findall(r'Formulas (\d+)', p):
                if fm not in res.formulas:
                    diffs.append(f'overview {n}: Formulas {fm} does not exist')
            for df in re.findall(r'`([\w.]+\.(?:csv|json))`', p):
                if not os.path.exists(os.path.join(args.data, df)):
                    diffs.append(f'overview {n}: data file {df} does not exist')
        text = render_system(sysrec, items, {'overview': ov, 'see_also': see, 'data': data, 'code': code,
                                             'folder': system_folder(sysrec)}, revs)
        outputs[sysrec['file']] = text
        # fidelity: parse the built text back and compare every block with its source
        got, heads = parse_built(text)
        want = set()
        for it in mine:
            if it.kind == 'heading':
                continue
            for bid in it.block_ids():
                want.add(bid)
                if bid not in got:
                    diffs.append(f'fidelity {n}: block {bid} is missing from {sysrec["file"]}')
                elif got[bid] != source_text(it, bid):
                    diffs.append(f'fidelity {n}: block {bid} differs from its source')
        for bid in got:
            if bid not in want:
                diffs.append(f'fidelity {n}: {sysrec["file"]} holds block {bid}, which is not of system {n}')
        for hid, title, ctx in heads:
            it = all_ids.get(hid)
            if it is None or it.kind != 'heading' or it.text != title:
                diffs.append(f'fidelity {n}: heading {hid} does not match its source')
            elif not ctx and it.system != n:
                diffs.append(f'fidelity {n}: heading {hid} is of system {it.system} but not marked (part)')
        # references in copied text: block ids must resolve
        for it in mine:
            txt = it.text + ' ' + ' '.join(t for _, t in it.rows)
            for b in re.findall(r'(?<![\w\d])(\.\d{4,})\b', txt):
                if b not in all_ids:
                    diffs.append(f'references {n}: block {it.id} names {b}, which is in no source block')

    # index.md: the systems, and the system of every rule id of spec_index.tsv
    idx = ['# Docs by game system', '',
           f'<!-- made by rewrite/tools/docs.py from spec rev {srev}, UI doc rev {urev}, tracker rev {args.tracker_rev} -->', '',
           'Each system has a docs file here and a pseudocode folder (one file per routine) whose README gives its '
           'entry routines, call tree and build order (column Pseudocode). Record layouts (the structures the '
           'routines read and write, one page each): [pseudocode/layouts/](../pseudocode/layouts/), '
           'list in [pseudocode/layouts/README.md](../pseudocode/layouts/README.md).', '',
           '| System | File | Pseudocode | Blocks | Tracker rows | Built |',
           '| --- | --- | --- | --- | --- | --- |']
    for rel in ['layouts'] + [system_folder(s) for s in plan['systems']]:
        if not os.path.exists(os.path.join(args.pseudocode, rel, 'README.md')):
            diffs.append(f'index: pseudocode/{rel}/README.md does not exist in --pseudocode')
    nrows = {}
    for v in row_sys.values():
        nrows[v] = nrows.get(v, 0) + 1
    nb = {}
    for it in items:
        nb[it.system] = nb.get(it.system, 0) + len(it.block_ids())
    for srec in plan['systems']:
        k = srec['num']
        sf = system_folder(srec)
        idx.append(f'| {k} {srec["title"]} | {srec["file"]} | [{sf}/README.md](../pseudocode/{sf}/README.md) | '
                   f'{nb.get(k, 0)} | {nrows.get(k, 0)} | '
                   f'{"yes" if k in plan["built"] else "no"} |')
    idx += ['', f'Left out: {nb.get("out", 0)} blocks (plan.json out_reasons). '
            f'Tracker rows not yet placed: {nrows.get(None, 0)}. '
            'The resolved gaps GAP-01 to GAP-31 are left out with the Open questions section.', '',
            '| Rule | Block | System |', '| --- | --- | --- |']
    def rule_key(r):
        m = re.match(r'^([A-Z]+-?)(\d+)(?:\.(\d+))?', r)
        return (m.group(1), int(m.group(2)), int(m.group(3) or 0)) if m else (r, 0, 0)
    for rid in sorted(res.rule_idx, key=rule_key):
        b = res.rule_idx[rid]
        if rid.startswith('GAP-'):
            continue      # resolved extraction gaps, in the left-out Open questions section
        if b not in all_ids:
            diffs.append(f'index: rule {rid} names block {b}, which is in no source')
            continue
        idx.append(f'| {rid} | {b} | {all_ids[b].system} |')
    outputs['index.md'] = '\n'.join(idx) + '\n'

    # report
    print(f'sources: spec rev {srev} ({nblocks["spec"]} blocks), UI doc rev {urev} ({nblocks["ui"]} blocks)')
    counts = {}
    for it in items:
        counts[it.system] = counts.get(it.system, 0) + len(it.block_ids())
    print('blocks per system: ' + ', '.join(f'{k}: {v}' for k, v in sorted(counts.items(), key=lambda x: str(x[0]))))
    print('tracker rows: ' + ', '.join(f'{k} {v}' for k, v in sorted(how_count.items())))
    print(f'data objects: {len(objs)}')
    for fn, text in outputs.items():
        path = os.path.join(args.out, fn)
        if args.check:
            if not os.path.exists(path):
                diffs.append(f'rebuild: {fn} does not exist in --out')
            elif open(path, encoding='utf8', newline='').read() != text:
                diffs.append(f'rebuild: {fn} differs from a fresh build')
                disk, _ = parse_built(open(path, encoding='utf8', newline='').read())
                fresh, _ = parse_built(text)
                for bid in sorted(set(disk) | set(fresh)):
                    if disk.get(bid) != fresh.get(bid):
                        diffs.append(f'rebuild: {fn} block {bid} differs from its source')
            else:
                print(f'{fn}: rebuild equal ({text.count(chr(10))} lines)')
        else:
            with open(path, 'w', encoding='utf8', newline='\n') as f:
                f.write(text)
            print(f'wrote {fn} ({text.count(chr(10))} lines)')
    for d in diffs:
        print('DIFF', d)
    print(f'{len(diffs)} differences')
    return 1 if diffs else 0


if __name__ == '__main__':
    sys.exit(main())
