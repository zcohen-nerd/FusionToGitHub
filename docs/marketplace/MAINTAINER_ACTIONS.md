# Maintainer actions

Everything on the way to the Marketplace that only the maintainer can do or
decide, as of 2026-12-06 and candidate 0.9.6. Nothing here was done, decided
or assumed on the maintainer's behalf.

They are grouped so that each group can be handled in one sitting, in the
order of the [qualification plan](QUALIFICATION_PLAN.md).

## 1. One session in Fusion (under an hour)

| | Action | Where |
|---|---|---|
| 1.1 | Run the focused retest of 0.9.6 | [`tests/live/RETEST_0_9_6.md`](../../tests/live/RETEST_0_9_6.md) |
| 1.2 | In the same session, measure the start-up time Autodesk's way | [Startup performance](STARTUP_PERFORMANCE.md) |
| 1.3 | Decide whether DEF-005 is *Verified* | [Defect register](../../tests/DEFECT_REGISTER.md) |

## 2. Autodesk account and agreement

Nothing was registered or accepted for you.

| | Action | Note |
|---|---|---|
| 2.1 | Create the publisher account (or choose the Autodesk account to publish under) | The name and email on the profile are shown to Autodesk's reviewers; decide which identity is public (4.3) |
| 2.2 | **Read the Publisher Agreement**, then decide whether to accept it | It is shown when you choose "Publish a New Product". It outranks every published guideline and could not be read for this preparation. Look for: fees (Autodesk's FAQ cites sections 1.8 and 4.3), license terms (Exhibit A), privacy and data obligations, support obligations, warranty and indemnity, and anything about open-source software |
| 2.3 | Compare the agreement with the [compliance matrix](COMPLIANCE_MATRIX.md) and note anything the matrix lacks | Rows MP-01 and MP-23 are *Not assessed* for this reason |
| 2.4 | Download the icon guidelines and the submission form template, which were refused to this review, and Autodesk's trademark guidelines | Settles the icon's border question and the title question (MP-16, MP-20) |
| 2.5 | Ask Autodesk (appsubmissions@autodesk.com) two questions: does Autodesk build the bundle and its `PackageContents.xml` from plain add-in files, or must the publisher supply them; and is the load time under 0.005 seconds a condition of acceptance | MP-09 and MP-07. Asking is not submitting. A [draft](#draft-of-the-questions-to-autodesk) is below |

### Draft of the questions to Autodesk

For 2.5. Change it as you see fit; it commits you to nothing.

```text
I am preparing to submit a Fusion add-in (Python, Windows) to the Autodesk App Store and have two questions before I do.

1. Packaging. The publishing guidelines for Fusion say the installed add-in must be in a .bundle folder with a PackageContents.xml and a Contents folder, and that Autodesk creates the installer. My add-in is a folder of Python files with its .manifest. Do you build the bundle and its PackageContents.xml from those files, or should I supply them? If I should, is there a template or a sample for a Fusion Python add-in, and where does the .manifest file go: in the bundle's root or in Contents?

2. Load time. The guidelines say to keep the load time under 0.005 seconds. Is that a condition of acceptance or a recommendation, and is it the time on the "ran script" line of the performance log?
```

## 3. Decisions that can change the product

Decide these before formal acceptance, so that acceptance is done once.

| | Decision | Options and recommendation |
|---|---|---|
| 3.1 | **Start-up time**, once measured | If the figure is above Autodesk's target: submit as it is and let Autodesk's answer to 2.5 decide, or authorize one of the changes listed in [startup performance](STARTUP_PERFORMANCE.md). Recommendation: measure and ask first. No change was made on an unmeasured target |
| 3.2 | **The two-copies warning.** It tells the user to remove a copy in Fusion's Add-Ins list, which is not how a Marketplace copy is removed | Leave it until Autodesk's installer has been seen (recommended), or reword it now in a new candidate |
| 3.3 | **macOS on the Marketplace** | The drafts assume Windows only. Offering macOS would widen the supported platforms; it is experimental and has never been run in Fusion |
| 3.5 | **Six automated review comments on pull request #29,** posted after it was merged | Listed with an assessment in the [implementation report](../audit/RC7_Implementation_Report.md#8-decisions-and-deviations). None was acted on: they are outside what 0.9.6 was authorized to change. One concerns the add-in's start-up code, one an acceptance criterion |
| 3.4 | **License.** The add-in is under the MIT license. Autodesk supplies a standard end-user license, and a publisher's own must contain the minimum terms of the agreement's Exhibit A | Nothing was changed. Whether MIT and Autodesk's license sit together is answered by the agreement (2.2); it may need legal advice |

## 4. Decisions for the listing

None of these changes the product. Drafts are in the [listing](LISTING.md).

| | Decision | Note |
|---|---|---|
| 4.1 | **Price type:** free, trial, paid or subscription | Not assumed. A PayPal account is needed only to charge. The add-in is free and open source on GitHub, and the MIT license lets anyone redistribute it |
| 4.2 | **Title** | Recommended: *Push to GitHub*, the name the add-in already has in Fusion. Check Autodesk's and GitHub's trademark rules (2.4) |
| 4.3 | **Publisher identity:** the name, and the company URL if any | The manifest and the license name Zachary Cohen as author |
| 4.4 | **Support contact.** The form requires one | The drafts publish only the issue tracker. Whether to publish an email address is yours to decide |
| 4.5 | **Contact for privacy questions** | The public issue tracker is not the place for one ([privacy review](PRIVACY_REVIEW.md#proposed-additions)) |
| 4.6 | **Privacy additions A, B and C:** approve, change or reject | Each is a statement you make to users |
| 4.7 | **Download notifications and download records:** receive them or not | Either way the privacy policy has to say what you receive and keep. If you use them, you supply the purpose and the retention period; none was invented |
| 4.8 | **Categories and compatible Fusion versions** | Chosen in the form. Marking a version means you tested with it and can support it |
| 4.9 | **Video:** make one or not | Optional. An outline is in the listing |

## 5. Formal acceptance (several sessions)

| | Action | Where |
|---|---|---|
| 5.1 | Run the acceptance campaign on the final candidate, steps 0 to 19, and record the results | [`tests/MANUAL_CHECKLIST.md`](../../tests/MANUAL_CHECKLIST.md); [Stage A](QUALIFICATION_PLAN.md#stage-a-before-autodesk-submission) |
| 5.2 | Capture the screenshots during step 15, with synthetic designs and a disposable repository only | [Shot list](LISTING.md#screenshot-plan) |
| 5.3 | Run the usability sessions | [`docs/USABILITY_TEST.md`](../USABILITY_TEST.md) |
| 5.4 | Give every failure a disposition | [Defect register](../../tests/DEFECT_REGISTER.md) |

## 6. Risk dispositions

Formal acceptance of a risk is yours alone. None was accepted or closed.

| | Risk | State |
|---|---|---|
| 6.1 | **R-21** (a repository's hooks or settings could expose the stored token) | Open, not accepted. Your review of the mitigation is pending |
| 6.2 | **R-29** (a folder's Git settings send a backup somewhere else) | Open: mitigated, not accepted |
| 6.3 | **R-11** (Autodesk rejects the submission) | Open. Reinstated as a requirement of version 1.0 by your decision of 2026-12-06. It can be closed only after Autodesk's review |
| 6.4 | The other open risks | [Risk register](../RISK_REGISTER.md) |

## 7. Repository settings

Administrative settings were not touched.

| | Setting | Why |
|---|---|---|
| 7.1 | Turn on private vulnerability reporting | `SECURITY.md` points reporters to it |
| 7.2 | Add the tag ruleset in [CONTRIBUTING → Releasing](../../CONTRIBUTING.md#recommended-tag-ruleset) | A pushed version tag must never move |
| 7.3 | Turn on SHA-pinning enforcement for actions, then do one Release dry run | Every action is already pinned |
| 7.4 | Update the repository description when a running-history release is published | It is shown in the Community Store |

## 8. Release and submission

Each needs your explicit authorization. None was started.

| | Action | Where |
|---|---|---|
| 8.1 | Decide the order: GitHub first (recommended), or both together | [Why the gates are not circular](QUALIFICATION_PLAN.md#why-the-gates-are-not-circular) |
| 8.2 | Merge the release pull request, tag and publish 1.0.0 | [CONTRIBUTING → Releasing](../../CONTRIBUTING.md#releasing) |
| 8.3 | Submit to Autodesk | [Stage B](QUALIFICATION_PLAN.md#stage-b-submission) |
| 8.4 | Test the package Autodesk builds, then approve its publication | [Stage C](QUALIFICATION_PLAN.md#stage-c-after-autodesks-review-before-marketplace-publication) |
| 8.5 | Tell DiegoV71 (issue #11) when a candidate is ready for an independent macOS and Community Store test | A standing courtesy; unchanged |

## What is not waiting for you

Done in 0.9.6 and needing no decision: the correction of DEF-005 and its
regression tests; the submission-package command; the criteria added to the
acceptance matrix; the documents in this folder.
