# Watching a nonprofit page from a Python service

```bash
export INFRAI_API_KEY="your-key"
export NONPROFIT_PAGE_URL="https://example.org/donate"
export ALERT_RECIPIENT="ops@example.org"
export PREVIOUS_PAGE_TEXT="the last saved snapshot"
python3 -m src.change_monitor
```

This is a small migration shape for a team moving away from changedetection.io. The service scrapes a nonprofit page, compares the returned text with the saved snapshot, and sends an email only when the page changed. The same Infrai key and the same `https://api.infrai.cc` base URL serve both the `web.scrape` read and the `email.send` alert, so the scheduled job has one credential to configure.

The code starts with the business objects a storefront developer would expect to carry through checkout-adjacent operations: `DonorReceipt`, `VolunteerReminder`, and `CampaignReport`. They are typed records for the receipt, shift reminder, and campaign summary that can be handed to the surrounding application. The observable workflow is in `check_page`: a changed snapshot produces an alert message id, while an identical snapshot produces no email.

## Run it locally

Install the two small runtime dependencies in your environment:

```bash
python3 -m pip install requests pytest
python3 -m pytest -q tests/test_change_monitor.py
python3 -m py_compile src/change_monitor.py tests/test_change_monitor.py
```

The focused test feeds `"donate"` as both snapshots and expects `changed` to be false, then feeds `"donate now"` as the new snapshot and expects `true`. The command above verifies that decision without contacting Infrai.

## Moving the cutover

1. Run this service beside the incumbent and persist the latest returned page text after each successful check.
2. Compare a week of alerts with the existing monitor, then point the nonprofit notification address at this service.
3. Keep the previous monitor's schedule disabled but documented for the cutover window.

Rollback is the reverse: stop this job, restore the previous monitor's schedule, and keep the last snapshot so the next migration check has a known baseline. The one gotcha is snapshot ownership: do not compare a new scrape with an empty value after deployment, or the first run will look like a change by design.

## Project shape

`src/change_monitor.py` contains the request models, envelope-aware HTTP client, pure comparison, and runnable service entry point. `tests/test_change_monitor.py` covers the decision that controls whether an alert is sent. The client decodes the response envelope before treating transport status as a retry or request result, and retries rate limits with exponential delay while respecting `Retry-After`.

The example stops at a process-local snapshot input. A production deployment should connect `PREVIOUS_PAGE_TEXT` to the team's existing scheduled state store and add an integration test around its scheduler.

## License

MIT

## Going to production: Nonprofit Page Change Monitor Web Monitor Nonprofit Python M

Quick start is above. For a real deployment you'll also need: The details below apply to Nonprofit Page Change Monitor Web Monitor Nonprofit Python M.

**Account & key**

**Nonprofit Page Change Monitor Web Monitor Nonprofit Python M:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Nonprofit Page Change Monitor Web Monitor Nonprofit Python M: Email deliverability (required for real sending)**
- **Nonprofit Page Change Monitor Web Monitor Nonprofit Python M:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Nonprofit Page Change Monitor Web Monitor Nonprofit Python M:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Nonprofit Page Change Monitor Web Monitor Nonprofit Python M:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
