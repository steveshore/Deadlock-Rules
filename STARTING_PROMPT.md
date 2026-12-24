# Starting prompt

Copy everything below the line into a new session and fill in the last part. Give the session access to this folder.

---

You are going to write a web remake of Deadlock: Planetary Conquest (Accolade, 1996). The first version must reproduce the original: its rules, results, random numbers, screens, controls and timing, but with the original's errors corrected. Every error I want corrected is listed with its correction. Other improvements come later and only when I ask for them.

Everything known about the original is in the folder `Deadlock Documentation`. It was read from the original program's code, so you do not need the program or the web to learn the rules.

**Before you do anything else, read in this order:**
1. `README.md` (what is where, the ids, what to do when sources disagree)
2. `rules/remake_decisions_rev134.md` (what I have decided; where it departs from the original on purpose, it comes before the other documents; a row marked Proposed or Open is not decided, and until I decide it the original's way holds wherever the documentation describes one). `rules/original_errors.md` has the exact steps for each corrected error; search it by address, do not load it whole
3. `systems/index.md`
4. `pseudocode/README.md`, the parts "Names and wording" and "Conventions of the pseudocode"
5. `review/DESIGN_QUESTIONS.md` (the design questions; a row whose State is Open waits for my answer)

Then, first thing, go through the open design questions with me: every row of `review/DESIGN_QUESTIONS.md` whose State is Open, and the rows of the remake decisions marked Proposed or Open. Put each in plain words with your recommendation, and wait for my answers before any other design or building work. If I put a question off, the original's way holds for it. When none is open, skip this step.

After that, tell me in a short summary how you understand the task, and any other decision you need from me before the work below can start. Ask only what the folder does not answer. If the task needs none, go on with it; otherwise wait for my answers.

**How to work**
- The documentation folder is read-only. Write the remake in its own project folder.
- For each piece of work: read the system's document, then its pseudocode files in build order (`pseudocode/<system>/BUILD_ORDER.md`), then the data files they name.
- Port the pseudocode faithfully: number sizes and signs, rounding toward zero, overflow, the order of steps, and the order and number of random draws. Do not simplify a step because its purpose is unclear. A faulty-looking step is how the original behaves.
- Before you port a routine, search `rules/original_errors.md` for its address. If an error is listed there, write both the original's step and the correction, with one switch for each error number: tests against the original run with the switches off, the game runs with them on, and each correction gets a test of its own. If a step looks wrong and is not listed, port it as it is and tell me.
- Keep the original's address of each ported routine in a comment (for example `0x423c2d`), so that every line can be traced back.
- Read tables from `data/`. Do not type numbers from memory.
- Check each ported routine with its vectors in `tests/`, and whole turns with `tests/turns/`. A routine without vectors needs tests you derive from its pseudocode; say that they are derived.
- `worked_examples/` shows ported routines and drawn screens that were compared with the original. Look there when a piece of pseudocode is hard to turn into code, but port from the pseudocode.
- Compare screens with `screens/exact/` and movement with `recordings/`.
- The files are large. Search for a rule id, an address or a word and read the paragraph around it. Never load `rules/`, `pseudocode/routines.tsv`, `data/data_section.json` or a system document whole.
- The original pictures, videos and sounds in `media/` are private reference. Do not put them in anything that will be published.

**What you must not do**
- Do not guess. If the folder does not answer a question, search `review/open_items.tsv`, then tell me what is missing and where you looked.
- Do not change a rule to make it better, fairer or easier to write without asking me.
- Do not report something as done that you have not checked. Say what you ran and what it showed.

**Your task now:**

[Describe the task here. For a first session, for example: "Propose the order in which to build the remake and the first milestone, with how we will know that it is right."]
