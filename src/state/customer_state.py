from models.mock_customers import MOCK_CUSTOMERS, get_customer_by_id
from services.api_client import ApiClientError
from services.customer_service import customer_service


class CustomerState:
    def __init__(self):
        self.customers = list(MOCK_CUSTOMERS)
        self.last_error = None
        self.using_fallback = True

    def load_customers(self, search: str = ""):
        try:
            self.customers = customer_service.list_customers(search=search)
            self.last_error = None
            self.using_fallback = False
        except ApiClientError as exc:
            self.last_error = exc.message
            self.using_fallback = True

        return self.search_customers(search)

    def search_customers(self, search: str = ""):
        query = search.strip().lower()
        if not query:
            return list(self.customers)

        return [
            customer
            for customer in self.customers
            if query in customer.name.lower()
            or query in customer.phone.lower()
            or query in customer.email.lower()
        ]

    def active_customers(self):
        return [customer for customer in self.customers if customer.active]

    def get_customer_by_id(self, customer_id):
        customer = self._find_local(customer_id)
        if customer is not None and self.using_fallback:
            return customer

        try:
            customer = customer_service.get_customer(customer_id)
            if customer is not None:
                self._upsert(customer)
            self.last_error = None
            self.using_fallback = False
            return customer
        except ApiClientError as exc:
            self.last_error = exc.message
            fallback = self._find_local(customer_id)
            return fallback or get_customer_by_id(_safe_int(customer_id))

    def save_customer(self, customer_data: dict, customer_id=None):
        try:
            if customer_id:
                customer = customer_service.update_customer(customer_id, customer_data)
            else:
                customer = customer_service.create_customer(customer_data)
            self._upsert(customer)
            self.last_error = None
            self.using_fallback = False
            return {"success": True, "customer": customer, "error": None}
        except ApiClientError as exc:
            return {"success": False, "customer": None, "error": exc.message}

    def inactivate_customer(self, customer_id):
        try:
            customer = customer_service.inactivate_customer(customer_id)
            self._upsert(customer)
            self.last_error = None
            self.using_fallback = False
            return {"success": True, "customer": customer, "error": None}
        except ApiClientError as exc:
            return {"success": False, "customer": None, "error": exc.message}

    def activate_customer(self, customer_id):
        try:
            customer = customer_service.activate_customer(customer_id)
            self._upsert(customer)
            self.last_error = None
            self.using_fallback = False
            return {"success": True, "customer": customer, "error": None}
        except ApiClientError as exc:
            return {"success": False, "customer": None, "error": exc.message}

    def _find_local(self, customer_id):
        normalized_id = str(customer_id)
        for customer in self.customers:
            if str(customer.id) == normalized_id:
                return customer
        return None

    def _upsert(self, customer):
        for index, current in enumerate(self.customers):
            if str(current.id) == str(customer.id):
                self.customers[index] = customer
                return

        self.customers.insert(0, customer)


def _safe_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


customer_state = CustomerState()
