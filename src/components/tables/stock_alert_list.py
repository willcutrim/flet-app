import flet as ft

from core.theme import BORDER_RADIUS_MD, theme_color


def stock_alert_list(alerts: list[dict]) -> ft.Control:
    if not alerts:
        return _empty("Nenhum produto em alerta.")

    return ft.Column(
        spacing=8,
        controls=[_alert_row(alert) for alert in alerts],
    )


def _alert_row(alert: dict) -> ft.Control:
    stock = int(_safe_float(alert.get("stock")))
    status = str(alert.get("status") or "")
    category = str(alert.get("category") or "")
    stock_text = f"{stock}/{int(_safe_float(alert.get('minimum_stock')))}"
    if "minimum_stock" not in alert:
        stock_text = str(stock)

    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=12),
        border_radius=BORDER_RADIUS_MD,
        border=ft.border.all(1, theme_color("border")),
        content=ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Column(
                    expand=True,
                    spacing=2,
                    controls=[
                        ft.Text(
                            str(alert.get("name") or ""),
                            size=13,
                            weight=ft.FontWeight.W_600,
                            color=theme_color("text_primary"),
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Text(
                            _subtitle(alert.get("sku"), category),
                            size=12,
                            color=theme_color("text_muted"),
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                    ],
                ),
                ft.Text(
                    stock_text,
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color=theme_color("text_secondary"),
                ),
                _stock_badge(status, stock),
            ],
        ),
    )


def _stock_badge(status: str, stock: int) -> ft.Control:
    if status == "out" or stock <= 0:
        return _badge("Sem estoque", theme_color("error"))

    return _badge("Estoque baixo", theme_color("warning"))


def _subtitle(sku, category: str) -> str:
    details = [f"SKU {sku or '-'}"]
    if category:
        details.append(category)
    return " | ".join(details)


def _badge(label: str, color: str) -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=10, vertical=5),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=color,
        content=ft.Text(
            label,
            size=12,
            weight=ft.FontWeight.W_600,
            color=theme_color("text_primary"),
        ),
    )


def _empty(message: str) -> ft.Control:
    return ft.Container(
        padding=20,
        alignment=ft.Alignment.CENTER,
        content=ft.Text(message, size=13, color=theme_color("text_muted")),
    )


def _safe_float(value) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0
