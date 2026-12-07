# Privacy and security review for the Marketplace

Reviewed on 2026-12-06 against candidate 0.9.6. It compares
[`PRIVACY.md`](../../PRIVACY.md) and [`SECURITY.md`](../../SECURITY.md) with
what Autodesk publishes about privacy (source GS in the
[index](README.md#sources); requirement MP-14 in the
[compliance matrix](COMPLIANCE_MATRIX.md)).

**Nothing in `PRIVACY.md` was changed by this review except its version
line.** The additions below are drafts. Each one is a statement the publisher
makes to users, so each needs the maintainer's approval before it is added.

Risks R-21 and R-29 are not affected by this review and stay open, pending
the maintainer's formal disposition.

## What Autodesk asks

> Every app must include a link to its applicable privacy policy in the app
> description and within the app itself.

and the policy must:

1. identify the data collected, how it is collected, and all uses of it;
2. confirm that third parties the data is shared with give the same
   protection;
3. explain retention and deletion;
4. describe how users revoke consent or request deletion.

The Publisher Agreement may ask for more. It could not be read
([maintainer actions](MAINTAINER_ACTIONS.md)).

## The link

| Where Autodesk wants it | Status |
|---|---|
| Within the app | **Present.** The dialog's **Help & Privacy** section has a **Privacy Policy…** button. It opens `https://github.com/zcohen-nerd/FusionToGitHub/blob/main/PRIVACY.md` in the browser. A unit test checks that the button opens the policy. Clicking it in Fusion is acceptance criterion G2, and Z5 for Autodesk's package; neither has been run. |
| In the app description | **In the draft.** The [listing](LISTING.md#full-description) ends with the same address, and the form has its own "Publisher Privacy Policy" field for it. |

The address points at the `main` branch, so it shows the policy as it stands
there, not necessarily that of the version installed. That is the intent:
one current policy, which says which version it describes, with changes
listed in the changelog. It also means the policy for 1.0 must be on `main`
before the listing is published, which merging the release does.

## The four points

| Point | What `PRIVACY.md` says today | Assessment |
|---|---|---|
| 1. Data collected, how, and all uses | "The add-in has no server and collects nothing." It then lists everything that is sent (design files, note, Git name and email, date and time, history file, branch names), to whom (the repository the user configured), and everything stored on the computer, with locations. | **Covered for the add-in.** One gap comes with the Marketplace itself: see [What Autodesk gives the publisher](#what-autodesk-gives-the-publisher). |
| 2. Third parties give the same protection | The publisher passes no data to anyone, because it receives none. The policy says the receiving service, normally GitHub, handles the data "under its own terms and privacy statement". | **Covered in substance, not in so many words.** The policy does not say outright that the publisher shares data with no third party. Proposed addition A. The publisher cannot confirm how GitHub protects data: GitHub is a service the user chooses and has an account with, not a processor acting for the publisher. The policy should not promise otherwise. |
| 3. Retention and deletion | A table gives, for each thing stored on the computer, where it is and until when it is kept. "Deleting your data" has the steps for the log, the token, the settings and the add-in, and explains that commits stay in a repository's history until the repository is deleted. | **Covered for the add-in.** The step for removing the add-in names the `AddIns` folder, which is where the GitHub ZIP is installed. Add the Marketplace way once Autodesk's installer has been tested (criterion Z4), not before. |
| 4. Revoking consent, requesting deletion | The steps for deleting are there. The words "consent" and "request" are not. | **Gap in wording.** Since the publisher holds no user data, there is nothing a user could ask the publisher to delete, but the policy should say so, and say how to reach the publisher. Proposed addition B. |

## What the review looked for besides

| Topic | Where it is covered | Finding |
|---|---|---|
| Telemetry, analytics, tracking | `PRIVACY.md`, "What the add-in does not do"; `SECURITY.md`, first paragraph | None exists. The add-in's code imports nothing that opens a connection: only `urllib.parse` (to read addresses) and `webbrowser` (to open the user's browser). Checked by reading the imports for this review; the package check also refuses any module that is not Python's standard library or Fusion's API. |
| Network connections | `PRIVACY.md`: Git to the configured repository; the browser for **Privacy Policy…** and **Open on GitHub** | Accurate for 0.9.6. The DEF-005 correction added none. |
| Where a backup can be sent | `SECURITY.md`, "Where a backup is sent"; `PRIVACY.md` | Accurate. This is risk R-29, which stays open. |
| Credentials | `SECURITY.md`, "How authentication works"; `PRIVACY.md`, storage table | Accurate. This is risk R-21, which stays open. No test in this work touched the real Windows Credential Manager. |
| The log | `PRIVACY.md`, storage table; `SECURITY.md`, "Local files" | Accurate. The log lines added in 0.9.6 carry message types and counts, no user data. |
| What is published, and to whom | `PRIVACY.md`, "What is sent, and to whom"; the publication notice in the add-in | Accurate. |
| Data held by GitHub or Autodesk | `PRIVACY.md` says GitHub handles data under its own terms, and that copies in forks and clones are outside the user's control | Accurate, and it promises nothing on GitHub's behalf. Autodesk is not mentioned: see below. |
| Reporting a security problem | `SECURITY.md`, "Reporting a problem" | Depends on a repository setting (private vulnerability reporting) that only the maintainer can turn on. |
| Legal commitments | `SECURITY.md`, "Expectations"; `LICENSE` | Best effort, no warranty. Nothing here adds a commitment. |

## What Autodesk gives the publisher

This is the one place where publishing on the Marketplace changes a fact the
policy states.

Autodesk's publisher FAQ and its submission overview say that the publisher
can be notified by email of each download and can export download records.
Autodesk's material describes these as containing customer information; which
fields, it does not say in anything that could be read.

`PRIVACY.md` says: "the maintainer receives nothing from you." For someone
who downloads from the Marketplace, that would no longer be the whole truth.
The data would come from Autodesk, under Autodesk's own terms with that
customer, and not from the add-in, but a privacy policy that Autodesk links
from the listing should say so.

What is needed is a decision and then a sentence, in that order:

1. **Decide** whether to receive download notifications and whether to export
   download records at all ([maintainer actions](MAINTAINER_ACTIONS.md)).
2. **Look** at what such a record contains, once the publisher account exists.
3. **Then** approve wording that matches. Proposed addition C is a draft for
   the case where the maintainer uses neither.

No retention period is proposed here, because none exists yet and inventing
one would be a commitment made on the maintainer's behalf.

## Proposed additions

For the maintainer's approval. None is in `PRIVACY.md` yet.

**A. Third parties** (to follow "What the add-in does not do"):

> **No sharing.** The maintainer does not share your data with anyone,
> because the add-in sends the maintainer nothing. The service that receives
> your backups (normally GitHub) is one you chose and have your own account
> with; it handles what you send it under its own terms and privacy
> statement, which the maintainer does not control.

**B. Consent and deletion requests** (a new section before "Changes and
contact"):

> ## Withdrawing consent and asking for deletion
>
> The add-in sends nothing until you click **Back up now**, and before the
> first backup to each repository it tells you what will be published and
> asks you to confirm. To stop, don't back up; to remove the add-in and what
> it stored on your computer, follow "Deleting your data" above. To remove
> what you published, delete it on the service you sent it to.
>
> The maintainer holds no data about you from the add-in, so there is nothing
> to request from the maintainer. If you believe otherwise, write to
> *[contact chosen by the maintainer]*.

The contact is the open point. Today the policy names the public issue
tracker, which is not a place for a privacy request with personal details in
it. Whether to publish an email address is the maintainer's decision.

**C. Autodesk's Marketplace** (to follow addition A), in the version for a
maintainer who uses neither notifications nor records:

> **If you got the add-in from the Autodesk App Store:** Autodesk knows that
> your Autodesk account downloaded it and handles that under its own privacy
> statement. Autodesk offers publishers information about downloads. The
> maintainer does not collect or keep it.

If the maintainer does use them, the sentence has to say what is received,
what it is used for and how long it is kept, and the maintainer has to supply
those facts.

## What was changed

Only the "Last updated" line of `PRIVACY.md`, to name 0.9.6. The policy's
substance is the same as in 0.9.5.

## Still to do

| What | Who |
|---|---|
| Approve, change or reject additions A, B and C | Maintainer |
| Choose the contact for privacy questions | Maintainer |
| Decide on download notifications and records | Maintainer |
| Read the Publisher Agreement for privacy terms beyond the four points | Maintainer |
| Turn on private vulnerability reporting, or change the "Reporting a problem" text | Maintainer (repository setting) |
| Add the Marketplace way of uninstalling to "Deleting your data" | After criterion Z4, on Autodesk's package |
| Formal disposition of R-21 and R-29 | Maintainer |
