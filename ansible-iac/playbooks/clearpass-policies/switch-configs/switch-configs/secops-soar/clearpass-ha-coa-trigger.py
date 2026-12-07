#!/usr/bin/env python3
import os
import sys
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

PUBLISHER_API = os.getenv("CPPM_PUBLISHER_HOST", "https://10.10.50.5") + "/api"
CLIENT_ID = os.getenv("CPPM_CLIENT_ID", "soar_webhook")
CLIENT_SECRET = os.getenv("CPPM_SOAR_SECRET")


def get_publisher_token() -> str:
    resp = requests.post(
        f"{PUBLISHER_API}/oauth",
        json={
            "grant_type": "client_credentials",
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
        },
        verify=False,
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def quarantine_endpoint(mac_address: str, threat_reason: str) -> None:
    token = get_publisher_token()
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    endpoint_payload = {
        "mac_address": mac_address,
        "status": "Known",
        "attributes": {
            "Threat_Status": "Compromised",
            "Quarantine_Reason": threat_reason,
        },
    }
    ep_resp = requests.patch(
        f"{PUBLISHER_API}/endpoint/mac-address/{mac_address}",
        json=endpoint_payload,
        headers=headers,
        verify=False,
        timeout=10,
    )
    print(f"[+] Master Publisher updated Endpoint DB ({ep_resp.status_code})")

    coa_payload = {
        "mac_address": mac_address,
        "coa_profile": "Aruba-Bounce-Switch-Port",
    }
    coa_resp = requests.post(
        f"{PUBLISHER_API}/session-action/coa/mac/{mac_address}",
        json=coa_payload,
        headers=headers,
        verify=False,
        timeout=10,
    )
    print(f"[!] Cluster RADIUS CoA triggered for {mac_address} ({coa_resp.status_code})")


if __name__ == "__main__":
    target_mac = sys.argv[1] if len(sys.argv) > 1 else "00:50:56:9A:4B:12"
    reason = sys.argv[2] if len(sys.argv) > 2 else "SIEM Alert: Lateral Movement / Port Scan Detected"
    quarantine_endpoint(target_mac, reason)
