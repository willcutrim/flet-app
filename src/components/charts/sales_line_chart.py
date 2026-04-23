import flet as ft
import flet.canvas as cv

from core.theme import SPACING_SM, theme_color


DEFAULT_CHART_WIDTH = 1440
CHART_HEIGHT = 176
PADDING_LEFT = 30
PADDING_RIGHT = 16
PADDING_TOP = 18
PADDING_BOTTOM = 18


def sales_line_chart(data: list[dict]) -> ft.Control:
    if not data:
        return _empty_chart("Sem evolucao de vendas.")

    def handle_resize(event):
        width = max(float(event.width or DEFAULT_CHART_WIDTH), 280)
        event.control.shapes = _chart_shapes(data, width)
        event.control.update()

    return ft.Column(
        spacing=SPACING_SM,
        controls=[
            ft.Container(
                height=CHART_HEIGHT,
                content=cv.Canvas(
                    expand=True,
                    height=CHART_HEIGHT,
                    shapes=_chart_shapes(data, DEFAULT_CHART_WIDTH),
                    on_resize=handle_resize,
                ),
            ),
            _axis_labels(data),
            ft.Text(
                "Evolucao dos ultimos 7 dias",
                size=12,
                color=theme_color("text_muted"),
            ),
        ],
    )


def _chart_shapes(data: list[dict], width: float) -> list:
    points = _build_points(data, width)
    shapes = _grid_shapes(width)
    shapes.extend(_line_shapes(points))
    return shapes


def _build_points(data: list[dict], width: float) -> list[dict]:
    max_total = max(_chart_value(item) for item in data) or 1
    plot_width = width - PADDING_LEFT - PADDING_RIGHT
    plot_height = CHART_HEIGHT - PADDING_TOP - PADDING_BOTTOM
    step = plot_width / (len(data) - 1) if len(data) > 1 else 0

    points = []
    for index, item in enumerate(data):
        total = _chart_value(item)
        x = PADDING_LEFT + (step * index)
        y = PADDING_TOP + ((max_total - total) / max_total) * plot_height
        points.append(
            {
                "x": x,
                "y": y,
                "label": str(item.get("label") or ""),
                "total": total,
            }
        )
    return points


def _grid_shapes(width: float) -> list:
    shapes = []
    plot_width = width - PADDING_LEFT - PADDING_RIGHT
    plot_height = CHART_HEIGHT - PADDING_TOP - PADDING_BOTTOM
    grid_paint = ft.Paint(
        color=theme_color("border"),
        stroke_width=1,
        style=ft.PaintingStyle.STROKE,
    )

    for index in range(4):
        y = PADDING_TOP + (plot_height / 3) * index
        shapes.append(
            cv.Line(
                PADDING_LEFT,
                y,
                PADDING_LEFT + plot_width,
                y,
                paint=grid_paint,
            )
        )

    return shapes


def _line_shapes(points: list[dict]) -> list:
    line_paint = ft.Paint(
        color=theme_color("primary"),
        stroke_width=3,
        style=ft.PaintingStyle.STROKE,
    )
    point_paint = ft.Paint(color=theme_color("primary"), style=ft.PaintingStyle.FILL)
    shapes = []

    for index, point in enumerate(points):
        if index > 0:
            previous = points[index - 1]
            shapes.append(
                cv.Line(
                    previous["x"],
                    previous["y"],
                    point["x"],
                    point["y"],
                    paint=line_paint,
                )
            )
        shapes.append(cv.Circle(point["x"], point["y"], 4, paint=point_paint))

    return shapes


def _axis_labels(data: list[dict]) -> ft.Control:
    return ft.Row(
        spacing=0,
        controls=[
            ft.Container(
                expand=True,
                content=ft.Text(
                    str(item.get("label") or ""),
                    size=10,
                    color=theme_color("text_muted"),
                    text_align=ft.TextAlign.CENTER,
                ),
            )
            for item in data
        ],
    )


def _empty_chart(message: str) -> ft.Control:
    return ft.Container(
        height=CHART_HEIGHT,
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
