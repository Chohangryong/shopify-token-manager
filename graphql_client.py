import requests
import urllib3

SCOPES_QUERY = """
{
  currentAppInstallation {
    accessScopes {
      handle
      description
    }
  }
}
"""

SHOP_QUERY = """
{
  shop {
    name
  }
}
"""


def _graphql_request(shop: str, api_version: str, access_token: str, query: str, verify_ssl: bool = True) -> dict:
    if not verify_ssl:
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    url = f"https://{shop}.myshopify.com/admin/api/{api_version}/graphql.json"
    headers = {
        "X-Shopify-Access-Token": access_token,
        "Content-Type": "application/json",
    }

    resp = requests.post(url, json={"query": query}, headers=headers, timeout=30, verify=verify_ssl)

    if resp.status_code == 401:
        raise ValueError("토큰이 만료되었거나 유효하지 않습니다")

    resp.raise_for_status()

    body = resp.json()
    if "errors" in body:
        raise RuntimeError(body["errors"][0].get("message", str(body["errors"])))

    return body.get("data", {})


def query_scopes(shop: str, api_version: str, access_token: str, verify_ssl: bool = True) -> list[dict]:
    data = _graphql_request(shop, api_version, access_token, SCOPES_QUERY, verify_ssl)
    installation = data.get("currentAppInstallation", {})
    return installation.get("accessScopes", [])


def test_token(shop: str, api_version: str, access_token: str, verify_ssl: bool = True) -> str:
    data = _graphql_request(shop, api_version, access_token, SHOP_QUERY, verify_ssl)
    return data.get("shop", {}).get("name", "")
