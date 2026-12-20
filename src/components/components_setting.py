import flet as ft
from storage import storage, parse_json_value
import json
from handlers.setting.reload_set_data import ReloadSetDataButton
from handlers.setting.trash_exp import Trashdata_ExpantionPanel
from models.models import DataModel

class Title:
    def __init__(self, page):
        self.page = page

    def create(self):
        return ft.Text(
            "設定、保存データの編集",
            size=20,
            weight=ft.FontWeight.BOLD,
        )


class Panel:
    def __init__(self, page,phNameList):
        self.page = page
        self.phNameList = phNameList

    def create(self):
        # phNameLIst が文字列の場合、リストに変換
        #phNameListがない時は名前が登録されていないパネルを返す
        if isinstance(self.phNameList, str):
                self.phNameList = parse_json_value(self.phNameList)
        if not isinstance(self.phNameList, list):
                self.phNameList = []


        load_data = storage.get("timeline_data")
        try:
            key = list(parse_json_value(load_data).keys())
        except:
            key = []
        
        return ft.ExpansionPanelList(
            elevation=8,
            divider_color="#D6EFD8",
            controls=[
                ft.ExpansionPanel(
                    bgcolor=None,
                    header=ft.ListTile(
                        leading=ft.Icon(ft.Icons.PERSON),
                        title=ft.Text("ユーザー名の編集"),
                    ),
                    content=ft.Column(
                        # 名前があれば保存しているデータを呼び出す
                        # なければadd_nameを表示
                        controls=[]
                        + (
                            [
                                ft.ListTile(
                                    title=ft.Text("名前が登録されていません"),
                                )
                            ]
                            if not self.phNameList
                            else []
                        ),
                    ),
                ),
                ft.ExpansionPanel(
                    bgcolor=None,
                    header=ft.ListTile(
                        leading=ft.Icon(ft.Icons.STORAGE),
                        title=ft.Text("この端末に保存されているデータ"),
                    ),
                    content = ft.DataTable(
                        width = 700,
                        #Time,Task,Count,locate,date,PhName,Comment
                        columns = [
                            ft.DataColumn(ft.Text("日付_名前")),
                            ft.DataColumn(ft.Text("")),
                        ],
                        rows = [
                            ft.DataRow(
                                    cells = [
                                    ]
                                )
                            for i in key
                        ],
                    ),
                ),
                ft.ExpansionPanel(
                    bgcolor=None,
                    header=ft.ListTile(
                        leading=ft.Icon(ft.Icons.DELETE),
                        title=ft.Text("削除データ"),
                        subtitle=ft.Text("ここに保管されているデータは30日後に自動削除されます")
                        ),
                        content=ft.Column(
                            controls=Trashdata_ExpantionPanel.create_expantion_panel(self.page)
                    
                        )
                ),
                ft.ExpansionPanel(
                    bgcolor = None,
                    header = ft.ListTile(
                        leading = ft.Icon(ft.Icons.VISIBILITY),
                        title = ft.Text("デフォルトの表示設定"),
                    ),
                    content = ft.Column(
                        controls = [
                            ft.ListTile(
                                title = ft.Text("業務調整のデフォルト追加"),
                                subtitle = ft.Text("ONにすると起動時にデフォルトで表示されます"),
                                trailing = ft.CupertinoSlidingSegmentedButton(
                                    controls = [
                                        ft.Text("ON"),
                                        ft.Text("OFF"),
                                    ],
                                    selected_index =ReloadSetDataButton.select_index(self.page),
                                    on_change = lambda e:ReloadSetDataButton.reload_set_data_button(e,self.page),
                                    data = "業務調整"
                                )
                            ),
                            ft.ListTile(
                                title = ft.Text("業務調整を追加する時間帯"),
                                subtitle = ft.Text("ONのとき、この時間帯（15分刻み）にデフォルトで追加されます"),
                                trailing = ft.Dropdown(
                                    options = [ft.dropdown.Option(t) for t in DataModel().times()],
                                    value = ReloadSetDataButton.select_time(self.page),
                                    width = 160,
                                    on_select = lambda e:ReloadSetDataButton.reload_set_time_button(e,self.page),
                                )
                            )
                        ]
                    )
                
                )
            ],
        )


        
            
        