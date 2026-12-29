#!/usr/bin/env python3
"""Label the issues and pull requests that a release contains, and archive their roadmap items.

Writes use the token in ``GH_TOKEN``. Archiving uses ``PROJECT_TOKEN`` when it is set.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
from dataclasses import dataclass

COLOUR = "ededed"
PROJECT_ID = "PVT_kwDOEp0X084BhJxz"
MAIN_TAG = r"v(\d+)\.(\d+)\.(\d+)"
PAUSE_SECONDS = 1.0
RATE_LIMIT_WAIT_SECONDS = 90
RATE_LIMIT_ATTEMPTS = 20

PULLS_QUERY = """
query($owner: String!, $name: String!, $endCursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequests(states: MERGED, first: 50, after: $endCursor) {
      nodes {
        id number mergedAt mergeCommit { oid } labels(first: 100) { nodes { name } }
        closingIssuesReferences(first: 50) { totalCount nodes { number repository { nameWithOwner } } }
      }
      pageInfo { hasNextPage endCursor }
    }
  }
}"""

ISSUES_QUERY = """
query($owner: String!, $name: String!, $endCursor: String) {
  repository(owner: $owner, name: $name) {
    issues(states: CLOSED, first: 50, after: $endCursor) {
      nodes {
        id number closedAt stateReason labels(first: 100) { nodes { name } }
        closedByPullRequestsReferences(first: 20, includeClosedPrs: true) { nodes { merged } }
      }
      pageInfo { hasNextPage endCursor }
    }
  }
}"""

ITEMS_QUERY = """
query($id: ID!) {
  node(id: $id) {
    ... on Issue { projectItems(first: 50, includeArchived: false) { nodes { id project { id } } } }
    ... on PullRequest { projectItems(first: 50, includeArchived: false) { nodes { id project { id } } } }
  }
}"""

ARCHIVE_MUTATION = """
mutation($project: ID!, $item: ID!) {
  archiveProjectV2Item(input: {projectId: $project, itemId: $item}) { item { id } }
}"""


class GhError(Exception):
    pass


@dataclass(frozen=True)
class Release:
    tag: str
    version: str
    key: tuple
    published_at: str


@dataclass(frozen=True)
class Item:
    kind: str
    number: int
    node_id: str
    done_at: str
    labels: frozenset


def main_releases(raw, pattern):
    """Return the published, stable releases whose tag fully matches the pattern, oldest version first."""
    found = []
    for release in raw:
        match = re.fullmatch(pattern, release["tag_name"])
        if match and not release["draft"] and not release["prerelease"]:
            key = tuple(int(part) for part in match.groups())
            version = ".".join(str(part) for part in key)
            found.append(Release(release["tag_name"], version, key, release["published_at"]))
    return sorted(found, key=lambda release: release.key)


def label_names(node):
    return frozenset(label["name"] for label in node["labels"]["nodes"])


def released_pulls(pulls, commits):
    return [pull for pull in pulls if (pull["mergeCommit"] or {}).get("oid") in commits]


def linked_numbers(pulls, repo):
    return {
        ref["number"]
        for pull in pulls
        for ref in pull["closingIssuesReferences"]["nodes"]
        if ref["repository"]["nameWithOwner"].lower() == repo.lower()
    }


def cut_off(pulls):
    """Return the numbers of the pull requests that close more issues than the query read."""
    refs = "closingIssuesReferences"
    return [pull["number"] for pull in pulls if pull[refs]["totalCount"] > len(pull[refs]["nodes"])]


def unlinked_in_window(issue, after, until):
    merged = any(pull["merged"] for pull in issue["closedByPullRequestsReferences"]["nodes"])
    return not merged and after < issue["closedAt"] <= until


def released_issues(issues, linked, after, until):
    """Return completed issues that a released pull request closes, or that closed in the window with no merged one."""
    return [
        issue
        for issue in issues
        if issue["stateReason"] == "COMPLETED"
        and (issue["number"] in linked or unlinked_in_window(issue, after, until))
    ]


def closing_window(releases, release):
    """Return the publish times that bound the release: the latest earlier publish, or "", and its own.

    Of two releases with one publish time, the lower version counts as the earlier one.
    """
    moment = (release.published_at, release.key)
    earlier = [other.published_at for other in releases if (other.published_at, other.key) < moment]
    return max(earlier, default=""), release.published_at


def contents(repo, pulls, issues, commits, window):
    merged = released_pulls(pulls, commits)
    closed = released_issues(issues, linked_numbers(merged, repo), *window)
    return [
        Item("pr", p["number"], p["id"], p["mergedAt"], label_names(p)) for p in merged
    ] + [
        Item("issue", i["number"], i["id"], i["closedAt"], label_names(i)) for i in closed
    ]


def gh(args, token=None):
    env = dict(os.environ, GH_TOKEN=token) if token else None
    for _ in range(RATE_LIMIT_ATTEMPTS):
        done = subprocess.run(["gh", "api", *args], capture_output=True, text=True, env=env, check=False)
        if done.returncode == 0:
            return done.stdout
        if "rate limit" not in (done.stderr + done.stdout).lower():
            break
        print(f"Rate limited, waiting {RATE_LIMIT_WAIT_SECONDS}s", flush=True)
        time.sleep(RATE_LIMIT_WAIT_SECONDS)
    raise GhError(f"{done.stderr.strip()} {done.stdout.strip()}".strip())


def graphql(query, token=None, **variables):
    fields = [part for key, value in variables.items() for part in ("-f", f"{key}={value}")]
    return json.loads(gh(["graphql", "-f", f"query={query}", *fields], token))["data"]


def pages(path):
    return json.loads(gh(["--paginate", "--slurp", path]))


def connection(query, repo, field):
    owner, name = repo.split("/")
    args = ["graphql", "--paginate", "--slurp", "-f", f"query={query}"]
    result = json.loads(gh([*args, "-f", f"owner={owner}", "-f", f"name={name}"]))
    return [node for page in result for node in page["data"]["repository"][field]["nodes"]]


def commits_between(repo, previous, tag):
    """Return the commit ids in the release, and how many commits of the previous tag it lacks."""
    head = urllib.parse.quote(tag)
    if previous is None:
        history = pages(f"repos/{repo}/commits?sha={head}&per_page=100")
        return {commit["sha"] for page in history for commit in page}, 0
    compared = pages(f"repos/{repo}/compare/{urllib.parse.quote(previous.tag)}...{head}?per_page=100")
    shas = {commit["sha"] for page in compared for commit in page["commits"]}
    return shas, compared[0]["behind_by"]


def paced_post(path, fields):
    args = ["-X", "POST", path, *[part for field in fields for part in ("-f", field)]]
    try:
        gh(args)
    finally:
        time.sleep(PAUSE_SECONDS)


def ensure_label(repo, name, known):
    """Create the label unless the repository has it, and say whether this call created it."""
    if name.lower() in known:
        return False
    try:
        paced_post(f"repos/{repo}/labels", [f"name={name}", f"color={COLOUR}"])
    except GhError as error:
        if "already_exists" not in str(error):
            raise
        known.add(name.lower())
        return False
    known.add(name.lower())
    return True


class Run:
    def __init__(self, repo, options):
        self.repo = repo
        self.options = options
        self.failures = []
        self.labelled = {"issue": set(), "pr": set()}
        self.created = []
        self.added = {}

    def load(self):
        raw = [release for page in pages(f"repos/{self.repo}/releases?per_page=100") for release in page]
        self.releases = main_releases(raw, self.options.tag_pattern)
        if not self.releases:
            return
        self.pulls = connection(PULLS_QUERY, self.repo, "pullRequests")
        self.issues = connection(ISSUES_QUERY, self.repo, "issues")
        labels = pages(f"repos/{self.repo}/labels?per_page=100")
        self.known = {label["name"].lower() for page in labels for label in page}

    def targets(self):
        if self.options.backfill:
            return list(enumerate(self.releases))
        found = [(i, r) for i, r in enumerate(self.releases) if r.tag == self.options.tag]
        if not found:
            print(f"::notice::{self.options.tag} is not a published main release, nothing to do")
        return found

    def release_items(self, index):
        release = self.releases[index]
        previous = self.releases[index - 1] if index else None
        commits, behind = commits_between(self.repo, previous, release.tag)
        window = closing_window(self.releases, release)
        items = contents(self.repo, self.pulls, self.issues, commits, window)
        self.report_cut_off(release, commits)
        self.describe(release, previous, behind, items)
        return items

    def report_cut_off(self, release, commits):
        for number in cut_off(released_pulls(self.pulls, commits)):
            self.failures.append(
                f"issues missed: {self.repo}#{number} ({release.tag}) closes more issues than the run read")

    def describe(self, release, previous, behind, items):
        issues = sum(item.kind == "issue" for item in items)
        since = previous.tag if previous else "start"
        print(f"\n{self.repo} {release.tag} ({release.published_at}) since {since}: "
              f"{issues} issues, {len(items) - issues} PRs")
        if behind:
            print(f"  WARNING: {release.tag} lacks {behind} commits of {since}")
        for item in sorted(items, key=lambda item: (item.kind, item.number)):
            late = "  WARNING: done after release" if item.done_at > release.published_at else ""
            print(f"  {item.kind} #{item.number} {item.done_at}{late}")

    def label(self, release, item):
        wanted = ["released", f"released:{release.version}"]
        have = item.labels | self.added.get(item.number, set())
        missing = [name for name in wanted if name not in have]
        if missing and not self.options.dry_run:
            try:
                self.write_labels(item.number, missing)
            except GhError as error:
                self.failures.append(f"not labelled: {self.repo}#{item.number} ({release.tag}): {error}")
                return False
            self.added.setdefault(item.number, set()).update(missing)
        self.labelled[item.kind].add(item.number)
        return True

    def write_labels(self, number, names):
        for name in names:
            if ensure_label(self.repo, name, self.known):
                self.created.append(name)
        paced_post(f"repos/{self.repo}/issues/{number}/labels", [f"labels[]={name}" for name in names])

    def archive(self, item):
        token = os.environ.get("PROJECT_TOKEN")
        try:
            node = graphql(ITEMS_QUERY, token, id=item.node_id)["node"]
            for entry in node["projectItems"]["nodes"]:
                if entry["project"]["id"] == PROJECT_ID:
                    self.archive_entry(item, entry["id"], token)
        except GhError as error:
            self.failures.append(f"not archived: {self.repo}#{item.number}: {error}")

    def archive_entry(self, item, entry_id, token):
        if self.options.dry_run:
            print(f"  would archive {item.kind} #{item.number}")
            return
        graphql(ARCHIVE_MUTATION, token, project=PROJECT_ID, item=entry_id)
        time.sleep(PAUSE_SECONDS)

    def process(self, index, release):
        for item in self.release_items(index):
            labelled = self.label(release, item)
            if not self.options.archive:
                continue
            if labelled:
                self.archive(item)
            else:
                self.failures.append(f"not archived: {self.repo}#{item.number}: it was not labelled")

    def execute(self):
        self.load()
        targets = self.targets()
        for index, release in targets:
            self.process(index, release)
        mode = "would label" if self.options.dry_run else "labelled"
        print(f"\nSUMMARY {self.repo}: {len(targets)} releases, {mode} {len(self.labelled['issue'])} issues "
              f"and {len(self.labelled['pr'])} PRs, created {len(self.created)} labels", flush=True)


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", action="append", required=True, help="owner/name, repeatable")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--tag", help="label the release with this tag")
    mode.add_argument("--backfill", action="store_true", help="label every past main release")
    parser.add_argument("--tag-pattern", default=MAIN_TAG, help="regex with three numeric groups")
    parser.add_argument("--archive", action="store_true", help="archive the roadmap items")
    parser.add_argument("--dry-run", action="store_true", help="print the plan and write nothing")
    return parser.parse_args(argv)


def report(failures):
    for failure in failures:
        print(f"::error::{failure}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary and failures:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write("## Not labelled or archived\n\n" + "".join(f"- {f}\n" for f in failures))


def main(argv):
    options = parse(argv)
    failures = []
    for repo in options.repo:
        run = Run(repo, options)
        try:
            run.execute()
        except GhError as error:
            failures.append(f"not labelled or archived: {repo} {options.tag or 'backfill'}: {error}")
        failures.extend(run.failures)
    report(failures)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
