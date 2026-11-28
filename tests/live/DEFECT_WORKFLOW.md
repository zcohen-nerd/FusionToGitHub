# Reporting problems during live testing

Live testing of a release candidate has two stages:

1. **Exploratory testing.** Use the add-in the way you normally would, try
   things out, and look for bugs and anything confusing. There's no script.
   Defects found are fixed in a new candidate (0.9.2, 0.9.3, …).
2. **Formal acceptance.** Work through [`../MANUAL_CHECKLIST.md`](../MANUAL_CHECKLIST.md)
   against the corrected candidate. Only this stage records *Pass* or *Fail*
   in [`../acceptance/criteria.csv`](../acceptance/criteria.csv), and only
   with evidence.

You don't keep any records yourself in either stage.

## What you do

When something goes wrong, surprises you, or reads badly, **say so in the
chat, in your own words**, and keep testing. Some examples:

> The success message said "Backed up", but the link opened the repository's
> main page, not the design folder.

> Check My Setup took about 20 seconds and Fusion felt frozen.

> I didn't understand what "Backup branch" meant.

If you can, add:

- **Screenshots.** Press Win+Shift+S and paste the screenshot into the chat,
  or save it into `%USERPROFILE%\FTG-Live-Evidence\`.
- **A diagnostics snapshot**, taken soon after the problem:
  ```
  python scripts/live/collect_diagnostics.py "a few words about it"
  ```
  This copies the add-in's log (redacted again), the saved repositories (no
  tokens) and the versions into a new folder under
  `%USERPROFILE%\FTG-Live-Evidence\`. Nothing is uploaded. You can also skip
  this: the assistant can read the log on this computer
  (`%USERPROFILE%\.PushToGitHub_AddIn_Data\PushToGitHub.log`) when you report
  the problem.
- What you were doing just before, if it isn't obvious.

Don't worry about severity, IDs, wording or reproduction steps.

## What the assistant does

For each report:

1. **Records it** in [`../acceptance/defects.csv`](../acceptance/defects.csv)
   as `DEF-nnn`, with your description, the evidence (file names only), the
   candidate and the environment. The [register](../DEFECT_REGISTER.md) is
   generated from it.
2. **Reproduces it** where possible, against the simulated Fusion and
   synthetic repositories, and writes down the steps. If it needs real Fusion,
   it asks you for one specific check, at most.
3. **Classifies it:**
   - severity (Critical, Major, Minor, Cosmetic);
   - release impact (Blocker, Fix before 1.0, After 1.0, None);
   - the affected requirements, risks and acceptance criteria.

   The definitions are at the end of the [register](../DEFECT_REGISTER.md).
   A Critical defect is raised with you straight away, as is anything that
   needs your decision.
4. **Fixes it** in a focused commit with a regression test that fails
   without the fix. It goes through a pull request, CI and review, and into
   the next candidate. Enhancement requests are recorded as *Deferred*
   (feature freeze) and are not implemented.
5. **Tells you what to retest** in the new candidate, and records the
   result. A defect is only *Verified* after it has been retested in real
   Fusion.

`python scripts/acceptance.py check` enforces the register's rules. For
example, a *Fixed* defect needs a fix, a regression test and a version; a
*Verified* one needs a retest; and every criterion marked *Fail* names a
defect that exists.

## Privacy

- Evidence stays on this computer, in `%USERPROFILE%\FTG-Live-Evidence\`,
  outside the repository. The register cites file names and short, redacted
  excerpts. Screenshots are committed only if you ask.
- Test with the synthetic designs and the disposable `ftg-live-…`
  repositories ([fixtures](README.md)), not production designs or
  repositories.
- If a screenshot or log ever shows a token, say so. The token is revoked,
  and the evidence is deleted, not recorded.
