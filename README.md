# .github

Organization-wide defaults for [ZirekHQ](https://github.com/ZirekHQ). GitHub applies the community-health files below
to every repository that does not define its own. `profile/README.md` renders on the organization page instead.

| Path | Purpose |
| --- | --- |
| [`profile/README.md`](profile/README.md) | Organization profile page |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Contribution guidelines |
| [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | Community standards |
| [`SECURITY.md`](SECURITY.md) | Vulnerability reporting |
| [`SUPPORT.md`](SUPPORT.md) | Where to get help |
| [`RELEASE_NOTES_STYLE.md`](RELEASE_NOTES_STYLE.md) | Release notes convention |
| [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE) | Default issue forms, and contact links to Discussions on [ZirekHQ.github.io](https://github.com/ZirekHQ/ZirekHQ.github.io/discussions) |
| [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md) | Default pull request template |
| [`.github/FUNDING.yml`](.github/FUNDING.yml) | Sponsor button |
| [`avatars/`](avatars) | Logos, avatars and social-preview images |
| [`AGENTS.md`](AGENTS.md) | Org rules for people and AI tools; every repository's `AGENTS.md` and `CONTRIBUTING.md` repeats them |
| [`docs/architecture.md`](docs/architecture.md) | How the repositories fit together, who owns each feature, licences, and the state of each repository's docs |
| [`docs/decisions/`](docs/decisions/README.md) | Org-wide decision records |

Changes here affect every repository in the organization. Open a pull request; `CODEOWNERS` requests review from
`@ZirekHQ/maintainers`.

## Reusable workflows

### `org-policy.yaml`

Checks the machine-checkable rules in [`docs/decisions/`](docs/decisions/README.md). The `org-rules` job fails unless
the caller's `AGENTS.md` has exactly one `Org rules` section whose non-blank lines, introduction and `-` list, equal the
copy in the workflow. It ignores HTML comment blocks, and reads no heading inside a code fence. Put repository rules
under another heading of the same or a higher level.
The `espeak-data` job fails on eSpeak NG data files (`espeak-ng-data/`, `dictsource/`, `phondata`, `phontab`, `phonindex`, `intonations`, `*_dict`)
outside the path prefixes listed in `espeak-data-paths`. The `crates` job lists the dependency tree with
`cargo tree -e normal,build` and the `cargo-tree-args` input (default `--workspace --target all`), then fails on a crate
whose name contains `espeak` unless `espeak-crates-allowed` is true. With `permissive-only: true` it also fails on a
crate whose licence has no permissive or MPL-2.0 option; `extra-licences` adds SPDX identifiers to that list. The
`crates` job fails when there is no root `Cargo.toml`; a repository without Rust crates sets `check-crates: false`.
Name the packages and features that ship with `-p` rather than excluding crates from the workspace, so a crate that
ships cannot drop out of the check.

```yaml
name: Org policy

on:
  pull_request:
  push:
    branches: [ main ]

permissions: {}

jobs:
  org-policy:
    permissions:
      contents: read
    uses: ZirekHQ/.github/.github/workflows/org-policy.yaml@<commit-sha> # main
    with:
      # Name exactly what ships in the App Store build.
      cargo-tree-args: -p edeng -p edeng-normalize -p edeng-eng --target all
      permissive-only: true
```

A repository with more than one build to check calls the workflow once per build, as separate jobs.

### `announce-release.yaml`

Posts "`<repo> <tag> released.`" with the release link to Mastodon and Bluesky. It skips pre-releases, patch releases
(`x.y.Z` with `Z` above 0), and any platform whose secrets are unset. Inputs: `tag` (required), `url` (defaults to the
tag's release page), `prerelease`, and `announce-patch` to announce a patch release such as a security fix.

Call it as a job in the workflow that creates the release, after the publish job. A release created with the default
`GITHUB_TOKEN` does not fire the `release` event, so a separate `on: release` workflow would never run.

```yaml
  announce:
    needs: [plan, publish]
    if: ${{ needs.plan.outputs.dry_run != 'true' }}
    permissions: {}
    uses: ZirekHQ/.github/.github/workflows/announce-release.yaml@<commit-sha> # main
    with:
      tag: v${{ needs.plan.outputs.version }}
    secrets:
      MASTODON_INSTANCE_URL: ${{ secrets.MASTODON_INSTANCE_URL }}
      MASTODON_ACCESS_TOKEN: ${{ secrets.MASTODON_ACCESS_TOKEN }}
      BLUESKY_HANDLE: ${{ secrets.BLUESKY_HANDLE }}
      BLUESKY_APP_PASSWORD: ${{ secrets.BLUESKY_APP_PASSWORD }}
```

Set the four secrets at the organization level and grant the calling repositories access.

### `sonar-fork-scan.yaml`

Scans a fork pull request with SonarQube Cloud. Fork pull requests get no repository secrets, so the scan runs in two
workflows. The caller's coverage workflow builds the fork on `pull_request` without secrets and uploads its reports with
the `sonar-fork-reports` action. This reusable workflow then runs on `workflow_run` with `SONAR_TOKEN` and never
executes fork code. It fetches the pull request head from the base repository and takes only the named reports from the
artifact. It also replaces `sonar-project.properties` with the default branch's copy, and deletes the fork's
`rust-toolchain`, `rust-toolchain.toml`, `.cargo/config` and `.cargo/config.toml` files so the scanner's Rust analysis cannot run a binary the
fork names. It posts the result to the pull
request's head commit as the `SonarCloud Code Analysis` status. An owner, member or collaborator can re-run the scan by
commenting `/sonar` on the pull request. Same-repository pull requests are skipped; the caller's own `sonar.yaml` scans
them. Inputs: `project-key` and `reports` (required), `binaries` (default empty), `coverage-workflow` (default
`sonar-fork-coverage.yaml`), `organization` (default `zirekhq`), `base-branch` (default `main`) and `status-context`.

The coverage workflow, `.github/workflows/sonar-fork-coverage.yaml`, keeps the repository's own build steps:

```yaml
name: Sonar fork coverage

on:
  pull_request:
    branches: [ main ]

permissions: {}

concurrency:
  group: sonar-fork-coverage-${{ github.event.pull_request.number }}
  cancel-in-progress: true

jobs:
  coverage:
    if: github.event.pull_request.head.repo.full_name != github.repository
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@<commit-sha> # vX.Y.Z
        with:
          ref: ${{ github.event.pull_request.head.sha }}
          fetch-depth: 0  # only when the build fails without a git tag
          persist-credentials: false
      # Build and test steps that write the coverage reports.
      - uses: ZirekHQ/.github/actions/sonar-fork-reports@<commit-sha> # main
        with:
          reports: coverage.xml
```

The default checkout is shallow and has no tags. Set `fetch-depth: 0` when the build fails without a tag, as the
Gradle `gradle-git-versioning` plugin does. The checkout fetches tags from the base repository only, so the build
cannot see a tag that exists only in the fork.

The scan workflow, `.github/workflows/sonar-fork-scan.yaml`, names the same reports:

```yaml
name: Sonar fork scan

on: # zizmor: ignore[dangerous-triggers] the reusable workflow never executes fork code
  workflow_run:
    workflows: ["Sonar fork coverage"]
    types: [completed]
  issue_comment:
    types: [created]

permissions: {}

concurrency:
  group: >-
    ${{ github.event_name == 'workflow_run'
    && format('sonar-fork-scan-run-{0}', github.event.workflow_run.head_sha)
    || format('sonar-fork-scan-{0}-{1}', github.event.issue.number,
    startsWith(github.event.comment.body, '/sonar')
    && contains(fromJSON('["OWNER", "MEMBER", "COLLABORATOR"]'), github.event.comment.author_association)
    && 'sonar' || github.event.comment.id) }}
  cancel-in-progress: true

jobs:
  scan:
    permissions:
      contents: read
      pull-requests: read
      actions: read
      statuses: write
    uses: ZirekHQ/.github/.github/workflows/sonar-fork-scan.yaml@<commit-sha> # main
    with:
      project-key: ZirekHQ_<repo>
      reports: coverage.xml
    secrets:
      SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
```

The concurrency group keys `/sonar` comments from owners, members and collaborators by pull request, and every other
comment by its own ID, so an unrelated or unauthorized comment cannot cancel a running scan.

The scan passes no coverage property to the scanner. The default branch's `sonar-project.properties` must point the
language's coverage property at the reports, for example `sonar.python.coverage.reportPaths=coverage.xml`. The scan
disables Sonar's software composition analysis (SCA), because SCA can run a fork's build tool, such as `mvnw`. The
fetch is anonymous, so the caller must be a public repository.

Java analysis needs compiled classes. Name the directories that `sonar.java.binaries` and `sonar.java.test.binaries`
point at in the `binaries` input of both the action and the scan, for example `build/classes/java/main`. The scan takes
only the `.class` files under those directories from the artifact. The scanner reads them as data and never runs them.
Each named directory must hold at least one `.class` file, or the run fails.

### `project-sync.yaml`

Adds new issues and same-repository pull requests to the organization project board with Status Todo, moves assigned issues to In Progress (adding them if missing) unless they read as In Review just before the write, and moves issues that a same-repository pull request names with a closing keyword to In Review when the pull request opens. When a same-repository pull request by a non-bot author opens, its author is assigned to each open, unassigned issue in the same repository that the pull request names by closing keyword, by `Refs #N` in its body, or by the issue ID in its branch name (`fix/104_reader_boundaries`) when its title or body also names `#104`; that assignment moves the issue to In Progress. A closing-referenced issue that is not on the board yet is added before it moves to In Review. Jobs that write the same issue's Status run one at a time when the issue and the pull request are in the same repository. An existing Status is not reset to Todo. Pull requests from forks are skipped. Requires the `PROJECT_APP_CLIENT_ID` and `PROJECT_APP_PRIVATE_KEY` secrets of an App with organization Projects write, Issues write and Pull requests read.

### `label-release.yaml`

Labels each pull request and issue that a release contains with `released` and `released:x.y.z`, creating missing labels
in grey, then archives their items on the organization project board. A release contains:

- each pull request whose merge commit is in the tag but not in the previous main release tag;
- each issue closed as completed that one of those pull requests closes;
- each issue closed as completed, with no merged pull request, after the latest earlier publish and up to this one.

The first release of a repository contains all earlier work. Only published releases whose whole tag matches
`tag-pattern` (default `vX.Y.Z`) count, so drafts, pre-releases and tags such as `grpc-release-v5.1.0` are skipped.
Issues of other repositories are not labelled. A failed run lists each item it did not label or archive, or names the
repository and tag when it could not read the release; run it again to finish. Inputs: `tag` (required), `tag-pattern` and `dry-run`.

It uses the same App secrets as `project-sync.yaml`, so the calling repository needs access to both. A release created
with the default `GITHUB_TOKEN` does not fire the `release` event, so such a repository calls the workflow as a job
after the publish job, as for `announce-release.yaml`, with `tag: v${{ needs.plan.outputs.version }}`. Otherwise:

```yaml
name: Label release

on:
  release:
    types: [published]

permissions: {}

jobs:
  label:
    permissions:
      contents: read
      issues: write
      pull-requests: write
    uses: ZirekHQ/.github/.github/workflows/label-release.yaml@<commit-sha> # main
    with:
      tag: ${{ github.event.release.tag_name }}
    secrets:
      PROJECT_APP_CLIENT_ID: ${{ secrets.PROJECT_APP_CLIENT_ID }}
      PROJECT_APP_PRIVATE_KEY: ${{ secrets.PROJECT_APP_PRIVATE_KEY }}
```

To label past releases, run `scripts/label_release.py --repo ZirekHQ/<repo> --backfill --dry-run`, check the plan, then
run it without `--dry-run`. Backfill archives nothing unless `--archive` is given; with `--archive`, a dry run also
lists each item on the roadmap project that it would archive. The workflow adds labels with
`GITHUB_TOKEN`, which starts no other workflow. A backfill with a personal token does: each label it adds to a pull
request starts every workflow of that pull request that runs on the `labeled` event, including workflows that have
since left the default branch.
