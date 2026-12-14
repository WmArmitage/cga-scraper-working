# CGA calendar scraper

Scrapes Connecticut General Assembly events for the next 14 days into `cga.ics`.
Event times use `America/New_York`, including the date used to begin scraping.

## Run on GitHub instead of a DigitalOcean droplet

The included workflow runs the Python scraper weekly and publishes the feed on
GitHub Pages. Pages replaces the droplet's web server; Actions replaces its cron
job. Google Calendar can subscribe to the public feed, with ChronicleBot
continuing to use the calendar you configure in Discord.

1. Push these files to this repository's `main` branch.
2. Open **Settings → Pages → Build and deployment → Source** and select
   **GitHub Actions**.
3. Open **Actions → Update CGA calendar → Run workflow**, select `main`, and wait
   for both the build and deployment to succeed.
4. With the default GitHub Pages domain, the feed URL will be:
   `https://wmarmitage.github.io/cga-scraper-working/cga.ics`.
   If a custom domain is configured, use the deployment's site URL plus `cga.ics`.
5. In Google Calendar on the web, use **Other calendars → + → From URL** to
   subscribe to that feed. A file import is a one-time copy and will not stay in
   sync. If adding the URL creates a new calendar, update ChronicleBot to use it.
6. Confirm the feed, Google Calendar events, and ChronicleBot connection before
   retiring the droplet. Stop its scraper job once the replacement is verified.

No Google or Discord credentials are needed by this workflow: it publishes a
public ICS feed, as the droplet did. It does not write through the Google Calendar
API or configure ChronicleBot. No generated calendar commits are required.

The schedule is `17 11 * * 1` (Mondays at 11:17 UTC, or 6:17 a.m. EST / 7:17 a.m.
EDT). You can also run
the workflow manually. GitHub may delay scheduled runs, and public repositories'
scheduled workflows are disabled after 60 days without repository activity;
check the Actions tab periodically and re-enable the workflow if needed.
See [GitHub's schedule documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).
Google's polling and the bot's sync cadence can add further delay after each
weekly scrape. Changes posted by CGA between runs appear after the next scrape.

The workflow deploys only after a successful scrape. HTTP errors, failed days,
and a run with zero events fail the job and leave the previous Pages deployment
in place. This deliberately also rejects a genuinely empty 14-day period, so
check failed runs during quiet periods; the previous feed can become stale.

GitHub Pages is available for public repositories on GitHub Free. Private
repositories require an eligible paid plan; the calendar feed still needs to be
publicly reachable for URL subscriptions.
See [GitHub Pages workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
and [Google Calendar URL subscriptions](https://support.google.com/calendar/answer/37100).

## Run locally

Use Python 3.12 or newer:

```sh
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python cga_scraper.py
```

`run_scraper.sh` is the original droplet launcher and is not used by Actions.
