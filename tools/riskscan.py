"""Risk scan for the review phase (REVIEW_DESIGN.md, step 1; prototype Deadlock Work\\s170\\riskscan.py, session 170).

Scores every routine still to be reviewed by reading (status written, drafted or to do) from signals already in
the project files; no model is used. The score sets how much checking the routine gets:
  7 or more: high (a blind second reading by a top-level reviewer, and the emulator test where it can run on its own);
  4 to 6: medium (a blind second reading by a mid-level reviewer); 3 or less: low (the claim check, and a reading of
  one in ten picked at random).
Signals and weights (WEIGHTS below; REVIEW_DESIGN.md says how they are tuned after the first round):
  random draws in the Random cell +3; a gameplay system (1, 3 to 12) +2; much arithmetic in its machine code
  (multiplies, divides, shifts, sign extension, floating point: 8 or more such instructions, or more than 8 in
  100) +2; longer than 1,500 bytes +1; 6 or more callers +1; words of doubt in its routine file ("not traced",
  "not checked", "probably", "unclear" ...) +2; a doubtful spec or UI doc sentence naming its address +2;
  callees still to do (a `# to do` mark in its file) +1; changed by an unattended session (an address in the Changes
  part of a REVIEW_LOG_<N>.md) +2; tracker row Needs review, Partly documented or To do +2; status drafted -1.
Library, C runtime and not needed routines are not scored (the claim check covers them).

Run (cd rewrite\\tools):
  python -I -X utf8 riskscan.py --pseudocode ..\\pseudocode --asm code.asm --inventory inventory.tsv
      --spec spec.txt --ui ui.txt --logs <folder of REVIEW_LOG_*.md> --out ..\\review\\risk.tsv
Writes the TSV (score, class, address, name, system, status, reasons; highest first) and prints the class counts.
Standard library only.
"""
import argparse
import re
from collections import Counter
from pathlib import Path

GAMEPLAY_SYSTEMS = {1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}
WEIGHTS = {
    'random draws': 3,
    'gameplay system': 2,
    'arithmetic': 2,
    'long': 1,
    'many callers': 1,
    'doubt in its file': 2,
    'doubtful document sentence': 2,
    'callees to do': 1,
    'changed unattended': 2,
    'tracker status': 2,
    'drafted': -1,
}
HIGH, MEDIUM = 7, 4                 # score limits of the classes
LONG_BYTES = 1500
MANY_CALLERS = 6
ARITHMETIC_COUNT, ARITHMETIC_SHARE = 8, 0.08
# words of doubt (session 170: "may be" describes values, as in "may be 0", and "unknown" is a game term)
DOUBT = re.compile(r'\b(not traced|not checked|probably|likely|appears to|seems|unclear|not sure|presumably|untested|guess)\b', re.I)
ARITHMETIC = re.compile(r'\b(imul|idiv|div|mul|sar|shr|shl|cdq|movsx|fild|fmul|fdiv|fistp|sbb|adc)\b')
ADDRESS = re.compile(r'0x4[0-9a-f]{5}\b')
TRACKER_STATUSES = ('Needs review', 'Partly documented', 'To do')


def risk_class(score):
    return 'high' if score >= HIGH else 'medium' if score >= MEDIUM else 'low'


def read_routines(path):
    lines = [l for l in Path(path).read_text(encoding='utf-8').splitlines() if l and not l.startswith('#')]
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:]]


def listing_lines(path):
    """code.asm lines and the line index of each instruction address."""
    lines = Path(path).read_text(encoding='utf-8', errors='replace').splitlines()
    first = {}
    for i, line in enumerate(lines):
        m = re.match(r'\s*([0-9a-f]{6,8}):', line)
        if m:
            first.setdefault(int(m.group(1), 16), i)
    return lines, first


def arithmetic_count(lines, first, start, length):
    if start not in first:
        return 0, 0
    end = start + length
    arithmetic = instructions = 0
    for line in lines[first[start]:first[start] + 4000]:
        m = re.match(r'\s*([0-9a-f]{6,8}):', line)
        if m and int(m.group(1), 16) >= end:
            break
        instructions += 1
        arithmetic += bool(ARITHMETIC.search(line))
    return arithmetic, instructions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pseudocode', required=True, help='rewrite\\pseudocode (routines.tsv and the routine files)')
    ap.add_argument('--asm', required=True, help='code.asm')
    ap.add_argument('--inventory', required=True, help='inventory.tsv (the tracker)')
    ap.add_argument('--spec', required=True)
    ap.add_argument('--ui', required=True)
    ap.add_argument('--logs', required=True, help='folder holding REVIEW_LOG_<N>.md')
    ap.add_argument('--out', required=True, help='risk.tsv')
    a = ap.parse_args()
    pseudocode = Path(a.pseudocode)
    routines = read_routines(pseudocode / 'routines.tsv')
    lines, first = listing_lines(a.asm)

    unattended = set()
    for f in Path(a.logs).glob('REVIEW_LOG_*.md'):
        text = f.read_text(encoding='utf-8')
        text = text.split('\n## Changes', 1)[-1]          # not the start checks (facts.py 0x4125bb)
        unattended |= set(ADDRESS.findall(text))
    texts = Path(a.spec).read_text(encoding='utf-8') + Path(a.ui).read_text(encoding='utf-8')
    doubtful = Counter()
    for sentence in re.split(r'(?<=[.;])\s', texts):
        if DOUBT.search(sentence):
            for address in ADDRESS.findall(sentence):
                doubtful[address] += 1
    tracker = {}
    for l in Path(a.inventory).read_text(encoding='utf-8').splitlines()[1:]:
        p = l.rstrip('\r').split('\t')
        if len(p) > 4:
            tracker[p[0]] = p[4]

    out = []
    for r in routines:
        status = r.get('Status', '')
        if status not in ('written', 'drafted', 'to do'):
            continue
        address = r['Address']
        system = int(r.get('System') or -1)
        rng = r.get('Range', '').split()
        length = int(rng[1]) if len(rng) > 1 else 0
        reasons, score = [], 0

        def add(signal, text):
            nonlocal score
            score += WEIGHTS[signal]
            reasons.append(text)
        random_cell = r.get('Random', '').strip()
        if random_cell and 'none' not in random_cell.lower():
            add('random draws', 'random draws')
        if system in GAMEPLAY_SYSTEMS:
            add('gameplay system', 'gameplay system %d' % system)
        arithmetic, instructions = arithmetic_count(lines, first, int(address, 16), length)
        if arithmetic >= ARITHMETIC_COUNT or (instructions and arithmetic / instructions > ARITHMETIC_SHARE):
            add('arithmetic', 'arithmetic %d of %d instructions' % (arithmetic, instructions))
        if length > LONG_BYTES:
            add('long', 'long (%d bytes)' % length)
        callers = len([x for x in r.get('Called by', '').split(';') if x.strip()])
        if callers >= MANY_CALLERS:
            add('many callers', '%d callers' % callers)
        f = pseudocode / r['File'] if r.get('File') else None
        if f and f.exists():
            body = f.read_text(encoding='utf-8')
            words = len(DOUBT.findall(body))
            if words:
                add('doubt in its file', '%d words of doubt in its file' % words)
            if '# to do' in body:
                add('callees to do', 'callees to do')
        if address in unattended:
            add('changed unattended', 'changed by an unattended session')
        if doubtful[address]:
            add('doubtful document sentence', '%d doubtful spec or UI doc sentences' % doubtful[address])
        t = tracker.get(r.get('Tracker', ''), '')
        if t in TRACKER_STATUSES:
            add('tracker status', 'tracker %s' % t)
        if status == 'drafted':
            add('drafted', 'drafted')
        out.append((score, address, r.get('Name', ''), system, status, '; '.join(reasons)))

    out.sort(key=lambda x: (-x[0], x[1]))
    with open(a.out, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('score\tclass\taddress\tname\tsystem\tstatus\treasons\n')
        for o in out:
            fh.write('%d\t%s\t%s\t%s\t%d\t%s\t%s\n' % (o[0], risk_class(o[0]), o[1], o[2], o[3], o[4], o[5]))
    counts = Counter(risk_class(o[0]) for o in out)
    print('routines scored: %d; high %d, medium %d, low %d' % (len(out), counts['high'], counts['medium'], counts['low']))
    print('addresses in doubtful document sentences: %d; addresses changed by unattended sessions: %d'
          % (len(doubtful), len(unattended)))


if __name__ == '__main__':
    main()
