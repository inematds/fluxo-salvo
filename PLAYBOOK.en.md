# Fluxo salvo Playbook

You’ll build a local reader that turns recurring sequences in agent logs into proposed procedures. Once you approve a sequence, the reader can export it to a skill file.

```text
JSONL logs → call + result → sequence within a turn
           → count by session → preview → approval → SKILL.md
```

## Before you start

Use Python 3.10+ and Git. The kit passed its tests on Linux on December 20, 2026. The code requires no account, key, paid service, or third-party library.

## File tree

```text
fluxo-salvo/
├── fluxo_salvo.py       # readers, counting, and preview/export
├── exemplos/            # two synthetic Claude sessions and one synthetic Codex session
├── testes/test_fluxo.py # regression tests for parsing, repetition, and approval
├── README.md            # usage and limitations
└── guia/                # Roadmap
```

## 1. Set up the folder

**You.** Download the reader and test fixtures into a new folder.

```bash
git clone https://github.com/inematds/fluxo-salvo
cd fluxo-salvo
python3 -m py_compile fluxo_salvo.py
```

**Check** that the command exits with code zero.

## 2. Build the readers

**You or your agent.** In [fluxo_salvo.py](fluxo_salvo.py), adapt `eventos` for each source. Store each call under its record key and update its state when the result arrives. In `ler`, preserve turn boundaries.

> Use the JSONL examples to turn records into call, result, and turn-start events. Match calls and results by ID. Treat failures and incomplete results as distinct states. Output only predefined development categories. Include a synthetic test for each new format.

**Check** that `python3 -m unittest discover -s testes` passes and the incomplete example remains classified as uncertain.

## 3. Count sessions and build the preview

**You or your agent.** In `descobrir`, build sequences within a turn, discard identified reversals, and collect a set of sessions for each sequence. Use a single ID per session even if its file is copied.

> From the matched events, find sequences of two to six steps with observed results in at least two sessions. Split a sequence wherever a step lacks sufficient evidence. Cover the case of a copied session. Show the steps before writing the file.

**Check** that `python3 fluxo_salvo.py exemplos` displays `buscar,ler,diff (3 sessões)`.

## 4. Approve and export

**You.** Review the description and approve the exact sequence shown.

```bash
mkdir -p resultado
python3 fluxo_salvo.py exemplos --aprovar buscar,ler,diff --saida resultado/SKILL.md
```

**Check** that `SKILL.md criada` appears. A second attempt at the same destination fails and leaves the existing file intact.

## Operation and adjustments

Run the kit manually. For a report that omits the steps, use `python3 fluxo_salvo.py exemplos --agregado`. The command prints counts, and you can run it on your own schedule. The kit starts no services.

If the preview is empty, check that the folder contains JSONL files and try again with `exemplos`. If the reader doesn’t recognize a new format, start by adding a synthetic sample and a test. To recognize another operation, update the catalog in a local copy and review the parameters before installing the skill.