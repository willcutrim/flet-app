from services.api_client import api_client, response_object


class DashboardService:
    endpoint = "/dashboard/summary/"

    def get_summary(self) -> dict:
        return response_object(api_client.get(self.endpoint))


dashboard_service = DashboardService()
