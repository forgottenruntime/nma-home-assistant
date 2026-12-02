# NMA Mobile Credentials — Home Assistant integration

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/forgottenruntime/nma-home-assistant/main/custom_components/nma/brand/dark_logo@2x.png">
    <img src="https://raw.githubusercontent.com/forgottenruntime/nma-home-assistant/main/custom_components/nma/brand/logo@2x.png" alt="NMA Mobile Credentials" width="440">
  </picture>
</p>

A HACS-installable Home Assistant custom component that wraps the
[NMA API](../nma-api) and exposes a Company, its People and its Credentials as
Home Assistant entities. Built primarily as a **test/debug harness** for the API.

> Sibling project to [`nma-api`](../nma-api) which contains the OpenAPI spec
> and the Python client this integration vendors.

---

## Features

- Single config entry per **Company ID**, configured fully through the UI.
- **One device** per company, all entities grouped under it.
- **Connectivity watchdog**: `binary_sensor.*_api_reachable` is on while the
  most recent poll succeeded; attributes expose base URL, polling interval,
  last fetch duration, and the last error as a short message (`last_error`,
  e.g. `[502] Bad Gateway` or `Host name not found (DNS)`). While the API is
  failing, `last_error_code` holds the HTTP status or `timeout` / `dns` /
  `tls` / `refused` / `connection`.
- **ACS WebSocket** binary sensor (`device_class: connectivity`) +
  `since` timestamp sensor + pending-message-count sensor, plus **outage
  tracking**: `*_acs_websocket_outages` / `*_api_outages` counters (survive
  restarts; HA statistics give outages-per-day) and `*_acs_websocket_offline_since`
  (live "offline for N minutes").
- Company info sensors: name, status, type, ACS (`ATWORK`/`AEOS`),
  UAP migration status, enabled platforms, max-people, max-credentials,
  use-app-key, DF name, TCI value, tenant ID.
- **People** sensors: total count, plus counts per `PersonStatus`,
  per `Platform`, per `UapMigrationStatus`, per **credential-count bucket**
  (0 / 1 / 2 / 3+ devices), and per **person type** (Employee / Contractor /
  Visitor — discovered dynamically from the data).
- **Credentials** sensors: total count, plus counts per `CredentialStatus`,
  per `Platform`, per `DeviceType`, per `UapMigrationStatus`, and per
  **person type**.
- Every breakdown count sensor also carries a **`members` attribute** listing
  who is in that bucket (people: name/email/id/devices; credentials:
  number/person/id/device_type/platform/device), capped at 50 — so you can see
  *which* people are blocked, and *what device* (iPhone, Apple Watch, …) they
  carry, not just how many.
- **One sensor per Person** and **one per Credential** (disabled by default
  in the entity registry — enable from the device page when you need them).
- Diagnostic sensors: last successful update timestamp, last update
  duration in seconds.
- Action `nma.refresh` to poll on demand.
- Redacted **diagnostics download** from the device page (emails, names,
  tenant ID and contact blocks are stripped).

## Install

Pick the option that matches your setup. The fastest way to **just try it** is
the Docker quickstart below — it spins up a throwaway HA you can wipe with one
command.

### Option A — Quickstart with Docker (recommended for testing)

You need Docker Desktop (or Docker Engine) installed.

```bash
cd ~/nma-home-assistant
docker compose up -d
# wait ~30 seconds for first boot, then
open http://localhost:8123
```

Onboard with any name/password (it's a throwaway instance). Then:

**Settings → Devices & services → Add integration → NMA Mobile Credentials**

The integration source is bind-mounted **read-only** from this repo, so to
pick up code changes:

```bash
docker compose restart
```

To wipe HA and the integration config completely:

```bash
docker compose down -v
```

> macOS note: the bundled `compose.yaml` uses `network_mode: host` so HA can
> reach `127.0.0.1:8765` (the mock server). On Docker Desktop for Mac, host
> networking is best-effort — if `http://localhost:8123` doesn't load, edit
> `compose.yaml` (comment out `network_mode: host`, uncomment the `ports:`
> block) and use `http://host.docker.internal:8765` as the Base URL when
> pointing at the local mock server.

### Option B — Install into an existing Home Assistant

If you already run HA somewhere, the bundled script copies the integration in:

```bash
# Replace the path with your actual HA config directory (contains configuration.yaml).
~/nma-home-assistant/scripts/install.sh ~/homeassistant

# HA OS / Supervised over Samba:
~/nma-home-assistant/scripts/install.sh /Volumes/config

# Linux box where HA Container's /config is bind-mounted:
~/nma-home-assistant/scripts/install.sh /var/lib/homeassistant
```

The script verifies the target looks like an HA config directory, then rsyncs
`custom_components/nma/` into `<config>/custom_components/nma/`. Restart HA
afterwards (Settings → System → Restart, or `ha core restart` on HA OS).

### Option C — Manual install (no script)

Copy the folder yourself:

```
custom_components/nma/   →   <ha-config>/custom_components/nma/
```

Restart Home Assistant.

### Option D — HACS (once this repo is on GitHub)

1. Push this repo to GitHub.
2. In HA: **HACS → Integrations → ⋮ → Custom repositories**.
3. Paste the repo URL, category **Integration**.
4. Install **NMA Mobile Credentials**, restart HA.

The bundled `hacs.json` and `info.md` already declare the metadata HACS needs.

### Option E — Install on a remote HA over SSH

For an HA box you reach over SSH (HA OS with the **SSH & Web Terminal** add-on,
HA Container on a Linux server, ...) use the bundled remote-install script:

```bash
# Defaults to remote /config.
~/nma-home-assistant/scripts/install-remote.sh root@homeassistant.local:22222

# Custom config dir, e.g. on a generic Linux box:
~/nma-home-assistant/scripts/install-remote.sh user@homeserver ~/homeassistant
```

The script SSHes in, checks `configuration.yaml` exists at the target, then
`rsync`s `custom_components/nma/` over (deleting stale files). It prints the
restart command to run afterwards.

> The `host:port` form (e.g. `root@homeassistant.local:22222`) is converted to
> `ssh -p 22222` automatically. The HA OS SSH add-on listens on `22222` by
> default.

### Option F — Tarball drop-in (works everywhere)

If you can't SSH or run scripts, build a tarball and drop it in via Samba,
Studio Code Server, the File editor add-on, or `scp`:

```bash
~/nma-home-assistant/scripts/make_release.sh
# -> dist/nma-0.1.0.tar.gz   (15 KB)
```

On the HA box, extract straight into `/config/custom_components/`:

```bash
tar -xzf nma-0.1.0.tar.gz -C /config/custom_components/
```

The tarball unpacks as a single `nma/` folder, so nothing else in
`custom_components/` is touched.

---

### Add the integration in the UI

After installing by any method above and restarting HA:

**Settings → Devices & services → Add integration → NMA Mobile Credentials**

You'll be asked for:

| Field          | Notes                                                                |
|----------------|----------------------------------------------------------------------|
| Base URL       | Real API: `https://…` from the API owner. Mock: see below. Without `http://` or `https://`, `https://` is added. |
| Access token   | Bearer token — sent as `Authorization: Bearer <token>`.              |
| Company ID     | UUID. The flow calls `GET /api/admin/companies/{id}` to validate.    |
| Verify TLS     | Leave **on** for production. Off only for self-signed dev endpoints. |
| Include personal information | Off by default. See [Personal information or health and counts](#personal-information-or-health-and-counts). |

The flow rejects invalid UUIDs, malformed URLs, and surfaces `401/403/404`
from the API as distinct errors.

## Personal information or health and counts

When you connect the API you choose what comes into Home Assistant:

| Choice | What you get | API calls per poll |
|---|---|---|
| **Include personal information** unticked (default) | Health and counts: company name/status/config, ACS WebSocket up/down, pending messages, up-since, offline-since, outage counters, API reachable, last update, plus people/credential totals and every breakdown count (status, platform, device, UAP, person type, credentials per person). No names, e-mail addresses or member lists. |
| **Include personal information** ticked | Everything above plus the `members` attribute on each count sensor (names, e-mail addresses, devices), per-person and per-credential entities, and company contacts (bill-to, privacy officer, sold-to, incident contact, address). |

Both choices make the same API calls, see [Rate limiting](#rate-limiting).
Untick `fetch_people` / `fetch_credentials` for company and WebSocket data only,
without counts.

You can change the choice later under **Configure**. Switching to health and
counts removes the per-person and per-credential entities from the entity
registry and drops the member lists. Their old states stay in the recorder
history until it is purged; run `recorder.purge_entities` on them first if that
history must go too.

Entries created before this option existed keep personal information on.

## Options

After adding the entry, click **Configure**:

| Option              | Default | Notes                                                |
|---------------------|---------|------------------------------------------------------|
| `scan_interval`     | 60      | Polling interval in seconds (min 15, max 86400).     |
| `page_size`         | 250     | Per-page size for `/people` and `/credentials` (max 250, the API's maximum). Entries still at an old maximum (50 or 100) move to 250 automatically. |
| `personal_data`     | false   | Include personal information. Off = health and counts only, see above. |
| `fetch_people`      | true    | Disable to skip the full `/people` pagination loop.  |
| `fetch_credentials` | true    | Same for `/credentials`.                             |

Disabling the two `fetch_*` toggles leaves you with just the Company and
WebSocket data, in one request per poll — useful on huge companies where you
only care about the connection-alive signals.

## Rate limiting

The API allows **60 requests/minute per token** and **120 requests/minute per
tenant** (one NMA host, shared with the tenant's other users), both as a
sliding window, with up to **250 items per page**. Every response carries
`RateLimit-Limit-token`, `RateLimit-Remaining-token`, `RateLimit-Reset-token`
and the same three `-tenant` headers. A big company still takes a while:
~9,250 people and ~7,000 credentials are 65 requests.

The integration splits the work so it never hogs the tenant's budget:

- **Health poll, every `scan_interval`:** one request for the company and ACS
  WebSocket status. Setup only waits for this one, so even a huge company
  starts in seconds (Home Assistant cancels a setup after 300 s).
- **People/credentials sync, in the background:** pages through `/people` and
  `/credentials` at 250 per page, at an average of **10 requests/minute per
  connection**: after a sync of N requests the next one waits `N × 6` seconds.
  A small company syncs on every poll; the big one above about every 6.5
  minutes. Count sensors show *unknown* until the first sync finishes.
  `binary_sensor.*_api_reachable` shows `lists_synced_at` and
  `lists_sync_duration_s`.
- **Bursts are capped at 50 requests/minute per token**, a little under the
  token limit, by one sliding-window limiter per token (kept across reloads).
  The big sync above takes about 1.3 minutes.
- **429:** that connection pauses for 60 seconds; connections to other hosts
  carry on. The health poll retries on the next poll; a failed sync keeps the
  last counts and retries after 5 minutes.
- **Reload or unload** stops a running sync at its next request, so two syncs
  never run at once.

The pacing numbers live in `const.py` (`RATE_LIMIT_MAX_REQUESTS`,
`RATE_LIMIT_BACKOFF_S`, `LIST_SYNC_REQUESTS_PER_MIN`). Untick `fetch_people` /
`fetch_credentials` on entries that only need health; that leaves more of the
shared budget for the others.

## Example dashboard

A ready-made Lovelace dashboard lives at
[`examples/lovelace-dashboard.yaml`](examples/lovelace-dashboard.yaml). It groups
the entities into **Company**, **Usage**, **Connectivity & health**, **Alerts**,
**Credentials**, **People**, **Individual credentials**, **Trends — recent**,
**Trends — long term** and **Diagnostics** sections, gives every tile a short
readable name, and uses dense section placement so the columns pack evenly.

Highlights:

- A **System status** header chip (green "all systems OK" or red "attention
  needed", listing the active problems) computed from connectivity + every
  problem counter — no HACS dependency, just a templated markdown card.
- **Usage gauges** for credentials and people (value vs limit, with green /
  amber / red bands) instead of a plain text total.
- An **Alerts** card listing the six example automations with their
  *last-triggered* time, so you can see at a glance which fired and when.
- A **Blocked / flagged** card that stays hidden until something is actually
  blocked, removed or migration-failed — then it appears and lists the affected
  people (name + email) and credentials (number + person), via a `conditional`
  card and the `members` attribute.
- An **Anonymise names** toggle that masks every first/last name on the
  dashboard to initials (e.g. *Gerald Kreditsch → G. K.*) and hides emails —
  handy when screen-sharing. Requires the `input_boolean.nma_anonymise` helper
  (see [`examples/helpers.yaml`](examples/helpers.yaml)).
- **Trends** split into recent history graphs and long-term statistics graphs,
  including a **People blocked / removed** trend (7-day history + 90-day stats)
  so you can see when access was revoked.
- A **Devices** card showing how many of each device type people carry (iPhone,
  Apple Watch, Android phone, Wear OS watch…) and who has a wearable. Labels are
  derived from the credential's `device_type` (PHONE/WEARABLE) + `platform`
  (APPLE/GOOGLE/UAP) — the API does not expose exact model names.

To use it: **Dashboard → Edit → ⋮ → Raw configuration editor**, paste it in, then
find-and-replace `red_bull_sandbox` with your own company slug (the slugified
device name) if it differs. The two gauges hard-code `max: 300` — set each to
your own `max_credentials` / `max_people`. The Alerts card assumes the example
automations are loaded (entity IDs are their slugified aliases).

### Anonymise toggle setup

The **Anonymise names** button needs a one-time helper. Either add
[`examples/helpers.yaml`](examples/helpers.yaml) to your `configuration.yaml` and
restart, or create it in the UI: **Settings → Devices & Services → Helpers →
Create Helper → Toggle**, named so the entity becomes `input_boolean.nma_anonymise`.
When on, names render as initials and emails are hidden everywhere on the
dashboard; the underlying sensors and their `members` attribute are unchanged.

The button card is:

```yaml
- type: button
  entity: input_boolean.nma_anonymise
  name: Anonymise names
  icon: mdi:incognito
  show_state: true
  tap_action:
    action: toggle
```

**Button not toggling? Two common reasons:**

1. **You're in the dashboard editor.** In edit/preview mode, clicking the button
   opens its config instead of toggling. Save and exit edit mode, then click it
   on the live dashboard.
2. **The helper doesn't exist yet.** Without `input_boolean.nma_anonymise` the
   button has nothing to toggle. Create it (above).

To verify it works: open **Developer Tools → States**, filter
`input_boolean.nma_anonymise`, then click the button on the live dashboard and
watch the state flip `off ⇄ on`. You can also toggle it from
**Settings → Devices & Services → Helpers → NMA anonymise names**.

## Example automations / alerts

Many breakdown sensors normally read `0` — they become useful as **alerts** when
something goes wrong. [`examples/automations.yaml`](examples/automations.yaml)
ships six ready-to-use automations:

| Alert | Triggers when |
|-------|---------------|
| Credentials blocked | any credential is blocked by platform / ACS / person |
| UAP migration failed | a credential or person is in `MIGRATION_FAILED` |
| People blocked or removed | a person is blocked or removed by ACS |
| ACS WebSocket down | the WebSocket stays down for 5 minutes |
| API unreachable | polling fails for 10 minutes (includes last error) |
| ACS message backlog | pending messages stay above 50 for 10 minutes |

Each raises a **persistent notification** and also pushes to a phone via
`notify.mobile_app_bart_iphone15`. To target a different device, replace that
service name throughout the file; to drop phone push, delete the second
`notify.*` action in each automation. Paste them into **Settings → Automations &
scenes → ⋮ → Edit in YAML**, or append to your `automations.yaml`. Replace the
`red_bull_sandbox` slug as needed.

The example dashboard's **Trends** section also includes two `statistics-graph`
cards (totals over 90 days, ACS backlog over 30 days). These use Home
Assistant's **long-term statistics** — they survive recorder purges, so you keep
months of min/mean/max history at low storage cost.

## Test against the mock server

The companion repo ships [`examples/demo_mock.py`](../nma-api/examples/demo_mock.py),
an in-process mock server. The snippet below pins it to port `8765` on **all**
interfaces (`0.0.0.0`) so Home Assistant can reach it regardless of where HA
is running:

```bash
cd ~/nma-api
.venv/bin/python - <<'PY'
from http.server import HTTPServer
from examples.demo_mock import _Handler
HTTPServer(("0.0.0.0", 8765), _Handler).serve_forever()
PY
```

You should see `-> server received GET /api/admin/companies/...` lines whenever
HA polls.

In Home Assistant, add the integration with **one** of these Base URLs,
depending on where HA itself runs:

| HA runs on …                          | Base URL                                            |
|---------------------------------------|-----------------------------------------------------|
| The same Mac, native (HA OS in a VM)  | `http://<your-mac-LAN-IP>:8765` (e.g. `http://192.168.1.42:8765`) |
| The same Mac, in Docker               | `http://host.docker.internal:8765`                  |
| A separate device (Pi, NUC, …)        | `http://<your-mac-LAN-IP>:8765`                     |
| The same Python venv as the mock      | `http://127.0.0.1:8765`                             |

Find your Mac's LAN IP with `ipconfig getifaddr en0` (Wi-Fi) or `en1`
(Ethernet/Thunderbolt).

Other config-flow values for the mock:

- **Token:** anything (the mock ignores it).
- **Company ID:** `11111111-1111-1111-1111-111111111111` (hard-coded in the mock).
- **Verify TLS:** off.

All ~40 sensors should appear under the `Acme` device, with
`binary_sensor.acme_api_reachable` and `binary_sensor.acme_acs_websocket`
both `on`.

## Test against the real backend

The `nma-api` repo's [`openapi.yaml`](../nma-api/openapi.yaml) still ships
**placeholder server URLs** (`https://dev.api.example.com`,
`https://api.example.com`). Replace those with the real environment URL when
the API owner gives it to you, then in the HA config flow use:

- **Base URL:** the real `https://…` URL, no trailing slash.
- **Token:** a valid Bearer access token.
- **Company ID:** an existing company UUID at that endpoint.
- **Verify TLS:** leave **on** unless you're pointing at a self-signed staging
  endpoint.

The flow calls `GET /api/admin/companies/{id}` to validate before saving and
maps `401/403` → *invalid auth* and `404` → *company not found*.

## Service: `nma.refresh`

```yaml
service: nma.refresh
# Optionally restrict to one entry; otherwise refreshes all NMA entries
data:
  entry_id: "01HZ1234567890ABCDEF"
```

## Architecture

```
┌─────────────────────────┐
│ Home Assistant entity   │  sensor.* / binary_sensor.*
│   (CoordinatorEntity)   │
└─────────┬───────────────┘
          │ reads
┌─────────▼───────────────┐
│ NmaCoordinator          │  DataUpdateCoordinator
│  (scan_interval, ...)   │
└─────────┬───────────────┘
          │ await hass.async_add_executor_job(api.fetch_all)
┌─────────▼───────────────┐
│ NmaApi (sync)           │  thin wrapper, paginates /people + /credentials
└─────────┬───────────────┘
          │ requests.Session (Bearer token)
┌─────────▼───────────────┐
│ NMA API                 │
└─────────────────────────┘
```

## Caveats

- Requires **Home Assistant 2024.12+** (options flow uses the built-in
  `config_entry`). The vendored `nma_api` package requires **Pydantic v2.5+**,
  which those versions ship.
- The integration runs the sync `requests`-based client in HA's thread
  executor. Large companies are handled by the background sync, see
  [Rate limiting](#rate-limiting).
- Per-Person/Per-Credential entities are *disabled by default* — they're
  intended for spot-checking the API, not as a production telemetry firehose.

## Troubleshooting

### `server_unavailable` / 502 / 503 / 504 when adding the integration

A `502 Bad Gateway` (or 503/504) means you **did** reach a server — a reverse
proxy / load balancer answered — but it could not reach the NMA API backend
behind it. This is a **server-side** condition; the integration cannot turn it
into a success. Diagnose from a shell (or the HA terminal add-on):

```bash
# Replace with the exact Base URL + a real company UUID you used.
curl -i -H "Authorization: Bearer <token>" \
  https://<your-base-url>/api/admin/companies/<company-uuid>
```

- **Still 502/503/504** → the backend is down, restarting, or the proxy is
  mis-routing. Wait and retry, or check with whoever runs the API. Confirm the
  Base URL points at the API host, not a generic web frontend.
- **200 + JSON** → the API is fine now; re-add the integration (it auto-retries
  on the next poll anyway).
- **401/403** → token problem. **404** → wrong company ID or path.

Since v0.1.3 the integration logs a concise `[502] Bad Gateway` instead of the
full HTML error page.

## Branding / logo

This integration ships its own brand images in
[`custom_components/nma/brand/`](custom_components/nma/brand) (`icon`, `logo`,
`dark_logo`, plus `@2x` variants). On **Home Assistant 2026.3+** these are
served by the local brands proxy at `/api/brands/integration/nma/icon.png`, so
the logo shows on the **Integrations page and device cards** — no
`home-assistant/brands` PR needed (that repo no longer accepts custom-integration
submissions).

> Note: the old **HACS** store shows a grey "icon not available" placeholder
> for this integration. HACS never adopted the local brands proxy
> ([hacs/integration#5171](https://github.com/hacs/integration/issues/5171)).
> HACS ships inside Home Assistant as the **Marketplace** integration from
> **2026.11**, and Marketplace shows local brand icons, so the logo appears
> there after upgrading. Nothing to change in this integration.

To regenerate the artwork:

```bash
python3 scripts/make_brand.py
```

## API feature requests & client-dashboard feasibility

Some things a monitoring dashboard would like to show aren't available from the
NMA API yet (exact device models / OS version / serial, status-change
timestamps, a summary endpoint, health metrics, webhooks, …). Two documents
capture this:

- [`docs/api-feature-requests.md`](docs/api-feature-requests.md) — a prioritised
  list of API gaps with suggested schemas, ready to forward to the supplier.
- [`docs/client-dashboard-feasibility.md`](docs/client-dashboard-feasibility.md)
  — maps a client's requested dashboard (health, alerts, charts, filters,
  30-second refresh, roles, KPI API) onto what HA can do today (✅ / 🟡 / ❌) and
  which API gap blocks each missing piece.

## License

[MIT](LICENSE) © Bart Vervueren.
