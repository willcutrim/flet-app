class CartState:
    def __init__(self):
        self.items = []

    def add_item(self, product: dict):
        item = self._find_item(product["id"])

        if item:
            item["quantity"] += 1
            return

        self.items.append(
            {
                "id": product["id"],
                "name": product["name"],
                "price": product["price"],
                "quantity": 1,
            }
        )

    def remove_item(self, product_id: int):
        item = self._find_item(product_id)

        if item:
            self.items.remove(item)

    def increase_quantity(self, product_id: int):
        item = self._find_item(product_id)

        if item:
            item["quantity"] += 1

    def decrease_quantity(self, product_id: int):
        item = self._find_item(product_id)

        if not item:
            return

        item["quantity"] -= 1

        if item["quantity"] <= 0:
            self.items.remove(item)

    def clear_cart(self):
        self.items.clear()

    def get_total(self) -> float:
        return sum(item["price"] * item["quantity"] for item in self.items)

    def _find_item(self, product_id: int) -> dict | None:
        for item in self.items:
            if item["id"] == product_id:
                return item

        return None


cart_state = CartState()
