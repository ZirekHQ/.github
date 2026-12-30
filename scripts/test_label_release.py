#!/usr/bin/env python3
"""Unit tests for label_release.py. Every API call is mocked."""

import subprocess
import unittest
from unittest import mock

import label_release as script


def release(tag, draft=False, prerelease=False, at="2026-01-01T00:00:00Z"):
    return {"tag_name": tag, "draft": draft, "prerelease": prerelease, "published_at": at}


def pull(sha, *closes, number=0, total=None):
    refs = [{"number": n, "repository": {"nameWithOwner": "o/r"}} for n in closes]
    count = len(refs) if total is None else total
    return {"number": number, "mergeCommit": {"oid": sha},
            "closingIssuesReferences": {"totalCount": count, "nodes": refs}}


def issue(number, closed_at, reason="COMPLETED", merged=()):
    return {
        "number": number,
        "closedAt": closed_at,
        "stateReason": reason,
        "closedByPullRequestsReferences": {"nodes": [{"merged": m} for m in merged]},
    }


def numbers(issues, linked=()):
    return [i["number"] for i in script.released_issues(issues, set(linked), "2026-02", "2026-03")]


class MainReleases(unittest.TestCase):
    def test_keeps_only_stable_main_tags_in_version_order(self):
        raw = [
            release("v5.10.0"),
            release("v5.2.0"),
            release("grpc-release-v5.1.0"),
            release("bench-fixtures-v2"),
            release("v6.0.0", prerelease=True),
            release("v6.0.1", draft=True),
        ]
        found = script.main_releases(raw, script.MAIN_TAG)
        self.assertEqual(["5.2.0", "5.10.0"], [r.version for r in found])


class Contents(unittest.TestCase):
    def test_pull_belongs_to_the_release_that_holds_its_merge_commit(self):
        pulls = [pull("a"), pull("b"), {"mergeCommit": None}]
        self.assertEqual([pulls[0]], script.released_pulls(pulls, {"a"}))

    def test_linked_numbers_ignore_other_repositories(self):
        other = {"number": 9, "repository": {"nameWithOwner": "o/other"}}
        merged = pull("a", 1)
        merged["closingIssuesReferences"]["nodes"].append(other)
        self.assertEqual({1}, script.linked_numbers([merged], "o/r"))

    def test_pull_that_closes_more_issues_than_were_read_is_named(self):
        pulls = [pull("a", 1, number=5), pull("b", 2, number=6, total=51)]
        self.assertEqual([6], script.cut_off(pulls))

    def test_linked_issue_counts_even_when_closed_again_later(self):
        self.assertEqual([1], numbers([issue(1, "2026-05", merged=[True])], linked=[1]))

    def test_unlinked_issue_counts_only_inside_the_window(self):
        issues = [issue(1, "2026-01"), issue(2, "2026-02-15"), issue(3, "2026-04")]
        self.assertEqual([2], numbers(issues))

    def test_issue_closed_by_an_unreleased_pull_does_not_count(self):
        self.assertEqual([], numbers([issue(1, "2026-02-15", merged=[True])]))

    def test_unmerged_pull_does_not_hide_the_issue(self):
        self.assertEqual([1], numbers([issue(1, "2026-02-15", merged=[False])]))

    def test_not_planned_and_duplicate_issues_never_count(self):
        issues = [issue(1, "2026-02-15", "NOT_PLANNED"), issue(2, "2026-02-15", "DUPLICATE")]
        self.assertEqual([], numbers(issues, linked=[1, 2]))


class ClosingWindow(unittest.TestCase):
    def test_hotfix_published_after_a_higher_version_starts_at_that_version(self):
        raw = [release("v5.1.0", at="2026-02"), release("v5.1.1", at="2026-04"), release("v5.2.0", at="2026-03")]
        found = script.main_releases(raw, script.MAIN_TAG)
        windows = {r.version: script.closing_window(found, r) for r in found}
        expected = {"5.1.0": ("", "2026-02"), "5.1.1": ("2026-03", "2026-04"), "5.2.0": ("2026-02", "2026-03")}
        self.assertEqual(expected, windows)

    def test_releases_with_one_publish_time_do_not_share_a_window(self):
        raw = [release("v1.0.0", at="2026-02"), release("v1.1.0", at="2026-03"), release("v2.0.0", at="2026-03")]
        found = script.main_releases(raw, script.MAIN_TAG)
        windows = {r.version: script.closing_window(found, r) for r in found}
        self.assertEqual(("2026-02", "2026-03"), windows["1.1.0"])
        self.assertEqual(("2026-03", "2026-03"), windows["2.0.0"])


class Labels(unittest.TestCase):
    def failed(self):
        body = '{"message":"Validation Failed","errors":[{"code":"already_exists"}]}'
        return subprocess.CompletedProcess([], 1, stdout=body, stderr="gh: Validation Failed (HTTP 422)")

    def test_label_that_another_run_created_is_not_an_error(self):
        known = set()
        with mock.patch.object(script.subprocess, "run", return_value=self.failed()), \
                mock.patch.object(script.time, "sleep"):
            self.assertFalse(script.ensure_label("o/r", "released", known))
        self.assertEqual({"released"}, known)

    def test_other_label_errors_are_raised(self):
        done = subprocess.CompletedProcess([], 1, stdout="{}", stderr="gh: Forbidden (HTTP 403)")
        with mock.patch.object(script.subprocess, "run", return_value=done), \
                mock.patch.object(script.time, "sleep"), self.assertRaises(script.GhError):
            script.ensure_label("o/r", "released", set())


class CommitsBetween(unittest.TestCase):
    def test_first_release_holds_every_commit_of_the_tag(self):
        history = [[{"sha": "a"}], [{"sha": "b"}]]
        with mock.patch.object(script, "pages", return_value=history):
            self.assertEqual(({"a", "b"}, 0), script.commits_between("o/r", None, "v1.0.0"))

    def test_later_release_holds_the_commits_after_the_previous_tag(self):
        compared = [{"commits": [{"sha": "c"}], "behind_by": 2}, {"commits": [{"sha": "d"}], "behind_by": 2}]
        previous = script.Release("v1.0.0", "1.0.0", (1, 0, 0), "2026-01-01T00:00:00Z")
        with mock.patch.object(script, "pages", return_value=compared) as pages:
            self.assertEqual(({"c", "d"}, 2), script.commits_between("o/r", previous, "v1.1.0"))
        pages.assert_called_once_with("repos/o/r/compare/v1.0.0...v1.1.0?per_page=100")

    def test_tag_characters_that_would_cut_the_url_are_encoded(self):
        with mock.patch.object(script, "pages", return_value=[[]]) as pages:
            script.commits_between("o/r", None, "pkg#v1.0.0")
        pages.assert_called_once_with("repos/o/r/commits?sha=pkg%23v1.0.0&per_page=100")


class Writes(unittest.TestCase):
    def setUp(self):
        self.run_ = script.Run("o/r", script.parse(["--repo", "o/r", "--tag", "v1.1.0", "--archive"]))
        self.run_.known = {"released", "released:1.1.0"}
        self.release = script.Release("v1.1.0", "1.1.0", (1, 1, 0), "2026-03-01T00:00:00Z")
        self.item = script.Item("pr", 7, "node7", "2026-02-15", frozenset())

    def test_failed_label_write_is_reported_and_not_counted(self):
        with mock.patch.object(script, "paced_post", side_effect=script.GhError("boom")):
            self.assertFalse(self.run_.label(self.release, self.item))
        self.assertEqual(set(), self.run_.labelled["pr"])
        self.assertEqual(["not labelled: o/r#7 (v1.1.0): boom"], self.run_.failures)

    def test_only_missing_labels_are_written(self):
        item = script.Item("pr", 7, "node7", "2026-02-15", frozenset({"released"}))
        with mock.patch.object(script, "paced_post") as post:
            self.assertTrue(self.run_.label(self.release, item))
        post.assert_called_once_with("repos/o/r/issues/7/labels", ["labels[]=released:1.1.0"])
        self.assertEqual({7}, self.run_.labelled["pr"])

    def test_archive_touches_only_the_roadmap_project(self):
        entries = [{"id": "mine", "project": {"id": script.PROJECT_ID}}, {"id": "other", "project": {"id": "PVT_x"}}]
        found = {"node": {"projectItems": {"nodes": entries}}}
        with mock.patch.object(script, "graphql", return_value=found) as graphql, \
                mock.patch.object(script.time, "sleep"):
            self.run_.archive(self.item)
        archived = [call.kwargs["item"] for call in graphql.call_args_list if "item" in call.kwargs]
        self.assertEqual(["mine"], archived)

    def test_dry_run_looks_up_the_roadmap_item_and_archives_nothing(self):
        self.run_.options.dry_run = True
        found = {"node": {"projectItems": {"nodes": [{"id": "mine", "project": {"id": script.PROJECT_ID}}]}}}
        with mock.patch.object(script, "graphql", return_value=found) as graphql, \
                mock.patch("builtins.print") as printed:
            self.run_.archive(self.item)
        graphql.assert_called_once()
        printed.assert_called_once_with("  would archive pr #7")

    def test_failed_archive_names_the_item(self):
        with mock.patch.object(script, "graphql", side_effect=script.GhError("boom")):
            self.run_.archive(self.item)
        self.assertEqual(["not archived: o/r#7: boom"], self.run_.failures)


if __name__ == "__main__":
    unittest.main()
