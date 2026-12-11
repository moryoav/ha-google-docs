"""Test OAuth setup and reauthentication through the actual HA config flow."""

from typing import Any
from unittest.mock import MagicMock
from urllib.parse import parse_qs, urlparse

from aiohttp.test_utils import TestClient
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker
from pytest_homeassistant_custom_component.typing import ClientSessionGenerator

from custom_components.google_docs.application_credentials import (
    async_get_description_placeholders,
)
from custom_components.google_docs.const import DEFAULT_ACCESS, DOMAIN
from homeassistant import config_entries
from homeassistant.components.application_credentials import (
    ClientCredential,
    async_import_client_credential,
)
from homeassistant.const import EVENT_HOMEASSISTANT_FINAL_WRITE
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.setup import async_setup_component

from .common import DOCUMENT_ID, TOKEN_URI, http_error

pytestmark = pytest.mark.usefixtures("current_request_with_host", "mock_api")


async def finish_oauth(
    hass: HomeAssistant,
    client: TestClient,
    aioclient_mock: AiohttpClientMocker,
    result: dict[str, Any],
    scope: str | None = DEFAULT_ACCESS,
    refresh_token: str | None = "new-refresh-token",
) -> dict[str, Any]:
    """Complete the external OAuth callback with a fake Google token response."""
    state = parse_qs(urlparse(result["url"]).query)["state"][0]
    response = await client.get(
        "/auth/external/callback", params={"code": "test-code", "state": state}
    )
    assert response.status == 200
    token = {
        "access_token": "new-access-token",
        "expires_in": 3600,
        "scope": scope,
    }
    if refresh_token is not None:
        token["refresh_token"] = refresh_token
    aioclient_mock.post(TOKEN_URI, json=token)
    return await hass.config_entries.flow.async_configure(result["flow_id"])


@pytest.mark.usefixtures("setup_credentials")
async def test_full_flow(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    aioclient_mock: AiohttpClientMocker,
    mock_api: dict[str, MagicMock],
) -> None:
    """Authorization requests the Sheets scope and creates exactly one document."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.EXTERNAL_STEP
    query = parse_qs(urlparse(result["url"]).query)
    assert query["scope"] == [DEFAULT_ACCESS]
    assert query["access_type"] == ["offline"]
    assert query["prompt"] == ["consent"]
    result = await finish_oauth(
        hass, await hass_client_no_auth(), aioclient_mock, result
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Google Docs"
    assert result["result"].unique_id == DOCUMENT_ID
    assert result["result"].data["token"]["refresh_token"] == "new-refresh-token"
    assert result["description_placeholders"] == {
        "url": f"https://docs.google.com/document/d/{DOCUMENT_ID}/edit"
    }
    mock_api["create_document"].assert_called_once_with(
        "new-access-token", "Home Assistant"
    )
    assert len(hass.config_entries.async_entries(DOMAIN)) == 1


async def test_missing_credentials(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Setup succeeds after the missing application credentials are supplied."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "missing_credentials"

    assert await async_setup_component(hass, "application_credentials", {})
    await async_import_client_credential(
        hass, DOMAIN, ClientCredential("client-id", "client-secret"), DOMAIN
    )
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await finish_oauth(
        hass, await hass_client_no_auth(), aioclient_mock, result
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["result"].unique_id == DOCUMENT_ID


@pytest.mark.usefixtures("setup_credentials")
@pytest.mark.parametrize("error", [http_error(403), TimeoutError()])
async def test_create_failure(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    aioclient_mock: AiohttpClientMocker,
    mock_api: dict[str, MagicMock],
    error: Exception,
) -> None:
    """Creation failure leaves no entry and setup succeeds after recovery."""
    mock_api["create_document"].side_effect = error
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await finish_oauth(
        hass, await hass_client_no_auth(), aioclient_mock, result
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "create_document_failure"
    assert hass.config_entries.async_entries(DOMAIN) == []

    mock_api["create_document"].side_effect = None
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await finish_oauth(
        hass, await hass_client_no_auth(), aioclient_mock, result
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["result"].unique_id == DOCUMENT_ID
    assert len(hass.config_entries.async_entries(DOMAIN)) == 1


@pytest.mark.usefixtures("setup_credentials")
@pytest.mark.parametrize(
    ("scope", "refresh_token", "reason"),
    [
        ("", "new-refresh-token", "missing_scope"),
        (None, "new-refresh-token", "missing_scope"),
        (DEFAULT_ACCESS, None, "missing_refresh_token"),
    ],
)
async def test_missing_oauth_grant(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    aioclient_mock: AiohttpClientMocker,
    mock_api: dict[str, MagicMock],
    scope: str | None,
    refresh_token: str | None,
    reason: str,
) -> None:
    """Setup waits for file and offline access before creating a document."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await finish_oauth(
        hass,
        await hass_client_no_auth(),
        aioclient_mock,
        result,
        scope=scope,
        refresh_token=refresh_token,
    )
    assert result["reason"] == reason
    mock_api["create_document"].assert_not_called()

    aioclient_mock.clear_requests()
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await finish_oauth(
        hass, await hass_client_no_auth(), aioclient_mock, result
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["result"].unique_id == DOCUMENT_ID
    mock_api["create_document"].assert_called_once_with(
        "new-access-token", "Home Assistant"
    )


@pytest.mark.usefixtures("setup_credentials")
async def test_reauth_recovers_existing_entry(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    hass_client_no_auth: ClientSessionGenerator,
    hass_storage: dict[str, Any],
    aioclient_mock: AiohttpClientMocker,
    mock_api: dict[str, MagicMock],
) -> None:
    """An authentication failure can be repaired on the original entry."""
    await async_import_client_credential(
        hass,
        DOMAIN,
        ClientCredential("other-client-id", "other-client-secret"),
        "another-application",
    )
    config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        config_entry, title="Laundry log", options={"example": "keep"}
    )
    original_entry_id = config_entry.entry_id
    other_entry = MockConfigEntry(
        domain=DOMAIN, unique_id="second-document", data=dict(config_entry.data)
    )
    other_entry.add_to_hass(hass)
    document = mock_api["get_document"].return_value

    def get_document(
        access_token: str, document_id: str, include_content: bool = True
    ) -> dict[str, Any]:
        if access_token == "mock-access-token" and document_id == DOCUMENT_ID:
            raise http_error(401)
        return {**document, "documentId": document_id}

    mock_api["get_document"].side_effect = get_document
    assert not await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    [flow] = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert flow["context"]["source"] == config_entries.SOURCE_REAUTH
    assert flow["context"]["entry_id"] == config_entry.entry_id
    assert flow["step_id"] == "reauth_confirm"

    result = await hass.config_entries.flow.async_configure(flow["flow_id"], {})
    assert result["type"] is FlowResultType.EXTERNAL_STEP
    assert parse_qs(urlparse(result["url"]).query)["client_id"] == ["client-id"]
    result = await finish_oauth(
        hass, await hass_client_no_auth(), aioclient_mock, result
    )
    assert result["reason"] == "reauth_successful"
    await hass.async_block_till_done()
    assert hass.config_entries.async_get_entry(original_entry_id) is config_entry
    assert config_entry.state is config_entries.ConfigEntryState.LOADED
    assert hass.config_entries.async_entries(DOMAIN) == [config_entry, other_entry]
    assert config_entry.title == "Laundry log"
    assert config_entry.options == {"example": "keep"}
    assert config_entry.unique_id == DOCUMENT_ID
    assert config_entry.data["token"]["refresh_token"] == "new-refresh-token"
    assert other_entry.data["token"]["refresh_token"] == "mock-refresh-token"
    hass.bus.async_fire(EVENT_HOMEASSISTANT_FINAL_WRITE)
    await hass.async_block_till_done()
    saved_entries = {
        item["entry_id"]: item
        for item in hass_storage["core.config_entries"]["data"]["entries"]
    }
    saved = saved_entries[original_entry_id]
    assert saved["unique_id"] == DOCUMENT_ID
    assert saved["data"]["token"]["refresh_token"] == "new-refresh-token"
    assert saved_entries[other_entry.entry_id]["data"]["token"]["refresh_token"] == (
        "mock-refresh-token"
    )
    mock_api["get_document"].assert_called_with("new-access-token", DOCUMENT_ID, False)
    response = await hass.services.async_call(
        DOMAIN,
        "get_text",
        {"config_entry": original_entry_id},
        blocking=True,
        return_response=True,
    )
    assert response == {
        "document_id": DOCUMENT_ID,
        "title": "Home Assistant",
        "text": "Hello",
    }
    mock_api["get_document"].assert_called_with("new-access-token", DOCUMENT_ID)
    mock_api["create_document"].assert_not_called()


@pytest.mark.parametrize(
    ("scope", "refresh_token", "get_error", "reason"),
    [
        ("", "new-refresh-token", None, "missing_scope"),
        (DEFAULT_ACCESS, None, None, "missing_refresh_token"),
        (
            DEFAULT_ACCESS,
            "new-refresh-token",
            http_error(403),
            "reauth_document_failure",
        ),
        (
            DEFAULT_ACCESS,
            "new-refresh-token",
            TimeoutError(),
            "reauth_document_failure",
        ),
    ],
)
async def test_reauth_rejects_unusable_authorization(
    hass: HomeAssistant,
    setup_integration: MockConfigEntry,
    hass_client_no_auth: ClientSessionGenerator,
    aioclient_mock: AiohttpClientMocker,
    mock_api: dict[str, MagicMock],
    scope: str,
    refresh_token: str | None,
    get_error: Exception | None,
    reason: str,
) -> None:
    """A failed reauthentication keeps the original authorization and document."""
    original_data = setup_integration.data
    mock_api["get_document"].reset_mock()
    mock_api["get_document"].side_effect = get_error
    setup_integration.async_start_reauth(hass)
    await hass.async_block_till_done()
    [flow] = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    result = await hass.config_entries.flow.async_configure(flow["flow_id"], {})
    result = await finish_oauth(
        hass,
        await hass_client_no_auth(),
        aioclient_mock,
        result,
        scope=scope,
        refresh_token=refresh_token,
    )
    assert result["reason"] == reason
    assert hass.config_entries.async_entries(DOMAIN) == [setup_integration]
    assert setup_integration.data == original_data
    assert setup_integration.unique_id == DOCUMENT_ID
    assert setup_integration.state is config_entries.ConfigEntryState.LOADED
    mock_api["create_document"].assert_not_called()
    if get_error:
        mock_api["get_document"].assert_called_once_with(
            "new-access-token", DOCUMENT_ID, False
        )
    else:
        mock_api["get_document"].assert_not_called()


@pytest.mark.usefixtures("setup_credentials")
async def test_second_entry_uses_a_separate_document(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    hass_client_no_auth: ClientSessionGenerator,
    aioclient_mock: AiohttpClientMocker,
    mock_api: dict[str, MagicMock],
) -> None:
    """The same Google account can configure more than one document entry."""
    config_entry.add_to_hass(hass)
    mock_api["create_document"].return_value = {
        "documentId": "second-document",
        "title": "Home Assistant",
    }
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await finish_oauth(
        hass, await hass_client_no_auth(), aioclient_mock, result
    )
    assert result["result"].unique_id == "second-document"
    assert len(hass.config_entries.async_entries(DOMAIN)) == 2


@pytest.mark.usefixtures("setup_credentials")
async def test_duplicate_document_is_rejected(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    hass_client_no_auth: ClientSessionGenerator,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """A returned document ID cannot be configured twice."""
    config_entry.add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await finish_oauth(
        hass, await hass_client_no_auth(), aioclient_mock, result
    )
    assert result["reason"] == "already_configured"
    assert len(hass.config_entries.async_entries(DOMAIN)) == 1


async def test_credential_help(hass: HomeAssistant) -> None:
    """Setup help links to the correct API and OAuth credentials pages."""
    placeholders = await async_get_description_placeholders(hass)
    assert placeholders["docs_api_url"].endswith("/docs.googleapis.com")
    assert placeholders["oauth_creds_url"].endswith("/apis/credentials")
