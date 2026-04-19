from models.mock_products import MOCK_PRODUCTS, get_product_by_id
from services.api_client import ApiClientError
from services.product_service import product_service


class ProductState:
    def __init__(self):
        self.products = list(MOCK_PRODUCTS)
        self.last_error = None
        self.using_fallback = True

    def load_products(self, search: str = ""):
        try:
            self.products = product_service.list_products(search=search)
            self.last_error = None
            self.using_fallback = False
        except ApiClientError as exc:
            self.last_error = exc.message
            self.using_fallback = True

        return self.search_products(search)

    def search_products(self, search: str = ""):
        query = search.strip().lower()
        if not query:
            return list(self.products)

        return [
            product
            for product in self.products
            if query in product.name.lower()
            or query in product.sku.lower()
            or query in product.category.lower()
        ]

    def get_product_by_id(self, product_id):
        product = self._find_local(product_id)
        if product is not None and self.using_fallback:
            return product

        try:
            product = product_service.get_product(product_id)
            if product is not None:
                self._upsert(product)
            self.last_error = None
            self.using_fallback = False
            return product
        except ApiClientError as exc:
            self.last_error = exc.message
            fallback = self._find_local(product_id)
            return fallback or get_product_by_id(_safe_int(product_id))

    def save_product(self, product_data: dict, product_id=None):
        try:
            if product_id:
                product = product_service.update_product(product_id, product_data)
            else:
                product = product_service.create_product(product_data)
            self._upsert(product)
            self.last_error = None
            self.using_fallback = False
            return {"success": True, "product": product, "error": None}
        except ApiClientError as exc:
            return {"success": False, "product": None, "error": exc.message}

    def inactivate_product(self, product_id):
        try:
            product = product_service.inactivate_product(product_id)
            self._upsert(product)
            self.last_error = None
            self.using_fallback = False
            return {"success": True, "product": product, "error": None}
        except ApiClientError as exc:
            return {"success": False, "product": None, "error": exc.message}

    def _find_local(self, product_id):
        normalized_id = str(product_id)
        for product in self.products:
            if str(product.id) == normalized_id:
                return product
        return None

    def _upsert(self, product):
        for index, current in enumerate(self.products):
            if str(current.id) == str(product.id):
                self.products[index] = product
                return

        self.products.insert(0, product)


def _safe_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


product_state = ProductState()
