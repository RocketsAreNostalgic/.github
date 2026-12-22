# Documentation standard

**Shared technical documentation** · Rockets Are Nostalgic

---

We use one standard across Rockets Are Nostalgic repositories so readers know what to expect, and anyone writing or reviewing docs can check their work.

## Every page

Start every README and docs page with this heading: title, blank line, context line, blank line, and `---`.

```text
README:
# Project Name

**Overview** · Rockets Are Nostalgic

---

Other docs page:
# Page Title

**<Project> technical documentation** · Rockets Are Nostalgic

---
```

`CONTRIBUTING.md`, `SUPPORT.md`, `SECURITY.md`, and the page on making a release don't use it.

Write for one reader in plain US English, and describe only what's true now. Mixing audiences forces readers past material meant for someone else. Leave out change history, issue numbers, test counts, and run numbers, because they go stale and belong in Git or issues. Leave out inner workings unless the reader would act differently, or could lose something, without them.

Technical pages end with `## Where next`: two to five links, each formatted as `- [Page title](link): what it covers.` Put nothing after it.

## Every README

A README is for getting oriented. Put long reference on its own page in `docs/`, so new readers aren't buried in details they don't need yet.

Keep README sections in this order:

1. What it does, and why you'd want it.
2. A short example or picture.
3. What you need.
4. How to install it, and how it updates.
5. How to use it.
6. Limits worth knowing first.
7. Where next: more docs, support, contributing, and security.
8. License, in one line, saying that it doesn't cover our names and logos. If the README names another company, add one line saying the project is independent of it.

## Every repository

Every repository needs:

- A description on GitHub, and a license file.
- Our shared support, contributing, security, and conduct pages. GitHub shows them automatically when a repository has none of its own. Add a local copy only when a project needs something different, because it hides the shared file. Link to shared pages from a README with their full address, because they aren't files in that repository.
- One short page on running the checks, and one on making a release.
- No planning documents or history files. Git and issues keep the history. Release Please writes `CHANGELOG.md`, so leave it alone.

## Notices and credits

For most projects, the license lines at the end of the README are enough. Add a `NOTICE.md` only when the project is based on someone else's code, or ships third-party code or assets whose terms call for more than a short credit. Include it in the release ZIP. If one line covers the credit, such as for a logo, put it in the README, and in `readme.txt` if the project has one. Use `™` for our names, never `®`, and only in these notices.

## Extra, by kind of project

| Kind of project | Extra documentation |
| --- | --- |
| Standalone plugins | A `readme.txt` ready for the WordPress plugin directory. If the plugin contacts another service, say which one, what it sends, and when. |
| Developer tools and libraries | A working example before the options, and who it's for. |
| Examples, starters, and fixtures | A clear line at the top saying it's an example, and not for a live site. |

## Names

We use "WP", never "WordPress", inside our own product names. When a name includes another company's product, write "for `<Company product>`". A plugin that connects two products names both, as in RAN EmailOctopus for Jetpack Forms, and still starts with RAN. Use one name for a project everywhere so readers don't have to guess whether two names mean the same thing.

## Review checklist

- [ ] Standard heading matches the page type, and is omitted on `CONTRIBUTING.md`, `SUPPORT.md`, `SECURITY.md`, and the page on making a release.
- [ ] Written for one reader in plain US English, stating only what's true now, with no history, issue numbers, test counts, or run numbers.
- [ ] Inner workings appear only where needed to prevent a mistake or loss.
- [ ] Technical pages end with `## Where next` (two to five `- [Page title](link): what it covers.` links) and nothing after.
- [ ] README focuses on orientation, moves long reference to `docs/`, and follows the eight-section order.
- [ ] License is one line that says it doesn't cover our names and logos, plus an independence line when another company is named.
- [ ] Third-party code and assets are credited, with a `NOTICE.md` only when the README isn't enough.
- [ ] Repository has a GitHub description, license file, checks page, release page, no planning or history files, and an untouched `CHANGELOG.md`.
- [ ] Shared community pages are inherited unless a local copy is needed, and README links to them use full addresses.
- [ ] Extra requirements for the project kind are met.
- [ ] Names use "WP" (not "WordPress"), "for `<Company product>`" where applicable, and one name everywhere.

## Where next

- [Contributing](../CONTRIBUTING.md): how to open issues, suggest changes, and review work.
- [Support](../SUPPORT.md): what to include in a question or bug report, and what to leave out.
- [Community standards](COMMUNITY_STANDARDS.md): how shared community files and intake templates work across repositories.
