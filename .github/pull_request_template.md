## Summary

Describe the problem and the approach. Link the related issue if there is one.

## Type of change

- [ ] Bug fix
- [ ] New capability (new `ACTIONS` entry)
- [ ] Refactor (no behaviour change)
- [ ] Documentation
- [ ] Tooling / CI

## How it was verified

- [ ] `python -m py_compile jarvis.py hud.py`
- [ ] `.\run.ps1 --text` (command pipeline without a microphone)
- [ ] HUD renders and updates correctly
- [ ] Relevant voice command tested in `.\run.ps1`

Describe the exact command(s) and the observed result:

```text
Hey Jarvis, ...
```

## Safety checklist

- [ ] No arbitrary shell-execution action was added
- [ ] New actions are registered in `ACTIONS` and documented in the `SYSTEM` prompt
- [ ] `PROTECTED_TITLES` behaviour is preserved
- [ ] No secrets, API keys or personal recordings are included
- [ ] User-facing changes are reflected in the README

## Notes for reviewers

Anything that deserves extra attention.
