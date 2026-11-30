import pytest

from app import create_app


@pytest.fixture(name="client")
def client_fixture():
    app = create_app()
    app.testing = True
    return app.test_client()


def create(client, name="Beer", volume="100"):
    return client.post("/warehouses", data={"name": name, "volume": volume})


def page(client):
    return client.get("/").get_data(as_text=True)


# Story 1: create a warehouse
def test_index_has_create_form(client):
    html = page(client)
    assert 'name="name"' in html
    assert 'name="volume"' in html


def test_create_warehouse_redirects_and_shows_it(client):
    response = create(client)
    assert response.status_code == 302
    assert "Beer" in page(client)


def test_many_warehouses_can_exist(client):
    create(client, "Beer", "100")
    create(client, "Juice", "50")
    html = page(client)
    assert "Beer" in html
    assert "Juice" in html


@pytest.mark.parametrize("volume", ["-5", "abc", "", "nan", "inf"])
def test_invalid_volume_is_rejected(client, volume):
    response = create(client, volume=volume)
    assert response.status_code == 400
    assert "Volume must be" in response.get_data(as_text=True)
    assert "No warehouses yet." in page(client)


def test_empty_name_is_rejected(client):
    response = create(client, name="  ")
    assert response.status_code == 400
    assert "Name is required." in response.get_data(as_text=True)


def test_missing_volume_field_is_rejected(client):
    response = client.post("/warehouses", data={"name": "Beer"})
    assert response.status_code == 400


# Story 2: list warehouses
def test_empty_list_message(client):
    assert "No warehouses yet." in page(client)


def test_list_shows_name_balance_and_volume(client):
    create(client, "Beer", "100")
    html = page(client)
    assert "Beer" in html
    assert "Balance: 0.0 / Volume: 100.0" in html


def test_name_is_escaped(client):
    create(client, "<b>x</b>", "10")
    assert "<b>x</b>" not in page(client)


# Story 3: add and take goods
def test_each_warehouse_has_add_and_take_forms(client):
    create(client)
    html = page(client)
    assert "/warehouses/1/add" in html
    assert "/warehouses/1/take" in html


def test_add_updates_balance(client):
    create(client)
    response = client.post("/warehouses/1/add", data={"amount": "30"})
    assert response.status_code == 302
    assert "Balance: 30.0 / Volume: 100.0" in page(client)


def test_take_updates_balance(client):
    create(client)
    client.post("/warehouses/1/add", data={"amount": "30"})
    client.post("/warehouses/1/take", data={"amount": "10"})
    assert "Balance: 20.0 / Volume: 100.0" in page(client)


def test_add_beyond_volume_is_prohibited(client):
    create(client, volume="10")
    response = client.post("/warehouses/1/add", data={"amount": "11"})
    assert response.status_code == 400
    assert "Not enough room" in response.get_data(as_text=True)
    assert "Balance: 0.0 / Volume: 10.0" in page(client)


def test_take_more_than_balance_is_rejected(client):
    create(client)
    client.post("/warehouses/1/add", data={"amount": "5"})
    response = client.post("/warehouses/1/take", data={"amount": "6"})
    assert response.status_code == 400
    assert "Balance: 5.0 / Volume: 100.0" in page(client)


@pytest.mark.parametrize("action", ["add", "take"])
@pytest.mark.parametrize("amount", ["-1", "abc", ""])
def test_invalid_amount_is_rejected(client, action, amount):
    create(client)
    response = client.post(f"/warehouses/1/{action}", data={"amount": amount})
    assert response.status_code == 400


@pytest.mark.parametrize("action", ["add", "take"])
def test_unknown_warehouse_returns_404(client, action):
    response = client.post(f"/warehouses/99/{action}", data={"amount": "1"})
    assert response.status_code == 404


def test_warehouses_are_independent(client):
    create(client, "Beer", "100")
    create(client, "Juice", "50")
    client.post("/warehouses/2/add", data={"amount": "7"})
    html = page(client)
    assert "Balance: 7.0 / Volume: 50.0" in html
    assert "Balance: 0.0 / Volume: 100.0" in html
