import tempfile
import webbrowser
import os
import flet as ft
from flet_charts import PlotlyChart
class PreviewChartHandler:
    @staticmethod
    #flet の内蔵ダイアログを使用した拡大表示
    def preview_chart(chart,page):
        dialog = ft.AlertDialog(
            title=ft.Text("Preview"),
            content=ft.Container(
                content=PlotlyChart(figure=chart),
            ),
            actions=[
                ft.TextButton("Close",on_click=lambda e: page.pop_dialog())
            ],
            modal=True
        )
        page.show_dialog(dialog)
