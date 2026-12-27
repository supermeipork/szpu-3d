"""Create only the requested Pages project, bind an unused hostname and report validation."""

import os, requests, sys

account = os.environ["CLOUDFLARE_ACCOUNT_ID"]
project = "szpus"
domain = "zhongmengdong.tech"
host = project + "." + domain
api = f"accounts/{account}/pages/projects"


def call(url, body=None, missing=False):
    r = requests.request(
        "GET" if body == None else "POST",
        "https://api.cloudflare.com/client/v4/" + url,
        headers={"Authorization": "Bearer " + os.environ["CLOUDFLARE_API_TOKEN"]},
        json=body,
        timeout=35,
    )
    if missing and r.status_code == 404:
        return None
    if not r.ok:
        sys.exit((r.status_code, r.json()["errors"]))
    return r.json()["result"]


z = call("zones?name=" + domain)[0]
dns = f"zones/{z['id']}/dns_records"
records = call(dns + "?name=" + host)
print(host, z["status"], [(i["type"], i["content"], i["proxied"]) for i in records])
p = call(api + "/" + project, missing=True)
cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
if not p and cmd == "create" and not records:
    p = call(api, {"name": project, "production_branch": "main"})
if not p:
    sys.exit("no project")
print(p["name"], p["subdomain"], p["domains"], p["production_branch"])
links = api + "/" + project + "/domains"
if cmd == "bind":
    if any(r["type"] != "CNAME" or r["content"] != p["subdomain"] for r in records):
        sys.exit("existing DNS records, no changes made")
    if host not in p["domains"]:
        print(call(links, {"name": host})["status"])
    if not records:
        print(
            call(dns, {"type": "CNAME", "name": host, "content": p["subdomain"], "proxied": True, "ttl": 1})[
                "name"
            ]
        )
for item in call(links):
    print(item["name"], item["status"], item.get("validation_data", {}).get("status"))
