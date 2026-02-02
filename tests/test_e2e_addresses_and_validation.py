import pytest


@pytest.mark.asyncio
async def test_crud_addresses(client):
    # CREATE
    payload = {
        "name": "John Doe",
        "address_line1": "3800 N Lamar Blvd",
        "city_locality": "Austin",
        "state_province": "TX",
        "postal_code": "78756",
        "country_code": "US",
    }
    r = await client.post("/api/v1/addresses", json=payload)
    assert r.status_code == 201, r.text
    created = r.json()
    assert "id" in created
    addr_id = created["id"]
    assert created["name"] == payload["name"]

    # READ
    r = await client.get(f"/api/v1/addresses/{addr_id}")
    assert r.status_code == 200, r.text
    got = r.json()
    assert got["id"] == addr_id
    assert got["postal_code"] == "78756"

    # LIST
    r = await client.get("/api/v1/addresses")
    assert r.status_code == 200, r.text
    items = r.json()
    assert isinstance(items, list)
    assert len(items) == 1

    # UPDATE
    upd = {**payload, "name": "John Updated"}
    r = await client.put(f"/api/v1/addresses/{addr_id}", json=upd)
    assert r.status_code in (200, 204), r.text

    r = await client.get(f"/api/v1/addresses/{addr_id}")
    assert r.status_code == 200, r.text
    assert r.json()["name"] == "John Updated"

    # DELETE
    r = await client.delete(f"/api/v1/addresses/{addr_id}")
    assert r.status_code in (200, 204), r.text

    r = await client.get(f"/api/v1/addresses/{addr_id}")
    assert r.status_code == 404, r.text


@pytest.mark.asyncio
async def test_shipengine_validate_contract_and_persist(client):
    """
    ShipEngine-like endpoint:
      POST /addresses/validate accepts array of addresses.
    We assert:
      - response is array (same length)
      - contains per-item status/validation field(s)
      - validation result is stored and retrievable via GET /address-validations
    """
    payload = [
        {
            "name": "John Doe",
            "address_line1": "3800 N Lamar Blvd",
            "city_locality": "Austin",
            "state_province": "TX",
            "postal_code": "78756",
            "country_code": "US",
        },
        {
            "name": "Bad Address",
            "address_line1": "",
            "city_locality": "Austin",
            "state_province": "TX",
            "postal_code": "78756",
            "country_code": "US",
        },
    ]

    r = await client.post("/api/v1/shipengine/addresses/validate", json=payload)
    assert r.status_code == 200, r.text
    data = r.json()

    assert isinstance(data, list)
    assert len(data) == 2

    # contract-ish checks (не прив’язуємось до 1 поля, але очікуємо, що є ознаки валідації)
    for item in data:
        assert isinstance(item, dict)
        # мінімум: має бути або "status", або "is_valid", або "messages"/"errors"
        assert (
            "status" in item
            or "is_valid" in item
            or "messages" in item
            or "errors" in item
        ), item

    # persisted validations should be listable
    r = await client.get("/api/v1/shipengine/address-validations")
    assert r.status_code == 200, r.text
    validations = r.json()
    assert isinstance(validations, list)
    assert len(validations) >= 1
