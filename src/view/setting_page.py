import flet as ft
from flet import View
from handlers.handlersMain import Handlers_Main
from handlers.setting.handlers_setting import Handlers_setting
from components.components_setting import Panel, Title
from models.models import DataModel
from handlers.setting.trash_handler import TrashDataHandler
from handlers.chart.download_handler import Chart_Download_Handler
class SettingPage:
    def __init__(self, page):
        self.page = page
        self.title = Title(self)
        self.horizon = ft.Divider()
        self.model = DataModel()
        self.phNameList = self.model.load_data(page)
        self.panel = Panel(page=page, phNameList=self.phNameList).create()
        
        TrashDataHandler.delete_trash_data(page)

        # panelのcontrolsの最後のlistTileにon_click関数を追加する
        Handlers_setting.update_ListTile(self.panel, self.phNameList, page)
        self.panel.controls[0].content.controls[-1].on_click = (
            lambda e: Handlers_setting.open_dialog(e, self.dialog, page)
        )

        self.name_filed = ft.TextField(label="フルネームにてお願いします")
        self.dialog = ft.AlertDialog(
            title=ft.Text("新しく追加する名前を入力"),
            content=self.name_filed,
            actions=[
                ft.TextButton(
                    "追加",
                    on_click=lambda e: Handlers_setting.add_name(
                        e, self.phNameList, self.name_filed, page, self.dialog, self.panel
                    ),
                ),
                ft.TextButton(
                    "キャンセル",
                    on_click=lambda e: Handlers_setting.close_dialog(e, self.dialog, page),
                ),
            ],
        )
        #30日以降経過したデータの削除ハンドラ
        Handlers_setting.update_datatable(self.panel, page)
        
    def create(self):
        # ナビゲーションバーの設定
        navigation_bar = ft.CupertinoNavigationBar(
            selected_index=3,  # Settings は インデックス3
            bgcolor=ft.Colors.BLUE_GREY_50,
            inactive_color=ft.Colors.GREY,
            active_color=ft.Colors.BLACK,
            on_change=lambda e: Handlers_Main().on_navigation_change(e, self.page),
            destinations=[
                ft.NavigationBarDestination(
                    icon=ft.Icons.TIMELINE,
                    label="Timeline",
                    selected_icon=ft.Icons.BORDER_COLOR,
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.AUTO_GRAPH,
                    label="Chart",
                    selected_icon=ft.Icons.AUTO_GRAPH,
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.CALENDAR_MONTH,
                    label="Calendar",
                    selected_icon=ft.Icons.CALENDAR_TODAY,
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.SETTINGS,
                    label="Settings",
                    selected_icon=ft.Icons.SETTINGS,
                ),
            ],
        )

        # Viewの作成
        return View(
            route="/settings",
            controls=[
                self.title.create(),
                self.horizon,
                self.panel,
                self.dialog,
                navigation_bar,
            ],
            scroll=True,
        )
