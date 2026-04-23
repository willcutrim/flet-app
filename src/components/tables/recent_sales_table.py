import flet as ft

from core.theme import BORDER_RADIUS_MD, theme_color


def recent_sales_table(sales: list[dict]) -> ft.Control:
    if not sales:
        return _empty("Nenhuma venda recente.")

    rows = [_header()]
    rows.extend(_sale_row(sale) for sale in sales)

    return ft.Column(spacing=8, controls=rows)


def _header() -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=10),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=theme_color("surface"),
        content=ft.Row(
            spacing=12,
            controls=[
                _cell("Codigo", 1, muted=True),
                _cell("Cliente", 2, muted=True),
                _cell("Pagamento", 2, muted=True),
                _cell("Total", 1, muted=True),
                _cell("Status", 1, muted=True),
            ],
        ),
    )


def _sale_row(sale: dict) -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=12),
        border_radius=BORDER_RADIUS_MD,
        border=ft.border.all(1, theme_color("border")),
        content=ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                _cell(str(sale.get("code") or ""), 1, weight=ft.FontWeight.W_600),
                _cell(str(sale.get("customer") or ""), 2, color=theme_color("text_secondary")),
                _cell(
                    str(sale.get("payment_method_label") or sale.get("payment_method") or ""),
                    2,
                    color=theme_color("text_secondary"),
                ),
                _cell(_format_money(_safe_float(sale.get("total"))), 1, weight=ft.FontWeight.W_600),
                ft.Container(expand=1, content=_status_badge(str(sale.get("status") or ""))),
            ],
        ),
    )


def _cell(
    text: str,
    expand: int,
    color: str | None = None,
    weight=None,
    muted: bool = False,
) -> ft.Control:
    return ft.Container(
        expand=expand,
        content=ft.Text(
            text,
            size=12 if muted else 13,
            weight=ft.FontWeight.W_600 if muted else weight,
            color=theme_color("text_muted") if muted else color or theme_color("text_primary"),
            overflow=ft.TextOverflow.ELLIPSIS,
        ),
    )


def _status_badge(status: str) -> ft.Control:
    colors = {
        "concluida": theme_color("success"),
        "pendente": theme_color("warning"),
        "cancelada": theme_color("error"),
    }
    label = status.capitalize() if status else "Indefinido"
    return _badge(label, colors.get(status, theme_color("text_muted")))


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


def _format_money(value: float) -> str:
    formatted = f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"
