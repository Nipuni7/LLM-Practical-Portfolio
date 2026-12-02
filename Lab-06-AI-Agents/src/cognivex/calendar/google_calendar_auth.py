
"""Google Calendar OAuth authentication for Cognivex AI.

PUSL3205 - Lab 06 - Part D

Provides secure OAuth 2.0 authentication for a local
desktop application using the Google Calendar API.

OAuth credentials and tokens are stored in a
Git-ignored private directory.
"""

from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[3]

PRIVATE_DIR = PROJECT_ROOT / "config" / "private"

CREDENTIALS_PATH = PRIVATE_DIR / "credentials.json"
TOKEN_PATH = PRIVATE_DIR / "token.json"

SCOPES = [
    "https://www.googleapis.com/auth/calendar.events"
]


# ---------------------------------------------------------
# OAuth Authentication
# ---------------------------------------------------------

def get_calendar_service():
    """Authenticate and return a Google Calendar API service."""

    if not CREDENTIALS_PATH.is_file():
        raise FileNotFoundError(
            "Google OAuth credentials file was not found: "
            f"{CREDENTIALS_PATH}"
        )

    credentials = None

    # Load previously authorized credentials.
    if TOKEN_PATH.is_file():
        try:
            credentials = Credentials.from_authorized_user_file(
                str(TOKEN_PATH),
                SCOPES,
            )

        except (ValueError, OSError) as error:
            raise RuntimeError(
                "The saved OAuth token could not be loaded. "
                "Check the private token file."
            ) from error

    # Authenticate when no valid token is available.
    if not credentials or not credentials.valid:

        # Refresh an expired access token if possible.
        if (
            credentials
            and credentials.expired
            and credentials.refresh_token
        ):
            credentials.refresh(Request())

        else:
            # Open the Google OAuth consent flow.
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH),
                SCOPES,
            )

            credentials = flow.run_local_server(
                host="localhost",
                port=0,
                open_browser=True,
                authorization_prompt_message=(
                    "Open this URL to authorize Cognivex AI: {url}"
                ),
                success_message=(
                    "Cognivex AI authentication completed. "
                    "You may close this browser window."
                ),
            )

        # Store authorized tokens privately.
        PRIVATE_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

        TOKEN_PATH.write_text(
            credentials.to_json(),
            encoding="utf-8",
        )

    # Create the authenticated Google Calendar service.
    service = build(
        "calendar",
        "v3",
        credentials=credentials,
        cache_discovery=False,
    )

    return service
