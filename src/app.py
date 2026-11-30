import math

from flask import Flask, current_app, redirect, render_template, request, url_for

from varasto import Varasto


class WarehouseStore:
    """In-memory collection of named warehouses."""

    def __init__(self):
        self.entries = {}
        self._next_id = 1

    def create(self, name, volume):
        self.entries[self._next_id] = {"name": name, "varasto": Varasto(volume)}
        self._next_id += 1

    def get(self, warehouse_id):
        entry = self.entries.get(warehouse_id)
        return entry["varasto"] if entry else None


def parse_number(text):
    """Return the text as a finite non-negative float, or None if it is not one."""
    try:
        value = float(text)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(value) or value < 0:
        return None
    return value


def show(error=None, status=200):
    store = current_app.config["STORE"]
    page = render_template("index.html", warehouses=store.entries, error=error)
    return page, status


def index():
    return show()


def create_warehouse():
    name = request.form.get("name", "").strip()
    volume = parse_number(request.form.get("volume"))
    if not name:
        return show("Name is required.", 400)
    if volume is None:
        return show("Volume must be a non-negative number.", 400)
    current_app.config["STORE"].create(name, volume)
    return redirect(url_for("index"))


def find_target(warehouse_id):
    """Return (varasto, amount, error) for an add/take request."""
    varasto = current_app.config["STORE"].get(warehouse_id)
    amount = parse_number(request.form.get("amount"))
    if varasto is None:
        return None, None, ("Warehouse not found.", 404)
    if amount is None:
        return None, None, ("Amount must be a non-negative number.", 400)
    return varasto, amount, None


def add_goods(warehouse_id):
    varasto, amount, error = find_target(warehouse_id)
    if error:
        return show(*error)
    if amount > varasto.paljonko_mahtuu():
        return show("Not enough room in the warehouse.", 400)
    varasto.lisaa_varastoon(amount)
    return redirect(url_for("index"))


def take_goods(warehouse_id):
    varasto, amount, error = find_target(warehouse_id)
    if error:
        return show(*error)
    if amount > varasto.saldo:
        return show("Not enough goods in the warehouse.", 400)
    varasto.ota_varastosta(amount)
    return redirect(url_for("index"))


def create_app():
    app = Flask(__name__)
    app.config["STORE"] = WarehouseStore()
    app.add_url_rule("/", "index", index)
    app.add_url_rule("/warehouses", "create_warehouse", create_warehouse, methods=["POST"])
    app.add_url_rule("/warehouses/<int:warehouse_id>/add", "add_goods", add_goods,
                     methods=["POST"])
    app.add_url_rule("/warehouses/<int:warehouse_id>/take", "take_goods", take_goods,
                     methods=["POST"])
    return app


if __name__ == "__main__":  # pragma: no cover
    create_app().run(debug=True)
