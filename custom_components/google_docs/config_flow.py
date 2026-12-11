"""Config flow for Google Docs."""

from collections.abc import Mapping
import logging
from typing import Any, override

import gdocs_client

from homeassistant.config_entries import SOURCE_REAUTH, ConfigFlowResult
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_TOKEN
from homeassistant.helpers import config_entry_oauth2_flow

from .const import DEFAULT_ACCESS, DEFAULT_DOCUMENT_NAME, DEFAULT_NAME, DOMAIN


class OAuth2FlowHandler(
    config_entry_oauth2_flow.AbstractOAuth2FlowHandler, domain=DOMAIN
):
    """Handle Google Docs OAuth authorization."""

    DOMAIN = DOMAIN

    @property
    @override
    def logger(self) -> logging.Logger:
        """Return the integration logger."""
        return logging.getLogger(__name__)

    @property
    @override
    def extra_authorize_data(self) -> dict[str, Any]:
        """Request limited file access and a refresh token, as Google Sheets does."""
        return {
            "scope": DEFAULT_ACCESS,
            "access_type": "offline",
            "prompt": "consent",
        }

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Start reauthentication for an existing document entry."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm that the user wants to reconnect their Google account."""
        entry = self._get_reauth_entry()
        if user_input is None:
            return self.async_show_form(
                step_id="reauth_confirm",
                description_placeholders={"name": entry.title},
            )
        return await self.async_step_pick_implementation(
            {"implementation": entry.data["auth_implementation"]}
        )

    @override
    async def async_oauth_create_entry(self, data: dict[str, Any]) -> ConfigFlowResult:
        """Create a document or renew access to the existing one."""
        token = data[CONF_TOKEN]
        if DEFAULT_ACCESS not in (token.get("scope") or "").split():
            return self.async_abort(reason="missing_scope")
        if not token.get("refresh_token"):
            return self.async_abort(reason="missing_refresh_token")

        access_token = token[CONF_ACCESS_TOKEN]
        if self.source == SOURCE_REAUTH:
            entry = self._get_reauth_entry()
            assert entry.unique_id is not None
            try:
                await self.hass.async_add_executor_job(
                    gdocs_client.get_document, access_token, entry.unique_id, False
                )
            except gdocs_client.API_ERRORS:
                return self.async_abort(reason="reauth_document_failure")
            return self.async_update_reload_and_abort(entry, data_updates=data)

        try:
            document = await self.hass.async_add_executor_job(
                gdocs_client.create_document, access_token, DEFAULT_DOCUMENT_NAME
            )
        except gdocs_client.API_ERRORS:
            return self.async_abort(reason="create_document_failure")

        await self.async_set_unique_id(document["documentId"])
        self._abort_if_unique_id_configured()
        return self.async_create_entry(
            title=DEFAULT_NAME,
            data=data,
            description_placeholders={
                "url": f"https://docs.google.com/document/d/{document['documentId']}/edit"
            },
        )
