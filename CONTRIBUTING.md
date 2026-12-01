# Contributing to Minetique

Minetique improves when a lesson learned inside one vault becomes a mechanism every vault can use. Contributions follow the same promotion rule the doctrine applies inside a vault: the mechanism travels, the circumstances stay home.

## What belongs upstream

- Doctrine and workflow improvements (`AGENTS.md`, `workflows.md`, `ARCHITECTURE.md`) that hold for any person, team, or organization.
- Skills that are entity-agnostic and runtime-agnostic, with verification checks and approval gates.
- Domain playbooks that state transferable mechanisms with their evidence level and scope.
- Tooling in `scripts/`, with tests.

## What stays out

- Anyone's personal or entity context: names, clients, employers, figures, IDs, URLs, transcripts, screenshots.
- Credentials of any kind.
- Rules that hold only for one organization's systems, unless rewritten as a scoped, transferable mechanism.

## Promoting a lesson from your vault

1. Extract the mechanism; drop circumstances unless crossing them changes the conclusion.
2. Remove identifying details: entity names, people, domains, figures, capability URLs, session IDs.
3. Check it against the existing upstream account: refine in place, replace only by subsumption, and keep evidence states honest.
4. Run the checks, plus the tests of any skill whose `scripts/` you touched:

   ```bash
   python3 scripts/validate_structure.py --audit
   python3 -m unittest discover -s scripts -p 'test_*.py'
   ```

5. Open a pull request that names the failure or evidence that motivated the change. Maintainers review doctrine, tooling, and CI changes (see `.github/CODEOWNERS`).

## Contribution terms

By opening a pull request, you confirm that you wrote the contribution or have the right to submit it, and you grant Nazari Ecom Solutions, trading as 99Ways, a perpetual, worldwide, royalty-free license to use, change, distribute, and relicense it under any terms, including this repository's [license](LICENSE).

Write the way the vault asks its agents to write: dense, direct, and decision-useful (`SOUL.md` and the direct-claim review in `workflows.md`).
