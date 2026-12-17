import json
from pathlib import Path

import httpx


def scenarios():
    for path in sorted(Path(__file__).parent.glob("examples/*.json")):
        yield json.loads(path.read_text(encoding="utf8"))


def run(client, case):
    def post(url, data):
        response = client.post(url, json=data)
        response.raise_for_status()
        return response.json()

    product = post("/products", case["product"])
    recipe = post(f"/products/{product['id']}/recipes", case["recipe"])
    url = f"/recipes/{recipe['id']}/simulations"
    fixture = case["fixture"]
    return [
        post(url, fixture),
        post(url, {**fixture, "detections": fixture["detections"][1:]}),
    ]


if __name__ == "__main__":
    with httpx.Client(base_url="http://127.0.0.1:8000") as client:
        for case in scenarios():
            for row in run(client, case):
                print(case["product"]["name"], row["id"], row["report"]["decision"])
