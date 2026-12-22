"""layouts.py: record-layout pages from the Reads and Writes cells of routines.tsv (DESIGN.md section 8).

Usage (from rewrite\\tools):
  python -I -X utf8 layouts.py --build     [--routines R] [--save-layout S] [--dir D]
  python -I -X utf8 layouts.py --check     (compares the pages with a fresh build, writes nothing)
  python -I -X utf8 layouts.py --unplaced  [--system N]   (cell items with a field form and no structure)

Hand-written inputs in D (rewrite\\pseudocode\\layouts):
  structures.tsv  id, title, kind (record | block), base, size, count, save, words, pointers, complete
  objects.tsv     scope (routine address or 'system N'), word, structure id
  fields.tsv      structure id, offset, size, type, name (memory-only structures and blocks; for a saved structure a
                  row gives only the type and the value meanings of the save field with its offset and size)
Generated: <id>.md per structure, global_variables.md (every global address of the cells), README.md.

A field item: '<object> + <offset>', then index terms ('+ N x name', '+ Nname' such as '+ 4i', '+ name' such as
'+ player') and offsets after them ('+ 0x140 + 32i + 0x14' is offset 0x154), then '(<type> <words>)', ':<type> <words>',
' <type> <words>' or plain words; '+ A and + B' is a use of both, '+ A to + B' a use of A. Every item of that form whose
object no structure takes is listed as not placed. The value meanings of a page are the clauses of the cells' words
(and of a fields.tsv name's parentheses) that give a value: '127 after leaving the field', '255 never acts'; the cells'
remarks ('= 1', 'set to 0 by memset 0x45f34c', '0x56 bytes each', 'slots 0 to 5') are left out (remark()).
"""
import argparse, collections, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = {'u8': 1, 'i8': 1, 'u16': 2, 'i16': 2, 'u32': 4, 'i32': 4, 'ptr': 4, 'address': 4}

# ---------------------------------------------------------------- cell items
def split_top(text, sep):
    out, cur, depth = [], '', 0
    for ch in text:
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth = max(0, depth - 1)
        if ch == sep and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += ch
    out.append(cur)
    return [s.strip() for s in out if s.strip()]

FIELD = re.compile(r'^(?P<obj>[^+]*?)\s*\+\s?(?P<off>0x[0-9a-fA-F]+|\d+)(?P<idx>\s*\[[^\]]*\])?\s*(?:\((?P<desc>.*)\)|:(?P<desc2>.*))?\s*$', re.S)

def object_word(text):
    """'battle unit (result of 0x42bcbc)' -> 'battle unit'; 'on a Mind Control hit: unit target' -> 'unit target'"""
    t = re.sub(r'\([^()]*\)', ' ', text or '')
    t = t.rsplit(':', 1)[-1]
    return ' '.join(t.split())
GLOBAL = re.compile(r'^(?P<addr>0x[0-9a-f]{6}):(?P<desc>.*)$', re.S)
RANGE = re.compile(r'^(?P<addr>0x[0-9a-f]{6})-0x[0-9a-f]{6}\s+(?P<desc>[A-Za-z].*)$', re.S)   # '0x4d1870-0x4d1c70 battle path queue (...)': a use of its first address
TYPE = re.compile(r'^(u8|i8|u16|i16|u32|i32|ptr|address)\b\s*(.*)$', re.S)
CUT = re.compile(r'\s(?:=|\+|-|x)\s|\s\(|;|,')

def wording(words):
    """the description without the operation or the remark: 'damage + amount (...)' -> 'damage'"""
    w = words.strip()
    m = CUT.search(' ' + w)
    if m:
        w = (' ' + w)[:m.start()].strip()
    return w or '(no words)'

NUMBER = r'(?:0x[0-9a-fA-F]+|\d+)'
HEAD = re.compile(r'^(?P<obj>[^+]*?)\s*\+\s?(?P<off>' + NUMBER + r')(?![\w.])', re.S)
OBJECT = re.compile(r"^[A-Za-z_][A-Za-z_' ]*$")
TERM = re.compile(r'\s*\+\s?(?:(?P<mul>' + NUMBER + r')\s*[x*]\s*(?:\([^()]*\)|[A-Za-z_]\w*)'
                  r'|(?P<const>' + NUMBER + r')(?![\w.])'
                  r'|(?P<mul2>\d+)[a-z]\w*\b'
                  r'|(?P<name>[A-Za-z_]\w*)(?=\s*(?:[(:+]|$)))', re.S)
FIRST_INDEX = re.compile(r'\s*[x*]\s*(?:\([^()]*\)|[A-Za-z_]\w*)')
LEAD = re.compile(r"\s*(?!(?:u8|i8|u16|i16|u32|i32|ptr|address)\b)(?:[A-Za-z_][A-Za-z_' ]*?\s*)?\+\s?" + NUMBER + r'(?![\w.])')

def lead_end(it):
    """the index after a lead-in that ends in a colon outside brackets and is followed by a field
    ('territory + 0x140 + 32 x square (square records): square + 0x3 (...)' -> 'square + 0x3 (...)'), else 0"""
    depth = 0
    for i, ch in enumerate(it):
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth = max(0, depth - 1)
        elif ch == ':' and depth == 0 and LEAD.match(it, i + 1):
            return i + 1
    return 0
MORE = re.compile(r'^(?:\s+(?P<how>and|to)\s+\+\s?|\s*-\s*\+?\s?)(?P<off>' + NUMBER + r')(?![\w.])')   # '+ 0x0-0x1c': a range

def number(text):
    return int(text, 16) if text.lower().startswith('0x') else int(text)

def paren_end(text, i):
    """the index after the parenthesis that opens at text[i], or None"""
    depth = 0
    for j in range(i, len(text)):
        if text[j] == '(':
            depth += 1
        elif text[j] == ')':
            depth -= 1
            if depth == 0:
                return j + 1
    return None

def field_form(it):
    """'<object> + <offset> <index terms> <tail>' (see the head of this file): (object text, [offsets], words) or None"""
    m = HEAD.match(it)
    if not m or not (object_word(m.group('obj')) == '' or OBJECT.match(object_word(m.group('obj')))):
        return None
    if m.group('obj').count('(') != m.group('obj').count(')') or m.group('obj').count('[') != m.group('obj').count(']'):
        return None                       # the '+' is inside a remark: 'frames 0 to 2 (16 bytes each: + 0 ...)'
    off, pos = number(m.group('off')), m.end()
    f = FIRST_INDEX.match(it, pos)
    if f:                                 # 'counts + 4 x family': the offset is an index term, the field is at + 0
        off, pos = 0, f.end()
    indexed = bool(f)
    while True:
        t = TERM.match(it, pos)
        if not t:
            break
        if t.group('const') is not None:   # '+ 0xa0 + 0x14': square 5's + 0x14
            off += number(t.group('const'))
        else:
            indexed = True
        pos = t.end()
    offs = [off]
    rest = it[pos:]
    more = MORE.match(rest)
    if more and not indexed:
        if more.group('how') == 'and':
            offs.append(number(more.group('off')))
        rest = rest[more.end():]          # '+ 0x10c and + 0x110 turned back ...', '+ 6 to + 0x13 (...)'
    s = rest.lstrip()
    if s.startswith('('):
        e = paren_end(s, 0)
        words = s[1:e - 1] if e else s[1:]
    elif s.startswith(':'):
        words = s[1:]
    else:
        words = s
    return m.group('obj'), offs, words.strip()

def items(cell):
    if not cell or cell == 'none':
        return
    for part in split_top(cell, ';'):
        obj = None
        for it in split_top(part, ','):
            g = GLOBAL.match(it) or RANGE.match(it)
            m = None if g else FIELD.match(it)
            if m:
                if object_word(m.group('obj')):
                    obj = object_word(m.group('obj'))
                desc = (m.group('desc') if m.group('desc') is not None else (m.group('desc2') or '')).strip()
                t = TYPE.match(desc)
                off = m.group('off')
                yield {'kind': 'field', 'obj': obj, 'off': int(off, 16) if off.startswith('0x') else int(off),
                       'type': t.group(1) if t else '', 'words': (t.group(2) if t else desc).strip(), 'raw': it}
                continue
            if g:
                desc = g.group('desc').strip()
                t = TYPE.match(desc)
                obj = '@' + g.group('addr')       # items after a pointer global continue its record
                end = re.match(r'^0x[0-9a-f]{6}-(0x[0-9a-f]{6})', it)
                yield {'kind': 'global', 'addr': int(g.group('addr'), 16), 'end': int(end.group(1), 16) if end else None,
                       'type': t.group(1) if t else '', 'words': (t.group(2) if t else desc).strip(), 'raw': it}
                continue
            ff = field_form(it[lead_end(it):])    # 'square records ... 0 to 35: +0 (i8 column)': the field after the colon
            if ff:
                if object_word(ff[0]):
                    obj = object_word(ff[0])
                t = TYPE.match(ff[2])
                for off in ff[1]:
                    yield {'kind': 'field', 'obj': obj, 'off': off, 'type': t.group(1) if t else '',
                           'words': (t.group(2) if t else ff[2]).strip(), 'raw': it}
                continue
            yield {'kind': 'other', 'raw': it}

# ---------------------------------------------------------------- inputs
def read_tsv(path):
    out = []
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\r\n')
        if not line or line.startswith('#'):
            continue
        out.append(line.split('\t'))
    return out[0], out[1:]

def load_routines(path):
    rows = [r.split('\t') for r in open(path, encoding='utf-8').read().split('\n') if r and not r.startswith('#')]
    h = rows[0]
    C = {n: i for i, n in enumerate(h)}
    return [{k: (r[i] if i < len(r) else '') for k, i in C.items()} for r in rows[1:]]

def load_structures(d, save):
    h, rows = read_tsv(os.path.join(d, 'structures.tsv'))
    S = {}
    for r in rows:
        s = dict(zip(h, r + [''] * (len(h) - len(r))))
        s['words'] = [w.strip() for w in s['words'].split('|') if w.strip()]
        s['pointers'] = [int(p, 16) for p in s['pointers'].split('|') if p.strip()]
        if re.fullmatch(r'0x[0-9a-f]+', s['base']):
            s['pointers'].append(int(s['base'], 16))     # items after the array's own address are its record 0's fields
        s['complete'] = [c.strip() for c in s['complete'].split('|') if c.strip()]
        s['ranges'] = []
        if s['kind'] == 'block':
            for rg in s['base'].split('|'):
                a, b = rg.split('-')
                s['ranges'].append((int(a, 16), int(b, 16)))
        s['fields'] = []
        if s['save']:
            s['fields'] = save_fields(save, s['save'])
        S[s['id']] = s
    fh, frows = read_tsv(os.path.join(d, 'fields.tsv'))
    for r in frows:
        f = dict(zip(fh, r))
        s = S[f['structure']]
        if s['save']:                     # a saved structure: the row gives the type and value meanings of its save field
            sf = next((x for x in s['fields'] if x['offset'] == int(f['offset'], 16) and x['size'] == int(f['size'])), None)
            if sf is None:
                s.setdefault('stray', []).append(f"+{int(f['offset'], 16):#x} {f['name']}")
            else:
                sf['type'], sf['values'] = f['type'], name_values(f['name'])
            continue
        s['fields'].append({'offset': int(f['offset'], 16), 'size': int(f['size']), 'type': f['type'], 'name': f['name'],
                            'saved': '', 'values': name_values(f['name'])})
    for s in S.values():
        s['fields'].sort(key=lambda f: f['offset'])
    oh, orows = read_tsv(os.path.join(d, 'objects.tsv'))
    O = {}
    for r in orows:
        o = dict(zip(oh, r))
        O[(o['scope'], o['word'])] = o['structure']
    return S, O

def save_fields(save, path):
    """'records.units', 'records.computer_players.pieces[0].record_fields' (a list of fields), or
    'records.territories/Squares' and 'records.player/Minister slots' (a record nested in a field: its square_fields or
    slot_fields); a field with "saved": false (the last 0xf6 bytes of a territory) is not saved"""
    rec, _, inner = path.partition('/')
    node = save
    for k in rec.split('.'):
        m = re.fullmatch(r'(\w+)\[(\d+)\]', k)
        node = node[m.group(1)][int(m.group(2))] if m else node[k]
    fields = node if isinstance(node, list) else node['fields']
    if inner:
        f = next(f for f in fields if f['name'] == inner)
        fields = next(v for k, v in f.items() if k.endswith('_fields'))
    out = []
    for f in fields:
        out.append({'offset': int(f['offset'], 16), 'size': int(f['size']), 'type': '', 'name': f['name'],
                    'saved': 'no' if f.get('saved') is False else 'yes', 'values': []})
    return out

# ---------------------------------------------------------------- value meanings
VALUE = re.compile(r'(?<![\w.])-?(?:0x[0-9a-fA-F]+|\d+)(?![\w.-])')
ADDRESS = re.compile(r'^-?0x[0-9a-fA-F]{6}$')
COUNT = re.compile(r'^(?:-?(?:0x[0-9a-fA-F]+|\d+)\s+(?:x|values?|words?|entries|bytes?|bits?|squares|records|players|dwords|times)\b'
                   r'|x\s+(?:0x[0-9a-fA-F]+|\d+)\b|-?(?:0x[0-9a-fA-F]+|\d+)$)', re.I)   # a count, a size or a bare number

def value_clause(c):
    """a clause that gives a value: it holds a number that is not an address, and is not a count or a size"""
    c = c.strip()
    plain = re.sub(r'\+\s?' + NUMBER, ' ', c)          # '+ 0x2c' is an offset, not a value
    return bool(c) and any(not ADDRESS.match(v) for v in VALUE.findall(plain)) and not COUNT.match(c)

def clauses(text):
    flat = re.sub(r'[()]', ',', text)
    return [c.strip() for c in re.split(r';|,(?!\d{3}\b)', flat) if c.strip()]   # '22,222' stays one number

def name_values(name):
    """the value meanings in a fields.tsv name's parentheses: 'State (0 draw an entry, 1 wait, ...)'"""
    out = []
    for inner in re.findall(r'\(([^()]*)\)', name):
        out += [c for c in clauses(inner) if value_clause(c)]
    return out

V = r'[+-]?(?:0x[0-9a-fA-F]+|\d[\d,]*)'
ASSIGN_BARE = re.compile(r'^(?:=|set to|cleared to)\s*' + V + r'$')
NOT_MEANING = re.compile(r'^(?:then|by|through|when|while|for|in|on|of|at|each|and|or|else|copied|turned|with|wrapping|'
                         r'signed|unsigned|not|no|only|also|read|written|kept|cleared|set|lowered|raised)\b|^[^A-Za-z]', re.I)
PREFIX = re.compile(r'^(?:(?:or|else|and|also)\s+)*(?:=|set to|cleared to|\|)?\s*', re.I)
ALTERNATIVES = re.compile(r'^(?:bits?\s+)?' + V + r'(?:\s*(?:,|or|to|and)\s*' + V + r')*$')
SINGLE = re.compile(r'^(?:bits?\s+)?' + V + r'$')
REMARKS = [   # (reason, pattern): a clause that matches is a remark of the cell, not a value meaning
    ('arithmetic', re.compile(r'^[+\-/]\s')),                                     # '- 6', '+ 5,000', '/ 16'
    ('how it is written or read', re.compile(r'^(?:=|set to|cleared to)\s*' + V + r'\s+(?:by|through|then|in)\b'
                                             r'|^set to the\b|^(?:tested|compared|read)\b|\b(?:included|filled with|padded with|copied by)\b'
                                             r'|^(?:each )?only when\b')),
    ('a change', re.compile(r'\b(?:lowered|raised|doubled|halved|counted up|counted down|less|off per)\b')),
    ('a size, count or position', re.compile(r'\b(?:[1-9][\d,]*|0x[0-9a-fA-F]+)(?:-byte| bytes?)\b|\bper (?:player|row|place)\b'
                                             r'|\ba row\b|\b\d+ rows? (?:of|x)\b|\bindexed by\b|\bstart 0x|\b16-bit (?:values|costs)\b'
                                             r'|\b(?:player|number|record|slot|index) x 0x[0-9a-fA-F]+\b|^x (?:u8|i8|u16|i16|u32|i32)\b|\bin each of the\b'
                                             r'|^(?:the )?(?:lower|low|high|top) \d+ bits(?: (?:used|kept|cleared|of\b.*))?$'
                                             r'|^,?(?:all |the )?' + V + r' (?:slots|places|technologies|topics|records|entries|resources|players|squares|values)\b')),
    ('an index the routine works on', re.compile(r'^(?:[a-wz]|slots|squares|resources|technologies|territories|places|bars|clips|records|frames|players|'
                                                 r'opcodes|entries|rows|columns)\s+' + V + r'(?:\s|$)'
                                                 r'|^(?:granted |requested )?(?:values?|words?|entry|resource|slot|square|fields?|class|family|operation|script variable)'
                                                 r'\s+' + V + r'(?:\s*(?:to|and|or)\s*' + V + r')*(?:\s+(?:only|follow|counted|of\b.*))?$|^not for class\b')),
    ('another field', re.compile(r'^(?:[a-z]+ )?\+\s?0x[0-9a-fA-F]+\b|[a-z]\s?\+\s?0x[0-9a-fA-F]+\s*:')),
]

def remark(c):
    """why a clause of a cell is a remark and not a value meaning ('' for a value meaning). A value meaning gives a
    value (a number, a bit, a range or alternatives) with what it means or when it is there, or an encoding:
    '0 none', '-1 when not found', 'minister number: 0 Defense', 'bit 0x4 barred', 'square = 6 x row + column', '0 to 100'.
    Remarks: a bare value written or compared ('= 1', 'set to 0', 'or 0'), arithmetic ('- 6'), how it is written or read
    ('set to 0 by memset 0x45f34c'), a change ('lowered by 1 each call'), a size, count or position ('0x56 bytes each',
    '8 per player', '16 slots'), an index the routine works on ('slots 0 to 5', 'resource 4', 'class 10 only') and an
    item of another field ('+0x3c amount 11')."""
    s = c.strip().lstrip(':').strip()
    head, sep, tail = s.partition(': ')
    if sep:
        h = PREFIX.sub('', head, count=1).strip()
        if SINGLE.match(h):
            return ''                     # '4: own_view', 'bit 0x80: part of the building of square + 5'
        if not value_clause(tail):        # the value is in the head, the meaning in the tail: 'not 0: unfinished'
            return remark(head) or ('' if value_clause(head) else 'a label')
        return remark(tail)               # 'minister number: 0 Defense', 'player record + 0x42: player x 0x25e'
    for reason, pat in REMARKS:
        if pat.search(s):
            return reason
    m = PREFIX.match(s)
    rest = s[m.end():].strip()
    if SINGLE.match(rest) or (m.group(0).strip() and ALTERNATIVES.match(rest)):
        return 'a bare value'             # '= 1', 'set to 0', 'or -1', 'else 0', 'bit 0'
    return ''

def cell_values(words, dropped=None):
    """the value meanings of a cell's words after the wording: '(i8 column, 127 after leaving the field)'. A bare
    assignment and the words after it are one clause ('set to -2, wants class 2 artillery'); a clause that remark()
    calls a remark is left out (and added to dropped as (clause, reason) when dropped is a list)."""
    w = words.strip()
    head = wording(w)
    rest = w[len(head):] if head != '(no words)' and w.startswith(head) else w
    cs, out = clauses(rest), []
    i = 0
    while i < len(cs):
        c = cs[i]
        if ASSIGN_BARE.match(c) and i + 1 < len(cs) and not NOT_MEANING.match(cs[i + 1]):
            c, i = c + ', ' + cs[i + 1], i + 1
        i += 1
        if not value_clause(c):
            continue
        why = remark(c)
        if why:
            if dropped is not None:
                dropped.append((c, why))
            continue
        out.append(c)
    return out

# ---------------------------------------------------------------- placing
RECORD_WORDS = re.compile(r'^(?P<word>[A-Za-z][A-Za-z ]*?)\s*\+\s?(?P<off>0x[0-9a-fA-F]+|\d+)(?![\w.])\s*(?P<rest>.*)$', re.S)
INDEX_TERMS = re.compile(r'^(?:\+\s?(?:' + NUMBER + r'\s*[x*]\s*(?:\([^()]*\)|[A-Za-z_]\w*)|\d+(?!x[0-9a-fA-F])[a-z]\w*\b|[A-Za-z_]\w*(?=\s*(?:[(:+]|$)))\s*)+')

def record_field(S, it):
    """A global item whose words are '<a record structure's word> + N <words>' (N hexadecimal or decimal, index terms
    after it skipped) and whose address is that field's address in the structure's array (the address of record r's
    field, so the offset is the address's offset inside its record and N repeats it) names a field:
    (structure, offset, words), else None."""
    m = RECORD_WORDS.match(it['words'])
    if not m:
        return None
    off = number(m.group('off'))
    for s in S.values():
        if s['kind'] != 'record' or m.group('word') not in s['words'] or not re.fullmatch(r'0x[0-9a-f]+', s['base']):
            continue
        base, size = int(s['base'], 16), int(s['size'])
        count = int(s['count']) if s['count'].strip() else 1
        if base <= it['addr'] < base + size * count and (it['addr'] - base) % size == off:
            rest = INDEX_TERMS.sub('', m.group('rest').strip())
            return (s['id'], off, rest.strip())
    return None

def place(R, S, O):
    word_map = {}
    for s in S.values():
        for w in s['words']:
            word_map[w] = s['id']
    ptr_map = {p: s['id'] for s in S.values() for p in s['pointers']}
    uses = collections.defaultdict(list)     # (structure, offset) -> [(routine, name, col, type, words)]
    unplaced = []
    for r in R:
        if r['Status'] != 'written':
            continue
        for col in ('Reads', 'Writes'):
            for it in items(r[col]):
                if it['kind'] == 'global':
                    for s in S.values():
                        if any(a <= it['addr'] < b for a, b in s['ranges']):
                            uses[(s['id'], it['addr'])].append((r['Address'], r['Name'], col, it['type'], it['words']))
                    rf = record_field(S, it)      # '0x4d03c4:u16 battle records + 0x0 battle random seed': a field of record 0
                    if rf:
                        uses[rf[:2]].append((r['Address'], r['Name'], col, it['type'], rf[2]))
                    continue
                if it['kind'] != 'field':
                    continue
                obj = it['obj']
                sid = None
                if obj and obj.startswith('@'):
                    a = int(obj[1:], 16)
                    sid = ptr_map.get(a)
                    block = next((s['id'] for s in S.values() if any(lo <= a < hi for lo, hi in s['ranges'])), None)
                    if sid is None and block:     # '0x4d12b2:u8 cover layer, + 27 x row + column': the block field's address
                        uses[(block, a + it['off'])].append((r['Address'], r['Name'], col, it['type'], it['words']))
                        continue
                    if sid is None:               # objects.tsv: the address as the word
                        sid = O.get((r['Address'], obj[1:])) or O.get(('system ' + r['System'], obj[1:]))
                    if sid is None:               # the address of a record in a record array: that record's fields
                        sid = next((s['id'] for s in S.values() if s['kind'] == 'record' and s['size'] and s['count'].strip().isdigit()
                                    and re.fullmatch(r'0x[0-9a-f]+', s['base']) and int(s['base'], 16) <= a < int(s['base'], 16) + int(s['size']) * int(s['count'])
                                    and (a - int(s['base'], 16)) % int(s['size']) == 0), None)
                elif obj:
                    sid = (O.get((r['Address'], obj)) or O.get(('system ' + r['System'], obj)) or word_map.get(obj))
                else:
                    sid = O.get((r['Address'], '(none)'))
                if sid == '-':
                    continue                  # objects.tsv: not a structure of these pages (a stack buffer, a table)
                if sid is None:
                    unplaced.append((r['System'], r['Address'], r['Name'], col, obj or '(none)', it['off'], it['raw'][:90]))
                    continue
                uses[(sid, it['off'])].append((r['Address'], r['Name'], col, it['type'], it['words']))
    return uses, unplaced

# ---------------------------------------------------------------- pages
def field_at(s, off):
    for f in s['fields']:
        if f['offset'] <= off < f['offset'] + f['size']:
            return f
    return None

def cell_text(t):
    return t.replace('|', '\\|')

def meanings(f, off, U):
    """the Value meanings cell: the field's fields.tsv meanings, then each different one of the cells with the first
    routine that gives it"""
    seen = collections.OrderedDict()
    if f and f['offset'] == off:
        for v in f.get('values', []):
            seen.setdefault(v, '')
    for a, n, c, t, w in U:
        for v in cell_values(w):
            seen.setdefault(v, a)
    return '; '.join(cell_text(v) + (f' ({a})' if a else '') for v, a in seen.items()) or '-'

def page(s, uses):
    L = []
    L.append(f"# {s['title']}\n")
    L.append('Generated by rewrite\\tools\\layouts.py from routines.tsv (Reads and Writes cells), structures.tsv, fields.tsv and save_layout.json; never typed.\n')
    if s['kind'] == 'block':
        L.append(f"Memory: {', '.join(f'{a:#x}-{b:#x}' for a, b in s['ranges'])}. Not saved.\n")
    else:
        save = f"saved: save_layout.json {s['save']}" if s['save'] else 'not saved'
        L.append(f"Memory: {s['base'] or 'none of its own'}; {s['count'] or '?'} records of {s['size']} bytes; {save}.\n")
    keys = sorted({o for (sid, o) in uses if sid == s['id']} | {f['offset'] for f in s['fields']})
    L.append('| Offset | Size | Name | Saved | Read by | Written by | Wordings | Value meanings |')
    L.append('| --- | --- | --- | --- | --- | --- | --- | --- |')
    notes = []
    covered = set()
    for f in s['fields']:
        for b in range(f['offset'], f['offset'] + f['size']):
            covered.add(b)
    shown = set()
    for off in keys:
        f = field_at(s, off)
        U = uses.get((s['id'], off), [])
        if f and f['offset'] != off and not U:
            continue
        if f and f['offset'] == off:
            shown.add(off)
        size = f['size'] if f and f['offset'] == off else ''
        name = f['name'] if f and f['offset'] == off else (f"inside {f['name']} (+{f['offset']:#x})" if f else '**not in the field list**')
        saved = (f['saved'] or 'no') if f else ''
        ftype = f['type'] if f else ''
        def who(col):
            seen = collections.OrderedDict()
            for a, n, c, t, w in U:
                if c != col:
                    continue
                key = a
                tt = t if (t and ftype and t != ftype) else ''
                seen.setdefault(key, (n, set()))
                if tt:
                    seen[key][1].add(tt)
            return ', '.join(f"{a} {n}" + (f" ({'/'.join(sorted(ts))})" if ts else '') for a, (n, ts) in seen.items()) or '-'
        W = collections.Counter(wording(w) for a, n, c, t, w in U if wording(w) != '(no words)')
        first = {}
        for a, n, c, t, w in U:
            first.setdefault(wording(w), a)
        wl = '; '.join(f"`{k}` x{v}" + (f" ({first[k]})" if v == 1 and len(W) > 1 else '') for k, v in W.most_common())
        offs = f'{off:#x}' if s['kind'] == 'block' else f'+{off:#x}'
        L.append(f"| {offs} | {size} | {name} | {saved} | {who('Reads')} | {who('Writes')} | {wl or '-'} | {meanings(f, off, U)} |")
        types = {SIZE.get(t) for a, n, c, t, w in U if t in SIZE}
        if f and f['offset'] == off and types and max(types) > f['size']:
            notes.append(f"- {offs}: read or written as {max(types)} bytes, the field has {f['size']}")
        if len(W) > 1:
            notes.append(f"- {offs}: {len(W)} wordings")
    unused = [f for f in s['fields'] if f['offset'] not in shown and not uses.get((s['id'], f['offset']))]
    L.append('')
    if unused:
        L.append('Fields that no written routine names: ' + ', '.join(f"+{f['offset']:#x} {f['name']}" for f in unused) + '.\n')
    if notes:
        L.append('Notes for the reader:\n' + '\n'.join(notes) + '\n')
    return '\n'.join(L).rstrip() + '\n'

def problems(S, uses, unplaced):
    D, Wn = [], []
    for s in S.values():
        fl = s['fields']
        size = int(s['size']) if s['size'] else None
        for a, b in zip(fl, fl[1:]):
            if a['offset'] + a['size'] > b['offset']:
                D.append(f"{s['id']}: fields +{a['offset']:#x} and +{b['offset']:#x} overlap")
        if size and fl and s['kind'] == 'record' and fl[-1]['offset'] + fl[-1]['size'] > size:
            D.append(f"{s['id']}: field +{fl[-1]['offset']:#x} runs past the record size {size}")
        for x in s.get('stray', []):
            D.append(f"{s['id']}: fields.tsv row {x} is no save field of {s['save']} (offset and size)")
        if not s['save']:
            for (sid, off), U in uses.items():
                if sid == s['id'] and not field_at(s, off):
                    D.append(f"{s['id']}: {off:#x} is used ({U[0][0]}) but not in fields.tsv")
            for f in fl:
                if not uses.get((s['id'], f['offset'])):
                    D.append(f"{s['id']}: field +{f['offset']:#x} {f['name']} is in fields.tsv but no cell uses it")
    complete = {c for s in S.values() for c in s['complete']}
    for u in unplaced:
        (D if u[0] in complete else Wn).append(f"unplaced: system {u[0]} {u[1]} {u[2]} {u[3]}: {u[4]} +{u[5]:#x} | {u[6]}")
    return D, Wn

def where(S, addr):
    """the layout page that holds a global address: a block's page, or a record array's page with the field offset"""
    for s in S.values():
        if any(a <= addr < b for a, b in s['ranges']):
            return f"[{s['id']}]({s['id']}.md)"
        if s['kind'] == 'record' and re.fullmatch(r'0x[0-9a-f]+', s['base']) and s['size']:
            base, size = int(s['base'], 16), int(s['size'])
            count = int(s['count']) if s['count'].strip() else 1
            if base <= addr < base + size * count:
                return f"[{s['id']}]({s['id']}.md) +{(addr - base) % size:#x}"
    return '-'

def globals_page(R, S):
    """every global address the Reads and Writes cells name (a range by its first address): type, meaning, readers,
    writers, and the layout page that holds it"""
    G = collections.defaultdict(list)
    ends = collections.defaultdict(set)
    for r in R:
        if r['Status'] != 'written':
            continue
        for col in ('Reads', 'Writes'):
            for it in items(r[col]):
                if it['kind'] == 'global':
                    G[it['addr']].append((r['Address'], r['Name'], col, it['type'], it['words']))
                    if it.get('end'):
                        ends[it['addr']].add(it['end'])
    L = ['# Global variables\n',
         'Generated by rewrite\\tools\\layouts.py from the Reads and Writes cells of routines.tsv (every item `0xADDR:<type> <words>` '
         'or `0xADDR-0xEND <words>` of a written routine); never typed. Type: every type the cells give (empty: none given). '
         'Meaning: every different wording, cut before an operation or remark, with its count. Page: the layout page whose '
         'block or record array holds the address.\n',
         f'{len(G)} addresses.\n',
         '| Address | Type | Meaning | Read by | Written by | Page |',
         '| --- | --- | --- | --- | --- | --- |']
    for addr in sorted(G):
        U = G[addr]
        types = '/'.join(sorted({t for a, n, c, t, w in U if t})) or '-'
        W = collections.Counter(wording(w) for a, n, c, t, w in U)
        mean = '; '.join(f"`{cell_text(k)}`" + (f" x{v}" if v > 1 else '') for k, v in W.most_common())
        def who(col):
            seen = collections.OrderedDict()
            for a, n, c, t, w in U:
                if c == col:
                    seen.setdefault(a, n)
            return ', '.join(f"{a} {n}" for a, n in seen.items()) or '-'
        span = f"{addr:#x}" + ''.join(f"-{e:#x}" for e in sorted(ends[addr])[-1:])
        L.append(f"| {span} | {types} | {mean} | {who('Reads')} | {who('Writes')} | {where(S, addr)} |")
    return '\n'.join(L) + '\n'

def build(args):
    R = load_routines(args.routines)
    save = json.load(open(args.save_layout, encoding='utf-8'))
    S, O = load_structures(args.dir, save)
    uses, unplaced = place(R, S, O)
    pages = {s['id'] + '.md': page(s, uses) for s in S.values()}
    pages['global_variables.md'] = globals_page(R, S)
    D, Wn = problems(S, uses, unplaced)
    idx = ['# Record-layout pages\n', 'Generated by rewrite\\tools\\layouts.py (DESIGN.md section 8); one page per structure of structures.tsv.\n']
    for s in S.values():
        idx.append(f"- [{s['title']}]({s['id']}.md)")
    idx.append('\nAnd every global address the cells name, with its type, meaning, readers and writers: [Global variables](global_variables.md).')
    idx.append(f"\nCell items not placed: {len(unplaced)} (run layouts.py --unplaced).\n")
    pages['README.md'] = '\n'.join(idx)
    return pages, D, Wn, unplaced

def main():
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--build', action='store_true'); g.add_argument('--check', action='store_true'); g.add_argument('--unplaced', action='store_true')
    p.add_argument('--routines', default=os.path.join(HERE, '..', 'pseudocode', 'routines.tsv'))
    p.add_argument('--save-layout', default=os.path.join(HERE, '..', 'data', 'save_layout.json'))
    p.add_argument('--dir', default=os.path.join(HERE, '..', 'pseudocode', 'layouts'))
    p.add_argument('--out', help='write the pages here instead of --dir (for a test build)')
    p.add_argument('--system')
    a = p.parse_args()
    pages, D, Wn, unplaced = build(a)
    if a.unplaced:
        for u in unplaced:
            if a.system is None or u[0] == a.system:
                print(f"system {u[0]} {u[1]} {u[2]} {u[3]}: {u[4]} +{u[5]:#x} | {u[6]}")
        print(len(unplaced), 'unplaced')
        return
    out = a.out or a.dir
    if a.build:
        os.makedirs(out, exist_ok=True)
        for n, t in pages.items():
            open(os.path.join(out, n), 'w', encoding='utf-8', newline='\n').write(t)
        print('pages written:', len(pages), 'in', out)
    else:
        for n, t in pages.items():
            fp = os.path.join(a.dir, n)
            old = open(fp, encoding='utf-8').read() if os.path.exists(fp) else None
            if old != t:
                D.append(f"page {n} differs from a fresh build" if old is not None else f"page {n} missing")
    for d in D:
        print('difference', d)
    per = collections.Counter(w.split(' ')[2] for w in Wn if w.startswith('unplaced: system '))
    for w in Wn:
        if not w.startswith('unplaced: '):
            print('warning', w)
    if per:
        print('warning unplaced items by system (systems not yet declared complete; list them with --unplaced --system N):', ', '.join(f'{k}: {v}' for k, v in sorted(per.items(), key=lambda x: int(x[0]))))
    print(f"{len(D)} differences, {len(Wn)} warnings")
    sys.exit(1 if (a.check and D) else 0)

if __name__ == '__main__':
    main()
