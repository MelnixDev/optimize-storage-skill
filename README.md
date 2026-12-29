# Optimize Storage Skill

Keep one useful copy of a result, resume interrupted jobs and review temporary files before cleanup. This small, local skill gives coding assistants storage rules and an optional read-only duplicate scanner.

## Try it

> $optimize-storage Help me save space in this project.

The instructions work without Python. There is no daemon or background cleanup. The skill applies when your assistant reads it. It cannot police unrelated processes.

## Install

[See the animated example](https://melnixdev.github.io/optimize-storage-skill/) or install with the Skills CLI.

```sh
npx skills add MelnixDev/optimize-storage-skill
```

### Manual installation

Create an `optimize-storage` directory in your client's skills folder. Copy these three files, preserving the subdirectories, or extract the [three-file package](docs/optimize-storage.zip) there. Inspect the files first and avoid overwriting local edits.

- [SKILL.md](SKILL.md) guides the workflow.
- [references/best-practices.md](references/best-practices.md) covers crawls, logs, datasets, media and builds.
- [scripts/scan.py](scripts/scan.py) estimates duplicate bytes using the Python standard library.

For project instructions such as AGENTS.md, add this line if you want the skill used routinely.

> Use optimize-storage before large downloads, batch processing and scratch cleanup. Preserve originals, checkpoints and verified backups. Propose changes before deleting existing data.

## Try a scan

From the skill folder, pass a trusted, stationary local directory. Use Python 3.10 or later.

```sh
python3 -I -B scripts/scan.py "/path/to/scratch"
```

On Windows with the Python launcher, use `py -3 -I -B scripts/scan.py "C:\work\scratch"`. Read [the safety limits](SECURITY.md) before scanning. The scanner reports aggregate counts in JSON. Exit 0 means the eligible scan finished, 1 means partial coverage, and 2 means invalid input. Check both errors and limit_reached.

## One project, 774 repeated copies

A local macOS scan counted 2,053 eligible files totaling 300,892,011 bytes. Of those, 774 copies accounted for 41,711,433 bytes beyond the first copy of each distinct file. Keeping one copy per digest would represent 259,180,578 logical bytes. Some workflows need independent copies. The scan changed no files and reclaimed no space.

The scanner streams 256 KiB chunks into SHA-256. It counts only regular single-link files of at least 4 KiB, skipping dot names inside the root, vendor, node_modules, links and different device IDs. Logical byte counts do not account for filesystem block sharing or compression.

## Test

Run `python -B -m unittest discover -s tests -v` from the repository. Fixtures are synthetic. CI targets macOS, Windows and Linux with Python 3.10, 3.12 and 3.14. A configured target alone does not establish compatibility.

## License

[MIT](LICENSE). The site includes [lottie-web under its own MIT license](docs/player-license.txt).
