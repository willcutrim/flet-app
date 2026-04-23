import math

import flet as ft
import flet.canvas as cv

from core.theme import BORDER_RADIUS_MD, SPACING_SM, theme_color


CHART_COLORS = [
    "primary",
    "success",
    "warning",
    "error",
    "text_muted",
]


def payment_pie_chart(data: list[dict]) -> ft.Control:
    total = sum(_chart_value(item) for item in data)
    if not data or total <= 0:
        return _empty_chart("Sem pagamentos no periodo.")

    return ft.Row(
        spacing=18,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            _pie_canvas(data, total),
            ft.Column(
                expand=True,
                spacing=SPACING_SM,
                controls=[
                    _legend_item(item, index, total)
                    for index, item in enumerate(data)
                ],
            ),
        ],
    )


def _pie_canvas(data: list[dict], total: float) -> ft.Control:
    start_angle = -math.pi / 2
    shapes = []

    for index, item in enumerate(data):
        value = _chart_value(item)
        sweep_angle = (value / total) * math.tau
        color = theme_color(CHART_COLORS[index % len(CHART_COLORS)])
        shapes.append(
            cv.Arc(
                x=8,
                y=8,
                width=138,
                height=138,
                start_angle=start_angle,
                sweep_angle=sweep_angle,
                use_center=True,
                paint=ft.Paint(color=color, style=ft.PaintingStyle.FILL),
            )
        )
        start_angle += sweep_angle

    return ft.Container(
        width=154,
        height=154,
        alignment=ft.Alignment.CENTER,
        content=cv.Canvas(width=154, height=154, shapes=shapes),
    )


def _legend_item(item: dict, index: int, total: float) -> ft.Control:
    value = _chart_value(item)
    percentage = (value / total) * 100 if total else 0
    color = theme_color(CHART_COLORS[index % len(CHART_COLORS)])

    return ft.Row(
        spacing=8,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Container(
                width=10,
                height=10,
                border_radius=5,
                bgcolor=color,
            ),
            ft.Text(
                str(item.get("label") or item.get("method") or ""),
                expand=True,
                size=13,
                color=theme_color("text_secondary"),
                overflow=ft.TextOverflow.ELLIPSIS,
            ),
            ft.Text(
                f"{percentage:.0f}%",
                size=13,
                weight=ft.FontWeight.W_600,
                color=theme_color("text_primary"),
            ),
        ],
    )


def _empty_chart(message: str) -> ft.Control:
    return ft.Container(
        height=154,
        alignment=ft.Alignment.CENTER,
        content=ft.Text(message, size=13, color=theme_color("text_muted")),
    )


def _safe_float(value) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0


def _chart_value(item: dict) -> float:
    return _safe_float(item.get("value", item.get("total")))
