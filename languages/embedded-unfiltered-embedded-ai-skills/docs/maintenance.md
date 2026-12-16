# Maintenance and private synchronization

Keep a private remote whose location and credentials live in local Git configuration, outside the library. Once you have created that remote and pushed a reviewed revision yourself, use the remote URL on another machine to clone it.

```bash
git clone <your-private-repository-url> codex-engineering-skills
cd codex-engineering-skills
```

For an existing clean checkout that tracks the shared private branch, review incoming changes before advancing it.

```bash
git status --short
git fetch
git log --oneline HEAD..@{upstream}
git diff HEAD..@{upstream}
git merge --ff-only @{upstream}
python -B scripts/deploy.py update --dry-run
python -B scripts/deploy.py update
```

Resolve a diverged branch manually. Review the change and choose the intended revision before updating installed copies. The installer uses the current checkout. Run the install command with the new selection when adding a profile or skill. The update command accepts repeated `--skill` selectors for installed skills. It leaves managed skills retired from the checkout for explicit removal.

For uninstall, review `python -B scripts/deploy.py uninstall --dry-run`, then replace `--dry-run` with `--yes` to apply. Add `--skill NAME` to limit either operation. Uninstall leaves an entire package in place if it has missing files, local edits, or extra files. Preserve those changes, restore the recorded version from a trusted checkout, and retry. To restore global instructions after replacement, review the generated backup against the current instructions, preserve any later edits, and restore the version you want manually.

## Interrupted transaction

Deployment holds a lock per installation scope, prepares each package and its journal under `staging-*`, and validates the flushed journal before an atomic no-replace rename activates it as `transaction-*`. No live package moves before activation. Incomplete `staging-*` directories are ignored by the lifecycle commands and kept for inspection. Linux uses descriptor-relative `renameat2`, macOS uses descriptor-relative `renameatx_np`, and Windows uses native handle-relative opens and renames with reparse traversal disabled on opens. All three refuse an occupied destination. Linux and macOS use `flock`; Windows uses `LockFileEx`. If a write fails before package publication, deployment can restore the detached original. After publication it leaves the live directory, original backup and journal in place for explicit recovery. Recovery takes the same `--project` argument as the original command for project installations.

```bash
python -B scripts/deploy.py recover
python -B scripts/deploy.py recover --apply
python -B scripts/deploy.py list
```

The first command previews file moves. Applying recovery under the deployment lock selects the authoritative version from the ownership manifest. An uncommitted operation can restore the original package or move the uncommitted publication into recovery storage if its recorded directory identity and fingerprints match. A committed operation keeps the committed package. If only archiving was interrupted, the active journal still contains the data needed to finish it. Legacy journals without an identity for a required move need manual inspection. Recovery can still archive a legacy transaction when no package move is required. Fresh successful installs retain small `completed-*` journals. Update, uninstall, and explicit recovery retain `recovered-*` archives. Repeat recovery to finish an earlier recovery that stopped partway.

If recovery flags a changed package, missing or inconsistent journal, or conflicting path, leave the files in place and compare the journal and manifest to trusted checkout copies. Keep a separate copy of the state directory and installed package. The journal's `operation.json` declares the old and new fingerprints, `previous/` may contain the moved original, `incoming/` the staged package and `displaced/` a moved uncommitted package. Resolve the mismatch manually and move the transaction directory out of the active state directory after the manifest agrees with the verified installed package. The recovery test covers process termination; filesystem corruption and sudden power loss can require manual restoration.

### Retained originals

Update and uninstall retain each detached original directory in the private `recovered-*` archive, along with its operation journal. A writable handle opened before the move can still save into the archive after deployment returns. The deployer therefore keeps even originals that matched the ownership record during reconciliation. Archives remain until you remove them.

If reconciliation detects a change immediately after detaching the original, deployment stops before committing. Run the recover command to check the journal. If it reports changed content, close editors holding the package and preserve the changed `previous/` or `displaced/` files separately. Restore a verified copy matching the committed manifest at the installed path before moving the active journal aside. Review and merge any recovered work manually. For an already archived package, compare its journal and contents against your intended version before deciding what to keep. Review and remove archives only after all writers have closed their handles and you have preserved any needed edits. Archive storage grows with updates and removals.

The deployment lock coordinates cooperating installer commands. Use an installation scope and checkout writable only by trusted users and stop external writers before applying recovery. Update and uninstall verify the managed directory identity and fingerprints after acquiring the source guard and check again after detaching it. Directory-relative moves cannot be redirected by a replacement parent entry. Windows binds the rename to the opened source object. On POSIX an opened directory can itself be moved, and a leaf can still be replaced between the last identity check and the rename syscall. Neither platform freezes a live tree. An editor may still write to a detached package, which is retained for inspection. Other staging and manifest operations rely on a trusted scope.

Activation has atomic namespace visibility on supported local filesystems. The journal data is flushed before activation, but this does not guarantee power-loss durability of the parent directory entries or order the journal, package and ledger renames across a crash. The installer does not force those directory updates to stable storage on Windows, Linux or macOS. Power loss or filesystem damage can require manual repair.
