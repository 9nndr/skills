"""Exercise both Git integration directions using temporary local repositories."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


def require(condition, explanation):
    if not condition:
        raise RuntimeError(explanation)


def git(repo, *arguments, expected=0):
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(
        GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_DEFAULT_HASH="sha1",
        GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.invalid",
        GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.invalid",
        GIT_AUTHOR_DATE="2026-01-01T00:00:00Z", GIT_COMMITTER_DATE="2026-01-01T00:00:00Z",
        GIT_TERMINAL_PROMPT="0", LC_ALL="C",
    )
    result = subprocess.run(
        ["git", "-C", str(repo), *arguments], env=env,
        capture_output=True, text=True, timeout=20,
    )
    if result.returncode != expected:
        raise RuntimeError(
            f"git {arguments[0]} exited {result.returncode}, expected {expected}: "
            f"{result.stderr.strip() or result.stdout.strip()}"
        )
    return result.stdout.rstrip("\n")


def write_settings(repo, timeout, retries):
    (repo / "settings.json").write_text(
        json.dumps({"timeout": timeout, "retries": retries}) + "\n", encoding="utf-8"
    )


def commit_file(repo, name, message):
    git(repo, "add", "--", name)
    git(repo, "commit", "-m", message, "--", name)


def refresh(repo):
    git(
        repo, "fetch", "origin",
        "refs/heads/main:refs/remotes/origin/main",
        "refs/heads/feature:refs/remotes/origin/feature",
    )


def snapshot(repo):
    return {
        "head": git(repo, "rev-parse", "HEAD"),
        "branch": git(repo, "branch", "--show-current"),
        "index_tree": git(repo, "write-tree"),
        "index_diff": git(repo, "diff", "--cached", "--binary"),
        "worktree_diff": git(repo, "diff", "--binary"),
        "status": git(repo, "status", "--porcelain=v1", "--untracked-files=all"),
        "untracked": (repo / "scratch.txt").read_bytes(),
    }


def remote_tip(repo, branch):
    line = git(repo, "ls-remote", "--exit-code", "origin", "refs/heads/" + branch)
    return line.split()[0]


def exercise(root):
    bare, publisher, original = (root / name for name in ("origin.git", "publisher", "original"))
    git(root, "init", "--bare", "--initial-branch=main", str(bare))
    git(root, "clone", str(bare), str(publisher))
    write_settings(publisher, timeout=10, retries=1)
    (publisher / "notes.txt").write_text("base note\n", encoding="utf-8")
    git(publisher, "add", "--", "settings.json", "notes.txt")
    git(publisher, "commit", "-m", "Create fixture")
    git(publisher, "push", "origin", "HEAD:refs/heads/main")

    git(root, "clone", str(bare), str(original))
    git(original, "switch", "-c", "feature")
    write_settings(original, timeout=10, retries=3)
    commit_file(original, "settings.json", "Increase retries")
    git(original, "push", "origin", "HEAD:refs/heads/feature")

    (original / "notes.txt").write_text("staged note\n", encoding="utf-8")
    git(original, "add", "--", "notes.txt")
    (original / "notes.txt").write_text("staged note\nunstaged line\n", encoding="utf-8")
    (original / "scratch.txt").write_text("untracked note\n", encoding="utf-8")
    before = snapshot(original)
    require(
        before["status"].splitlines() == ["MM notes.txt", "?? scratch.txt"]
        and before["index_diff"] and before["worktree_diff"],
        "fixture does not contain all three kinds of local work",
    )

    write_settings(publisher, timeout=20, retries=1)
    commit_file(publisher, "settings.json", "Increase timeout")
    git(publisher, "push", "origin", "HEAD:refs/heads/main")
    stale_main = git(original, "rev-parse", "refs/remotes/origin/main")
    refresh(original)
    main = git(original, "rev-parse", "refs/remotes/origin/main")
    feature = git(original, "rev-parse", "refs/remotes/origin/feature")
    require(main != stale_main and feature == before["head"], "fresh refs differ from fixture")
    behind_ahead = git(original, "rev-list", "--left-right", "--count", f"{main}...{feature}").split()
    require(behind_ahead == ["1", "1"], "expected one commit on each side")

    sync = root / "sync"
    git(original, "branch", "backup-feature", feature)
    git(original, "worktree", "add", "-b", "sync-candidate", str(sync), feature)
    git(sync, "merge", "--no-ff", "--no-commit", main, expected=1)
    stages = [
        json.loads(git(sync, "show", f":{stage}:settings.json")) for stage in (1, 2, 3)
    ]
    require(
        stages == [{"timeout": 10, "retries": 1}, {"timeout": 10, "retries": 3},
                   {"timeout": 20, "retries": 1}],
        "three-way conflict does not show the expected base and both edits",
    )
    require(git(sync, "diff", "--name-only", "--diff-filter=U") == "settings.json",
            "unexpected conflict paths")
    write_settings(sync, timeout=20, retries=3)
    git(sync, "add", "--", "settings.json")
    require(not git(sync, "ls-files", "-u"), "conflict remains unresolved")
    require(git(sync, "diff", "--cached", "--name-only") == "settings.json",
            "resolution staged unexpected files")
    git(sync, "diff", "--cached", "--check")
    git(sync, "commit", "-m", "Merge fresh main into feature")
    synced = git(sync, "rev-parse", "HEAD")
    require(git(sync, "rev-parse", "HEAD^1", "HEAD^2").splitlines() == [feature, main],
            "sync merge is in the wrong direction")
    require(remote_tip(sync, "feature") == feature, "feature moved before push")
    git(sync, "push", "origin", "HEAD:refs/heads/feature")
    require(remote_tip(sync, "feature") == synced and remote_tip(sync, "main") == main,
            "sync pushed the wrong branch")

    (publisher / "target-only.txt").write_text("keep the latest target change\n", encoding="utf-8")
    commit_file(publisher, "target-only.txt", "Advance delivery target")
    git(publisher, "push", "origin", "HEAD:refs/heads/main")
    refresh(original)
    target = git(original, "rev-parse", "refs/remotes/origin/main")
    require(target != main and git(original, "rev-parse", "refs/remotes/origin/feature") == synced,
            "delivery was not based on both current refs")

    integration = root / "integration"
    git(original, "branch", "backup-target", target)
    git(original, "worktree", "add", "-b", "delivery-candidate", str(integration), target)
    git(integration, "merge", "--no-ff", "--no-commit", synced)
    require(git(integration, "diff", "--cached", "--name-only") == "settings.json",
            "delivery changed more than the reviewed settings")
    git(integration, "diff", "--cached", "--check")
    require(git(integration, "show", ":target-only.txt") == "keep the latest target change",
            "merge lost the target-only change")
    git(integration, "commit", "-m", "Integrate verified feature into latest main")
    delivered = git(integration, "rev-parse", "HEAD")
    require(git(integration, "rev-parse", "HEAD^1", "HEAD^2").splitlines() == [target, synced],
            "delivery merge is in the wrong direction")
    settings = json.loads(git(integration, "show", "HEAD:settings.json"))
    require(settings == {"timeout": 20, "retries": 3}, "final tree lost one team's change")

    require(remote_tip(integration, "main") == target, "target moved before push")
    git(integration, "push", "origin", "HEAD:refs/heads/main")
    require(remote_tip(integration, "main") == delivered, "remote main differs from verified commit")
    require(remote_tip(integration, "feature") == synced, "delivery changed the source branch")
    require(git(original, "rev-parse", "backup-feature", "backup-target").splitlines()
            == [feature, target], "one of the local recovery refs moved")
    require(snapshot(original) == before, "original worktree or staging changed")

    return {
        "status": "PASSED",
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "sync": {"behind": 1, "ahead": 1, "conflict": "settings.json",
                 "feature_before": feature, "upstream": main, "feature_after": synced},
        "delivery": {"target_before": target, "source": synced, "target_after": delivered,
                     "settings": settings, "target_only_change_preserved": True},
        "original": {"branch": before["branch"], "head": before["head"],
                     "staged_unstaged_untracked_preserved": True},
    }


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="git-integration-demo-") as name:
        print(json.dumps(exercise(Path(name)), indent=2))
