# Security

FusionToGitHub is a local Autodesk Fusion add-in. It has **no server, no
account system, no telemetry, and makes no calls to the GitHub API**. Everything
it does is run the `git` command-line tool already installed on your computer.
This document describes exactly how it handles your GitHub credentials, and how
to report a problem. What it stores and sends in general is in
[PRIVACY.md](PRIVACY.md).

If anything here does not match what the code does, that is a bug. Please
report it (see [Reporting](#reporting-a-problem)).

**In short:**
- Normally the add-in never sees your GitHub password or token: Git and Git
  Credential Manager sign you in through your browser.
- If you choose to store a token (Windows only), it is kept in Windows
  Credential Manager and only ever sent to the one repository you stored it
  for, over https. The add-in refuses to use it when a repository's settings
  could send it anywhere else.
- Tokens and passwords never appear in the add-in's settings, log, messages or
  your repository.
- Use a fine-grained token limited to one repository with *Contents: Read and
  write*, and revoke it on GitHub if it might have leaked.
- The rest of this page is the detail, for people who want to check it.

---

## How authentication works

There are two paths. You choose with **Use stored token** in the dialog's
**Advanced** section.

### 1. Default: Git signs you in (Git Credential Manager)

With **Use stored token** off, the add-in runs `git` with no credential handling
of its own. Git authenticates the way it always does, usually through **Git
Credential Manager (GCM)**:

- **Windows:** GCM ships with Git for Windows. The first push opens a browser
  window (or offers a device code) to sign in to GitHub. GCM keeps the result
  in Windows Credential Manager as `git:https://github.com`.
- **macOS (experimental):** GCM is **not** included with every Git install; the
  Git from Xcode's command line tools and Homebrew's `git` don't include it.
  Install GCM separately, or use SSH keys, or HTTPS will fail to sign in.
- Later pushes reuse the stored credential with no prompt.

That credential is created and owned by Git (or GCM), not by this add-in.

### 2. Optional (Windows only): a token you store yourself

**Manage Token…** shows a **Token** field that hides what you type (dots
instead of characters), plus an optional **Token username**. **Save Token**
stores them:

- The token is written to **Windows Credential Manager** as a *Generic*
  credential named `FusionToGitHub::<repository name>`, one per configured
  repository (`PushController.store_token`, `src/credentials.py`). The dialog clears the
  field right after saving.
- On each push, the add-in reads and checks it (`PushController._token_for`) and gives it to Git
  through a **temporary credential helper** (`token_auth` in
  `src/fusion_git_core.py`):
  - The token is passed only to the commands that talk to GitHub
    (`ls-remote`, `fetch`, `push`). Local git commands never receive it.
    Since 0.7.0 it is **not in any process's environment**: for each of those
    commands the add-in writes it to a file in a new folder, the helper reads
    it from there, and when that one command ends the file is overwritten and
    deleted. Only the file's location is in Git's environment. On Windows the
    folder is in your own `%LOCALAPPDATA%\PushToGitHub\credentials`, or, if
    that can't be used, in `.PushToGitHub_AddIn_Data` in your home folder (by
    default only you, the system and administrators can open it, and it isn't
    synced), not in the temporary folder, which can be redirected to a shared
    place. On macOS and Linux it is an owner-only folder in the temporary
    folder. A folder left behind by a crash is deleted by a later push once it
    is an hour old (no Git command runs that long).
  - For those commands, every other credential helper is switched off
    (`-c credential.helper=`), so GCM or a `store` helper can't save a copy of
    the token, and a stale saved credential can't be used instead of it.
  - The helper is registered for **one host only**: the host of the
    repository's address (for example `github.com`). The token is never
    offered to any other server, even if the repository's address is changed.
  - The token is only sent over **https**. If the repository's address is
    `http://` or SSH, the push stops with an explanation.
  - `GIT_TERMINAL_PROMPT=0` is always set, so Git never waits for input.

  - **Repository hooks don't run** for those commands. Since 0.6.0 the
    add-in points `core.hooksPath` at an empty temporary folder for any Git
    command that carries the token, so a repository's own `pre-push` (or
    other) hook can't read it from the environment. If you rely on a
    `pre-push` hook, it still runs when you push from your own Git tools,
    and when the add-in pushes through Git Credential Manager (path 1),
    which passes no token to Git. Commit hooks never run: the add-in builds
    its commits with `git commit-tree`.
  - **Nothing else a repository configures runs either.** Only the https
    transport is allowed (`GIT_ALLOW_PROTOCOL=https`), so an address
    rewritten to `ext::<command>`, `file://` or SSH can't start a program.
    No askpass program is inherited, submodules aren't fetched or pushed, a
    repository's own `core.alternateRefsCommand` doesn't run, and Git's
    automatic background maintenance (`gc --auto`) is off for these commands.
    A `GIT_SSL_NO_VERIFY` setting in your environment is ignored for them, so
    the token is never sent over a connection whose certificate isn't checked.
  - **A repository's own proxy or certificate settings stop the push.** If
    the repository's `.git/config` (or a file it includes) sets a proxy
    (`http.proxy`, `http.<url>.proxy`, `remote.<name>.proxy`) or changes TLS
    trust (`http.sslVerify`, `http.sslCAInfo`, client certificates, and
    similar), those settings could pass the token to someone else, so the
    add-in refuses to send it and says which setting to remove. Proxy
    settings in your *global* Git config (for example a company proxy) are
    used as normal.
  - The token goes only to the **repository** you chose. With a stored
    token, every address the folder would fetch from or send to must be
    exactly the saved one (same protocol, server, port and path), there must
    be only one address to send to, and the server must be the one the token
    was saved for. Otherwise the push is refused before the token is used.
    See [Where a backup is sent](#where-a-backup-is-sent).
  - HTTP tracing you may have switched on (`GIT_TRACE_CURL`,
    `GIT_CURL_VERBOSE`) is off for these commands, and Git's redaction is
    forced on, so the token can't end up in a trace file or an error message.
  - **Known limits:** while one of those commands runs (usually seconds),
    another program running as *you* could find and read the file. Such a
    program can already read the stored token from Windows Credential Manager,
    so this isn't a new exposure (risk R-21). Other standard users can't open
    the folder, unless you have changed the permissions of your profile
    folders. Because the token is briefly on disk, its bytes may remain in
    unused disk space after deletion, and antivirus software may scan the
    file while it exists.

The developer test harness `src/push_cli.py` (not part of the installed add-in)
reads a token from the `FUSION_TO_GITHUB_TOKEN` environment variable or from a
hidden prompt (`--pat-prompt`). It never accepts one as a command-line argument,
because other programs can read a process's command line.

### Where a backup is sent

A backup goes to **one repository: the one whose address you saved** for that
entry in the list (the one named in the notice before your first backup).
Since 0.9.3 the add-in checks this before every backup, **whichever way you
sign in**, first in the dialog and again when the backup starts, before it
contacts any server.

- Git can send one push to several places. A remote can have more than one
  address (`remote.origin.url` or `remote.origin.pushurl` given more than
  once), a separate address for sending (`pushurl`), and rules that rewrite
  addresses (`url.<base>.insteadOf`, `pushInsteadOf`), in the folder's own
  settings, in files they include, or in your global settings.
- The add-in asks Git itself for every address it would fetch from and send
  to, after all of that is applied, so the check and the push can't read the
  settings differently.
- The backup is **refused, and nothing is sent anywhere**, if there is more
  than one address to send to, if any address is a different repository from
  the saved one, or if the addresses can't be read. That includes the first
  commit the add-in makes in an empty repository.
- It is also refused if the folder's Git settings replace the program Git
  starts at the other end (`remote.origin.receivepack`,
  `remote.origin.uploadpack`): over SSH that program can hand the backup to
  another repository while the address stays the same.
- Two addresses are the same repository when the protocol, the server, the
  port and the path are the same. Spelling that doesn't change those is
  ignored: a default port written out, the short SSH form, a user name in an
  https address, a trailing slash, and, as on GitHub, a `.git` ending and
  capital letters in the path.
- On github.com only, and only with Git's own sign-in, the same repository
  reached by SSH where you saved the https address (or the other way round)
  is accepted. With a stored token it is not.
- Your Git settings are never changed to make a backup go through. The
  message names the address and the settings to look at, and **Check My
  Setup…** reports the same problem.
- A backup sends one branch. It never sends tags from the local folder, even
  if your Git settings say tags should follow (`push.followTags`).

Limits:

- **The check is about addresses.** It doesn't cover Git settings that run
  other programs or route the connection: a `pre-push` hook in the folder
  (when you don't use a stored token), `core.sshCommand`, your SSH
  configuration, a proxy, a remote helper (`remote.origin.vcs`), or a
  credential helper can still act on a backup or carry it through another
  machine. Push options you have configured (`push.pushOption`) are sent
  along. Only back up from a folder you set up
  yourself or trust (see [What is stored where](#what-is-stored-where)).
- It can't know that two different addresses lead to the same repository:
  the old address of a renamed repository, or an SSH host alias from your
  own SSH configuration (`git@github-work:you/repo.git`). Those are refused.
  Make the saved address and the folder's address the same.
- A redirect by the server isn't seen. On a server other than GitHub that
  treats `repo` and `repo.git`, or `Repo` and `repo`, as two repositories,
  the add-in doesn't tell them apart.
- A program that changes the folder's Git settings in the moment between
  the check and the push isn't detected; such a program can already run Git
  as you.

### What the add-in never does

- It never calls `api.github.com` and never runs an OAuth flow of its own.
- It never creates the GitHub repository for you.
- It never writes your token to its config file, its log, the repository, the
  commit history, or Git's own credential stores.
- It never accepts a repository address with a password or token in it, such
  as `https://user:TOKEN@github.com/you/repo.git`. If an existing repository's
  address already contains one, every push shows a warning explaining how to
  remove it.
- Error messages and the log hide anything that looks like a URL password or a
  GitHub token (`ghp_…`, `github_pat_…`), and the stored token itself.

---

## Least privilege: which token to use

GitHub accepts both fine-grained and classic personal access tokens. Prefer
fine-grained.

### Fine-grained token (preferred)

GitHub → *Settings → Developer settings → Personal access tokens →
Fine-grained tokens → Generate new token*:

- **Resource owner:** your account (or the organisation that owns the repo).
- **Repository access:** *Only select repositories* → just the repositories you
  back up with this add-in.
- **Permissions:** **Repository permissions → Contents → Read and write**. That
  is the only permission a push needs. (`Metadata: Read-only` is added
  automatically.)
- **Expiration:** the shortest that is practical for you; renew it.

Don't grant `Administration`, `Workflows`, `Secrets`, `Actions`, or any
account or organisation permission. The add-in uses none of them.

### Classic token (only if fine-grained is unavailable)

The minimum scope is **`repo`** (or **`public_repo`** if every repository you
push to is public). `repo` is broad: it grants access to **every** repository
your account can reach. Set an expiration.

---

## Where credentials must never go

A GitHub token is a password. Keep it out of anything that can be shared,
committed or logged:

- **Repository files or addresses.** Never put a token in a file in the repo,
  in `.git/config`, or in a remote address. Use **Manage Token…** (or GCM)
  instead.
- **Commit messages and branch templates.** These are written into history and
  into the repository's `CHANGELOG.md`.
- **Screenshots and screen shares.** The Token field is masked, but don't paste
  a token while recording anyway.
- **Bug reports.** The log (`~/.PushToGitHub_AddIn_Data/PushToGitHub.log`)
  never contains the token, but it does contain folder paths, repository
  addresses, your Git messages and design names. **Read it and remove anything
  private before attaching it**, and never attach a private design file.

If a token is exposed anywhere, **revoke it on GitHub immediately** (below) and
create a new one.

---

## Deleting vs. revoking a token

These are different actions, and you usually want both:

| Goal | Action |
|------|--------|
| Stop this add-in using the stored token | **Advanced → Manage Token… → No (Delete it)**. This removes the `FusionToGitHub::<repo>` entry from Windows Credential Manager. It does **not** affect GitHub. |
| Make the token useless everywhere | GitHub → *Settings → Developer settings → Personal access tokens* → delete it. Every copy stops working immediately. |
| Clear the browser sign-in credential (path 1) | Windows: *Credential Manager → Windows Credentials* → remove `git:https://github.com`. macOS: *Keychain Access* → remove the `github.com` entry. Or run `git credential-manager github logout`. |

When you rotate or lose a token, revoke it on GitHub first, then clean up the
local copies.

---

## Local files

| File | Contains | Protection |
|------|----------|------------|
| `~/.fusion_git_repos.json` | Saved repositories: folder, address, formats, templates, options | Owner-only (`600`) on macOS. On Windows, your user profile folder is private to you. |
| `~/.PushToGitHub_AddIn_Data/PushToGitHub.log` (+ up to 3 older copies, 1 MB each) | What the add-in did, with folder paths, addresses and Git messages; secrets redacted | Owner-only on macOS. **Help & Privacy → Clear Log** deletes them. |

Git hooks, filters and `core.fsmonitor` configured *in a repository* run when
the add-in runs Git there, as they do for any Git command (except hooks during
a push with a stored token, above). Only use the add-in with repositories you
trust.

---

## Reporting a problem

- If the repository's **Security** tab offers **Report a vulnerability**, use
  it: that is a private channel to the maintainer.
- Otherwise, for a **sensitive** issue (for example a way the token could leak),
  open a minimal [issue](https://github.com/zcohen-nerd/FusionToGitHub/issues)
  saying only *"security issue, details withheld; please open a private
  channel"*, with **no technical detail**, and wait for a reply.
- For anything **not sensitive** (a crash, a confusing message), open a normal
  issue with `security` in the title. Never include a token or a private
  design.

*Maintainer note:* turn on **Settings → Code security → Private vulnerability
reporting** to provide the private channel above.

## Expectations

Single maintainer, best effort, no guaranteed response time, no bug bounty.
Confirmed security fixes are noted in the release notes. The software is
provided without warranty (see [`LICENSE`](LICENSE)).
