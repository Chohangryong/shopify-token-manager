from datetime import datetime, timedelta

import requests
import urllib3


def request_token(shop: str, client_id: str, client_secret: str, verify_ssl: bool = True) -> dict:
    if not verify_ssl:
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    url = f"https://{shop}.myshopify.com/admin/oauth/access_token"
    data = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
    }

    resp = requests.post(url, data=data, timeout=30, verify=verify_ssl)

    if resp.status_code == 403:
        body = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
        if "shop_not_permitted" in resp.text:
            raise PermissionError("앱과 스토어가 같은 조직에 속해야 합니다")
        raise PermissionError(body.get("error_description", resp.text))

    if resp.status_code == 401:
        raise ValueError("인증 정보가 올바르지 않습니다 (client_id 또는 client_secret 확인)")

    resp.raise_for_status()

    result = resp.json()
    expires_in = result.get("expires_in", 86399)
    result["expires_at"] = (datetime.now() + timedelta(seconds=expires_in)).isoformat()
    return result
