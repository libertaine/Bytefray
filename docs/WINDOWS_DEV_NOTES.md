# Windows Development Notes

Current development: Python 3.11–3.14; primary development/build Python 3.13.
Stable 3.15 is advisory, unqualified. Python 3.10 is retired from new development.
See [Python support and qualification policy](CI.md); published release records
retain their historical support declarations.


Notes specific to developing Bytefray on Windows, where behavior otherwise
matches [CONTRIBUTING.md](../CONTRIBUTING.md) and the root
[README.md](../README.md) quick start.

## Running tests

Just run:

```
python -m pytest
```

No extra flags are required. `pytest.ini` points both pytest's cache
(`cache_dir`) and its `tmp_path` base (`--basetemp` in `addopts`) at
repo-local, git-ignored directories (`.pytest-cache/`, `.pytest-tmp/`)
instead of the OS defaults (`.pytest_cache/` in the repo root, and
`%TEMP%\pytest-of-<user>` / `$TMPDIR/pytest-of-<user>` for `tmp_path`).

This was added after a Windows checkout was found where both OS-default
locations had been left behind by a different tool/account with an ACL that
excluded the normal interactive user entirely -- `pytest` failed outright
with `PermissionError: [WinError 5] Access is denied`, and even `icacls`/
`Get-Acl` couldn't read the offending directories' permissions to diagnose
them further. Rather than take ownership of or delete directories a
different account created (not warranted for a one-off local conflict),
pointing pytest at fresh, repo-owned paths sidesteps the conflict
entirely, is portable to Linux (CI runners are ephemeral, so this has no
effect there beyond the cache/temp directories moving), and requires no
per-developer setup.

If `python -m pytest` still fails with a permission error on temp/cache
paths on some other machine, the same class of problem (a stale directory
with the wrong owner/ACL) is the first thing to check -- not a Bytefray
bug.

## Running mypy

```
mypy engine/src/battle_engine
mypy client/src/battle_client
```

`pyproject.toml`'s `[tool.mypy]` section sets `mypy_path` to both
`engine/src` and `client/src`, so these resolve `battle_engine.*` /
`battle_client.*` imports across the two src-layout package roots without
needing a manually-exported `MYPYPATH` environment variable in your shell.

This matters more on Windows than Linux: a Windows `pip install -e .`
observed here produced a PEP 660 hook-based editable install (a generated
`__editable__...finder.py` registered as an import hook), which mypy's
static import resolution does not execute -- so without `mypy_path`,
checking a `client/` file standalone failed with
`Cannot find implementation or library stub for module named
"battle_engine.replay"` even though the package imports fine at runtime.

The obsolete `app/match_runner.py`, `battle_engine.legacy`, and unused legacy
Pygame canvas adapter were removed during the v1.4 dead-code audit. The
maintained interactive viewer is `bytefray replay --renderer pygame` or
`bytefray-replay-viewer.exe`. The top-level `_legacy/` tree is different: it
remains an explicitly retained, characterized historical migration fixture.

## Retained research evidence and pytest temporary directories

Pytest empties an existing `--basetemp` when a test first uses it. The root
`conftest.py` refuses a base directory that equals, contains, or sits inside
an existing retained evidence location listed in
[the basetemp policy](../tools/qualification/pytest_basetemp.json).
The check compares the supplied path and its resolved target, including NTFS
junctions and directory symlinks.

If the default `.pytest-tmp` contains retained evidence, pass a fresh,
disposable path with `python -m pytest --basetemp=.pytest-tmp/maintenance-scratch`
or use a disposable path outside the checkout. Pytest can erase that path on
a later run, so keep retained output elsewhere.
