"""Constants for the NMA Mobile Credentials integration."""
from __future__ import annotations

from datetime import timedelta

DOMAIN = "nma"

CONF_BASE_URL = "base_url"
CONF_TOKEN = "token"
CONF_COMPANY_ID = "company_id"
CONF_PAGE_SIZE = "page_size"
CONF_VERIFY_SSL = "verify_ssl"

# Options
OPT_SCAN_INTERVAL = "scan_interval"
OPT_PAGE_SIZE = "page_size"
OPT_FETCH_PEOPLE = "fetch_people"
OPT_FETCH_CREDENTIALS = "fetch_credentials"
# Personal information on/off. Off = health and counts only: no names,
# e-mail addresses, member lists, per-person/per-credential entities or
# company contacts.
OPT_PERSONAL_DATA = "personal_data"

DEFAULT_SCAN_INTERVAL = 60  # seconds
DEFAULT_PAGE_SIZE = 250  # API maximum
DEFAULT_TIMEOUT = 30.0
DEFAULT_FETCH_PEOPLE = True
DEFAULT_FETCH_CREDENTIALS = True
# Entries created before this option existed keep their personal data.
# New entries get the choice in the config flow (unticked by default).
DEFAULT_PERSONAL_DATA = True

MIN_SCAN_INTERVAL = timedelta(seconds=15)

# Server-side rate limits (sliding window, since 2026-12): 60 requests/minute
# per token and 120 requests/minute per tenant (one NMA host), shared with the
# tenant's other users. Each token gets its own limiter that bursts a little
# under the token limit.
RATE_LIMIT_MAX_REQUESTS = 50
RATE_LIMIT_PERIOD_S = 60.0
RATE_LIMIT_BACKOFF_S = 60  # the token's connection pauses this long after a 429
MAX_PAGE_SIZE = 250
# Average request budget for one connection's people/credentials sync. A sync
# of N requests waits N * 60 / budget seconds before the next one: ~9,250
# people + ~7,000 credentials = 65 requests, so about every 6.5 min.
LIST_SYNC_REQUESTS_PER_MIN = 10
LIST_SYNC_RETRY_S = 300  # after a failed sync (e.g. 429 from the shared limit)

PLATFORMS = ["sensor", "binary_sensor"]

SERVICE_REFRESH = "refresh"
ATTR_ENTRY_ID = "entry_id"

MANUFACTURER = "NMA"
MODEL = "Mobile Credentials API"
