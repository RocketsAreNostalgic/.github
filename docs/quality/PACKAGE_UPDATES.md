# Package updates

**Shared technical documentation** · Rockets Are Nostalgic

---

Dependabot reports known security problems in our packages and opens the pull
requests that update them. This page is for maintainers setting up a repository
or reviewing one of those pull requests.

## What Dependabot opens

| Update | When | Pull request |
| --- | --- | --- |
| npm, minor and patch | Monthly | One for all packages |
| Composer, minor and patch | Monthly | One for all packages, inside the ranges in `composer.json` |
| Third-party GitHub Actions, minor and patch | Monthly | One for all actions |
| npm and Composer security fixes | When GitHub publishes them | One for each |

Dependabot waits three days before it offers a new release, in case the release
is withdrawn. Security fixes don't wait.

It leaves these to a person:

- **Major updates.** A security fix can still be a major update.
- **Urgent fixes to GitHub Actions.** GitHub raises no alert for an action pinned to
  a commit, and all of ours are. The fix arrives with the monthly update, so act on
  a serious one yourself.
- **RAN shared workflows.** Their pins are updated separately.
- **Packages pinned to a commit or following a branch,** such as `quality-config`
  and `ran/plugin-lib`.
- **The three WordPress lint and format packages** that `quality-config` needs at
  exact versions. Update them together with it.
- **Composer updates outside our ranges.** If a security fix needs a wider range,
  Dependabot raises the alert but can't open the pull request.

## Set up a repository

1. Copy [`dependabot.yml`](dependabot.yml) to `.github/dependabot.yml`. Remove the
   npm or Composer entry if the repository doesn't use it. Change the rest only to
   leave out a package, as described below.
2. Merge it, then turn on **Dependabot alerts** and **Dependabot security updates**
   in the repository's security settings. In the other order, Dependabot can
   open a separate pull request for every fix. The first updates can arrive within
   minutes of the merge.

Every maintained repository needs both. Test fixtures, examples and repositories
we no longer develop need only the alerts.

GitHub can't share one `dependabot.yml` across an organization. When the master
copy changes, update each repository's copy too.

## Review an update

Nothing merges by itself. A Dependabot pull request gets the same checks and
review as any other. Its checks run without the repository's secrets.

- If the update changes built files, rebuild and commit them on the same branch.
- If a check fails because of one package, fix the cause. Don't weaken the check.
- To leave a package out, add it to `ignore` in that repository's `dependabot.yml`,
  with `update-types` and a comment giving the reason. Don't use Dependabot's
  `ignore` comments: they aren't recorded in the file, and can hold back security
  fixes too.

Aikido scans our code, and may report a package problem too. Dependabot's alert is
the one to act on, so don't open a second issue or pull request for it.

## Where next

- [Quality standards](QUALITY_STANDARDS.md): what every repository's checks cover.
- [Repository rulesets](REPOSITORY_RULESETS.md): what a pull request needs before it merges.
