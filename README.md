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

Changes here affect every repository in the organization. Open a pull request; `CODEOWNERS` requests review from
`@ZirekHQ/maintainers`.

## Reusable workflows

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

### `project-sync.yaml`

Adds new issues and same-repository pull requests to the organization project board with Status Todo, moves assigned issues to In Progress (adding them if missing) unless they read as In Review just before the write, and moves issues that a same-repository pull request names with a closing keyword to In Review when the pull request opens. When a same-repository pull request by a non-bot author opens, its author is assigned to each open, unassigned issue in the same repository that the pull request names by closing keyword, by `Refs #N` in its body, or by the issue ID in its branch name (`fix/104_reader_boundaries`) when its title or body also names `#104`; that assignment moves the issue to In Progress. A closing-referenced issue that is not on the board yet is added before it moves to In Review. Jobs that write the same issue's Status run one at a time when the issue and the pull request are in the same repository. An existing Status is not reset to Todo. Pull requests from forks are skipped. Requires the `PROJECT_APP_CLIENT_ID` and `PROJECT_APP_PRIVATE_KEY` secrets of an App with organization Projects write, Issues write and Pull requests read.
