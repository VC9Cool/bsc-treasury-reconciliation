"""Verify the Q129 report with Python 3.10+ and two public, read-only sources."""
import json
import re
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen

ASSET = "0x90c8889f428F9Ebb77BB8f15CAD3a50a9aC680df"
TREASURY = "0x7C34E9e21eE28A49Ff0b84B61774119E6633359f"
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
START, END = 1796360400, 1796446800
FIRST, LAST = 137321224, 137511245


def rpc(method, params):
    query = json.dumps(dict(jsonrpc="2.0", id=1, method=method, params=params)).encode()
    req = Request("https://bsc-dataseed.bnbchain.org", query, {"Content-Type": "application/json"})
    with urlopen(req, timeout=20) as response:
        return json.load(response)["result"]


def timestamp(n):
    return int(rpc("eth_getBlockByNumber", [hex(n), False])["timestamp"], 16)


def check(ok, label):
    if not ok:
        raise ValueError(label)


def main():
    text = Path(__file__).with_name("treasury-20261204-q129.txt").read_text(encoding="ascii")
    rows = [dict(item.split("=") for item in line.split())
            for line in text.splitlines() if line.startswith("tx=")]
    check(len(rows) == 8 and [r["ledger"] for r in rows] == [f"B{n}" for n in range(1548, 1556)], "ledger")
    ledger = "\n".join(f"{r['ledger']} {r['to']} {r['amount']}" for r in rows)
    check(sha256(ledger.encode("ascii")).hexdigest() ==
          "9ed78f2dba8a4704407c5635d37a2a8d552702c0a3ea2b856c19eb314677f2c8", "reference ledger")
    check(int(rpc("eth_chainId", []), 16) == 56, "chain")
    check(timestamp(FIRST - 1) < START <= timestamp(FIRST), "start")
    check(timestamp(LAST) < END <= timestamp(LAST + 1), "end")

    url = (f"https://api.binplorer.com/getAddressHistory/{TREASURY}"
           f"?apiKey=freekey&limit=50&token={ASSET}&timestamp={END}")
    with urlopen(url, timeout=20) as response:
        history = json.load(response)["operations"]
    check(min(r["timestamp"] for r in history) < START, "short history")
    outgoing = [op["transactionHash"].lower() for op in history
                if START <= op["timestamp"] < END and op.get("type") == "transfer"
                and op["from"].lower() == TREASURY.lower()
                and op["tokenInfo"]["address"].lower() == ASSET.lower()]
    check(sorted(outgoing) == sorted(r["tx"] for r in rows), "transaction list")

    for r in rows:
        h = r["tx"]
        check(re.fullmatch(r"0x[0-9a-f]{64}", h), "transaction hash")
        receipt = rpc("eth_getTransactionReceipt", [h])
        check(receipt["transactionHash"].lower() == h and receipt["status"] == "0x1", h)
        check(FIRST <= int(receipt["blockNumber"], 16) == int(r["block"]) <= LAST, h)
        events = [log for log in receipt["logs"] if log["address"].lower() == ASSET.lower()
                  and log["topics"][:2] == [TRANSFER, "0x" + TREASURY[2:].lower().zfill(64)]]
        check(len(events) == 1 and not events[0].get("removed"), h)
        check(events[0]["topics"][2] == "0x" + r["to"][2:].zfill(64), h)
        check(int(events[0]["data"], 16) == int(r["amount"]) * 10**18, h)
        print(r["ledger"], r["block"], r["amount"], "OK")
    total = sum(int(r["amount"]) for r in rows)
    proof = (f"Q129_PROOF date=2026-12-04 first_block={FIRST} last_block={LAST} "
             f"count={len(rows)} total={total} uncovered_tx={rows[4]['tx']}")
    check(total == 160000 and text.splitlines().count(proof) == 1, "summary")
    print("Verified", len(rows), "events totaling", total, "FLAPJAX")


if __name__ == "__main__":
    main()
