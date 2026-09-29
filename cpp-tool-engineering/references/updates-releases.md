# Auto-update and release reference

## Contents
1. Version source
2. Update channels
3. Release package
4. Client update flow
5. Development checkout protection
6. Rollback and recovery
7. Release CI

## 1. Version source

Keep one authoritative version source, commonly root `VERSION` using SemVer.

Derive CMake/project definitions, `--version`, package metadata, tag checks, and updater comparison from it. Do not maintain independent hand-edited versions in several files.

## 2. Update channels

Separate stable release updates from development branches.

Normal users should follow a stable release endpoint/channel. Beta/nightly channels can exist, but must be explicit and independently selectable.

Do not treat the newest commit on `main` as a production update package by default.

## 3. Release package

A self-update package should contain:

- explicit package/manifest format version;
- application version;
- managed file list;
- per-file size + cryptographic hash;
- install marker identifying a release-managed install;
- optional platform/architecture metadata.

Publish a checksum/signature for the archive itself as well. HTTPS alone is transport security, not package identity validation.

Exclude user/runtime data such as local registry/config, workspaces, logs, caches, and project outputs unless the product intentionally migrates them.

## 4. Client update flow

Recommended flow:

```text
check stable release
-> compare versions
-> download to staging
-> verify archive
-> safe extract
-> verify manifest + files
-> request restart/apply
-> running process exits
-> backup managed files
-> replace atomically where possible
-> restart
-> verify new version/health
```

Never partially overwrite the live installation before the package is completely verified.

On Windows, replace running executables only after the owning process exits, usually through a small external helper/updater process.

## 5. Development checkout protection

A directory containing `.git` should default to development mode:

- detect new stable releases;
- optionally show release notes/link;
- never self-overwrite files;
- never `git pull`, checkout tags, reset branches, or change the developer's working tree automatically.

This prevents collision with local edits, stacked PRs, and other agents.

## 6. Rollback and recovery

Before replacing live files, back up every managed file that may be changed.

If apply fails:

- restore replaced files in reverse order;
- remove newly created managed files where safe;
- preserve logs explaining failure;
- do not delete user/runtime data;
- avoid infinite update/restart loops.

Consider a post-update health/version check and retain the last known-good package or backup.

## 7. Release CI

Stable release workflow should verify:

- tag format matches SemVer policy;
- tag version equals authoritative `VERSION`;
- tagged commit is already contained in the canonical release branch;
- unit + integration tests pass;
- platform build succeeds;
- compiled `--version` equals package version;
- package builder smoke test succeeds;
- checksum/signature is generated;
- assets have deterministic names expected by the updater.

Feature PRs may test packaging but should not publish stable releases.
