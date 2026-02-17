"""Chained Azure credential for seamless local dev and cloud deployment."""

import os

from azure.identity import AzureCliCredential, ChainedTokenCredential, ManagedIdentityCredential


def get_credential() -> ChainedTokenCredential:
    """Return a chained credential that tries Managed Identity first, then Azure CLI.

    In Azure Container App: ManagedIdentityCredential succeeds immediately.
    In local dev: falls through to AzureCliCredential (requires `az login`).
    """
    managed_identity_args = {}
    client_id = os.environ.get("AZURE_CLIENT_ID")
    if client_id:
        # User-Assigned Managed Identity — requires explicit client_id
        managed_identity_args["client_id"] = client_id

    return ChainedTokenCredential(
        ManagedIdentityCredential(**managed_identity_args),
        AzureCliCredential(),
    )
