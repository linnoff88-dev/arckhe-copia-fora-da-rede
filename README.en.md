# 🗄️ Offline Backup

[![Offline Backup](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-copia-fora-da-rede/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

A free kit for keeping a copy of your files offline, on an external hard drive that stays unplugged in a drawer. It’s for anyone who keeps their photos, documents, and work only on their computer and in the cloud, with everything connected. The program copies your folders to a dated folder on the drive, checks each copied file against the original, and tells you when your next backup is overdue. It’s a way to apply the idea behind microfilm at home, as Kodak prepares to make microfilm again. You’ll need an external hard drive and, for the easiest setup, Claude Code or Codex.

## 📖 User guide

Full guide and step-by-step instructions at **https://linnoff88-dev.github.io/arckhe-copia-fora-da-rede/guia/en/**

🎬 Short video: [Kodak is going back to microfilm, and your offline copy](https://www.youtube.com/watch?v=qdhqH1GnvIg)

## What’s in the kit

| File | Purpose |
|---|---|
| [`kit/copia_gaveta.py`](kit/copia_gaveta.py) | Copies files to a dated folder on the drive, verifies them using SHA-256 hashes, and tells you when the last backup is out of date |
| [`kit/CHECKLIST.md`](kit/CHECKLIST.md) | What to do once, with each backup, and every six months. You can follow it manually without the program |
| [`kit/PEDIDO-PARA-IA.md`](kit/PEDIDO-PARA-IA.md) | The prompt to paste into Claude Code or Codex |
| [`tests/`](tests/) | 10 automated tests |

## Prompt to paste into the AI

With the drive connected, open Claude Code or Codex in a folder of your own and paste the following.

```text
Read the repository at https://github.com/linnoff88-dev/arckhe-copia-fora-da-rede (the README, kit/CHECKLIST.md, and kit/copia_gaveta.py) and explain in plain language what it does and what it doesn’t do. Don’t install, copy, or delete anything until I say yes. Then download the kit into a folder of mine, run the tests, and show me that they passed. Ask me which folders I can’t afford to lose and which drive is the external one. Run the backup with --simular first and show me how many files it would copy and how much space it would use. Once I say yes, make the backup and show me the verification results. At the end, remind me to eject and unplug the drive, and help me set a monthly reminder in my calendar. Never delete anything, either on the computer or on the drive.
```

## What the kit doesn’t promise

- **That the backup will last for centuries.** Kodak says its microfilm lasts 500 years when developed and stored to archival standards. Hard drives last for years, which is why you should verify the backup every six months.
- **Protection against fire, water damage, or theft of the drive.** That requires a second backup stored at a different address.
- **That it’s impossible to hack.** While the drive is offline, nobody can delete its files remotely. If the computer has already been compromised when you run the backup, the new copy may be corrupted. That’s why the kit never deletes older backups.

---

## Technical setup

**Prerequisites**  
Python 3.8 or newer. The program uses only the standard library, so there’s nothing to install with pip. Tested on Linux with Python 3.12 on December 15, 2026. The code uses `pathlib` for all paths, so it should run on macOS and Windows, though it hasn’t been tested on either.

```bash
git clone https://github.com/linnoff88-dev/arckhe-copia-fora-da-rede.git
cd copia-fora-da-rede
python3 -m unittest discover -s tests -v      # 10 tests
```

### Commands

```bash
# 1. preview what would be copied without writing anything
python3 kit/copia_gaveta.py copiar ~/Documentos /media/meu-hd --nome documentos --simular

# 2. copy and verify (creates /media/meu-hd/documentos-AAAA-MM-DD/)
python3 kit/copia_gaveta.py copiar ~/Documentos /media/meu-hd --nome documentos

# 3. recheck an older backup (every six months)
python3 kit/copia_gaveta.py conferir /media/meu-hd/documentos-2026-12-15

# 4. when was the last successful backup? (warns if it was more than 30 days ago)
python3 kit/copia_gaveta.py situacao /media/meu-hd --dias 30
```

On Windows, the external drive usually has a drive letter. Run `python kit\copia_gaveta.py copiar "C:\Users\voce\Documents" E:\ --nome documentos`.

### How it works

- **Dated backups.** Each run creates `<nome>-AAAA-MM-DD` (with `-2`, `-3`, and so on for additional backups on the same day). The program never overwrites or deletes anything.
- **Manifest.** The backup contains `MANIFESTO.sha256` in `sha256sum` format. On Linux, you can also verify it with `sha256sum -c MANIFESTO.sha256`.
- **Verification.** After copying, the program reads each file back from the drive and checks it against the original file’s hash. It exits with code 0 if everything matches and code 1 if anything differs or is missing.
- **Log.** `REGISTRO.csv` is at the root of the drive, with one row per backup (date, folder, source, files, bytes, files verified, and result). The `situacao` command reads this file.
- **Safeguards.** The program refuses to run if the drive is disconnected (the folder doesn’t exist), the destination is inside the source folder, or there isn’t enough space. It skips symbolic links.

### What the tests cover

The tests cover copying and verification, preservation of an earlier backup on the same day, dry runs with `--simular` that write nothing, rejection of destinations inside the source folder and disconnected drives, detection of corrupted and missing files, folders without a manifest, status checks for missing, current, and overdue backups, and the full command-line workflow (`copiar`, `conferir`, `situacao`). They also cover filenames with accented characters.

## The process, start to finish

🧠 You (with AI help if you like) · ⚙️ The program · 🤖 The AI (Claude Code or Codex).

| # | Step | Command | Who |
|---|---|---|---|
| 1 | Choose the folders you can’t afford to lose and set aside a dedicated drive | — (`kit/CHECKLIST.md`) | 🧠 |
| 2 | Download the kit and run the tests | `git clone …` + `python3 -m unittest discover -s tests` | 🤖 or 🧠 |
| 3 | Connect the drive and run a dry run | `copia_gaveta.py copiar <pasta> <hd> --nome <nome> --simular` | ⚙️ (🧠 connects the drive) |
| 4 | Copy and verify | `copia_gaveta.py copiar <pasta> <hd> --nome <nome>` | ⚙️ |
| 5 | Eject, unplug, and store the drive somewhere away from the computer | — | 🧠 |
| 6 | Each month, check whether a backup is due and repeat steps 3–5 | `copia_gaveta.py situacao <hd>` | ⚙️ + 🧠 |
| 7 | Every six months, recheck the oldest backup | `copia_gaveta.py conferir <hd>/<pasta-com-data>` | ⚙️ |

## Three views

- **Roadmap (understand).** Read the [guide](https://linnoff88-dev.github.io/arckhe-copia-fora-da-rede/guia/en/).
- **Kit (use).** Use the files in this repository.
- **Playbook (build from scratch).** The kit is a single-file program, and this README already explains how it works.

---

ARCKHÉ AI — open and free content at https://arckhe