# Career site monitoring starter

This package provides a conservative daily **site-reported job-count** collector for seven companies. It is not a full requisition-level scraper. No automated run has been deployed to your account.

## Setup
1. Review each career site's terms and robots.txt, and obtain approval for automated collection. A robots.txt allowance alone does not establish permission under site terms.
2. In `sites.json`, set `approved` to `true` **only** for a source approved for this purpose.
3. Run `python scrape_careers.py` on an internet-connected computer, or upload this folder's contents to a GitHub repository with `.github/workflows/daily.yml` at the same relative path. The GitHub workflow has a weekday UTC schedule and a manual trigger.
4. Download `career-site-snapshots.csv` from the GitHub Actions run artifact, then import it into Excel. A OneDrive upload is not automatically configured.
5. Inspect each source's status and count type before using the data. Blank means unavailable, not zero.

## Safeguards and limitations
- All sources start disabled. The script does not evade CAPTCHA, authentication, rate limits or robots.txt. If robots.txt cannot be fetched, it skips the site.
- The script reads one publicly accessible page per approved source and extracts a displayed total if recognized. Dynamic HTML, changed page layouts, and bot restrictions may cause a `Parser review required` or `Skipped` result.
- Siemens `999+` is a lower bound; GE Aerospace's page is a scoped search; neither should be compared as exact global totals.
- It does not infer new hires, fills, or layoffs. For distinct new/removed requisitions, an approved paginated feed with stable IDs is required.
- Do not store personal candidate information in the snapshot CSV.

## Workbook integration added
- `update_workbook.py` reads the collector CSV, excludes unapproved/unavailable rows, and writes `Talent_Intelligence_Latest.xlsx`.
- The GitHub workflow now produces both the CSV and the Excel workbook as downloadable run artifacts.
- Baseline and new observations remain distinct. Daily observations with the same company, date, and source URL are not duplicated.
- The Excel output is **not** automatically synced to OneDrive. This requires a separately authorized OneDrive/Power Automate connection.
- GitHub Actions does not run until the repository and workflow are deployed to your GitHub account. Sources also remain disabled pending permissions review.
