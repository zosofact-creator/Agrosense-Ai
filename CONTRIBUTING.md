# Contributing

1. Make a branch from `main` with a short name, such as `fix-login-message`.
2. Keep each pull request to one subject.
3. Run the tests in the README before you open it.
4. Say what a farmer would notice, and add a picture if a screen changed.

## Rules that protect farmers

- **Never show sample data as real.** Use `demoNotice()` or `demoBadge()` from `js/ui/shell.js` for anything that isn't connected to a real service.
- **Give the source for any dose or treatment**, and point serious cases to the Kisan Call Centre or a vet.
- **Never put a real person's phone number in sample data.**

## Code notes

- Pages are plain HTML with JavaScript modules. There is no build step.
- Text that appears on more than one screen goes in `js/data/locale/`, in all 13 languages.
- A new page, script or stylesheet also goes in the `PRECACHE` list in `sw.js`.
- For every release, change `VERSION` in `sw.js` and `version` in `package.json` to the same number. Phones keep the old files until `VERSION` changes.
