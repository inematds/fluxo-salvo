# Fluxo salvo

**[Português](README.md) · [English](README.en.md) · [Español](README.es.md)**

[![Fluxo salvo](guia/assets/banner-en.jpg)](https://inematds.github.io/fluxo-salvo/guia/en/)


## What it is

When you ask AI to do the same task again, you can reuse the steps that worked before. Fluxo salvo is a kit for people who use coding agents and want to turn recurring routines into reusable instructions. It reads the logs on your computer, finds sequences that appeared in different sessions, and shows which ones could become skills. You decide whether to save a proposal. All you need is Python 3.10 or later and a folder of logs or the examples included in the kit.

[Guide and Roadmap](https://inematds.github.io/fluxo-salvo/guia/en/) · [Build from Scratch (Playbook)](PLAYBOOK.en.md) · [Kit](fluxo_salvo.py)

🎬 Video (45 s, in Portuguese): [Save the way that worked](https://www.youtube.com/watch?v=TvIovyDFbcM)

All three views are available. The Roadmap is in the guide, the Playbook explains how to build the project, and the Kit includes the log reader and tests.

> Run Fluxo salvo with the project examples and show me the proposed sequence. Explain why each step was included. Stop at the preview and wait for my decision before exporting.

---

## Technical setup

You'll need Python 3.10 or later and Git to clone the repository. The kit uses the Python standard library and runs locally. In preview mode, it writes only to the terminal. Log folder locations depend on your configuration.

## The process, from start to finish

| Step | Command | Who |
|---|---|---|
| 1. Download | `git clone https://github.com/inematds/fluxo-salvo && cd fluxo-salvo` | You |
| 2. Run the tests | `python3 -m unittest discover -s testes` | Script |
| 3. Preview the synthetic examples | `python3 fluxo_salvo.py exemplos` | Script |
| 4. Measure patterns in your logs | `python3 fluxo_salvo.py ~/.claude/projects --limite-arquivos 40 --agregado` | Script |
| 5. View proposals from your local logs | `python3 fluxo_salvo.py ~/.claude/projects --limite-arquivos 40` | You |
| 6. Approve the example proposal | `mkdir -p resultado && python3 fluxo_salvo.py exemplos --aprovar buscar,ler,diff --saida resultado/SKILL.md` | You |

You can pass multiple folders. To include Codex, add the sessions folder configured for your installation, such as `~/.codex/sessions`. The `--min-sessoes` flag raises the minimum number of independent sessions required.

### What the preview shows

The synthetic sequence `buscar,ler,diff` appears in three sessions. The descriptions explain what to do at each step. To export the proposal, enter the labels in the exact order shown. The output is a skill you invoke manually. If the destination already exists, the program preserves the existing file. Before installing the skill, adapt the text to your routine and check the permissions the task requires.

### What was measured

On December 20, 2026, seven tests passed on this machine. The combined sample scan read 40 JSONL files, identified 35 distinct sessions, and returned one proposal. The run used `--agregado` and `--limite-arquivos 40`. The synthetic data is independent of this sample.

### Limitations

- Detects patterns of up to six recognized development operations per turn. Consecutive operations in the same category count as one. Two different routines may have the same sequence of categories.
- Matches calls to results by their identifiers. A tool result indicates that the operation finished. Human validation is still required.
- Ignores failed calls. Uncertain results and uncategorized operations break the sequence. If the program detects a successful revert, it discards the turn containing the revert and any earlier edit turns in the same session. Reverts made through free-form text or outside the logs require manual review.
- The preview and the skill use fixed descriptions in Portuguese. They omit arguments, paths, full commands, text, and output from the logs.

Free online at [inema.club](https://inema.club).