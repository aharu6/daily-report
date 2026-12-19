import flet as ft
from flet import View
import asyncio
from handlers import handlersMain
from handlers.setting.handlers_setting import Handlers_setting
from storage import storage
# main
async def main(page: ft.Page):
    try:
        await _main(page)
    except Exception:
        # 起動時エラーは画面に出ないことがあるため、
        # ホームフォルダのログファイルに残す
        import traceback
        from pathlib import Path

        try:
            with open(
                Path.home() / "daily-report-error.log", "a", encoding="utf-8"
            ) as f:
                f.write(traceback.format_exc() + "\n")
        except Exception:
            pass
        raise


def _startup_log(step: str):
    """起動の進み具合をログファイルに残す（空白画面の切り分け用）。"""
    from datetime import datetime
    from pathlib import Path

    try:
        with open(
            Path.home() / "daily-report-error.log", "a", encoding="utf-8"
        ) as f:
            f.write(f"[{datetime.now().isoformat()}] startup: {step}\n")
    except Exception:
        pass


async def _main(page: ft.Page):
    _startup_log("main start")

    # 端末保存データをキャッシュに読み込む（旧 client_storage の置き換え）。
    # これより前に storage.get を呼ぶと常に None になるため最初に行う。
    await storage.load()
    _startup_log("storage loaded")

    page.title = "業務見える化日誌"
    page.window.width = 1400
    page.window.height = 1000
    page.scroll = ft.ScrollMode.AUTO

    #起動時に60日以上経過した一時保存データの削除を行う
    Handlers_setting.delete_trash_data(page)

    def show_progress_bar():
        page.views = [
            View(
                route="/loading",
                controls=[
                    ft.Column(
                        [
                            ft.Text("Loading..."),
                            ft.ProgressBar(width=200, height=20),
                        ],
                        alignment="center",
                        horizontal_alignment="center",
                    )
                ],
            )
        ]
        page.update()
    
    show_progress_bar()  # プログレスバーを表示
    _startup_log("loading view shown")

    # スクロールバー装飾。thumb_color の None 指定が空白画面の原因だったため
    # 色を明示して戻す。
    page.theme = ft.Theme(
        scrollbar_theme=ft.ScrollbarTheme(
            track_color={
                ft.ControlState.HOVERED: ft.Colors.BLUE_GREY_50,
                ft.ControlState.DEFAULT: ft.Colors.TRANSPARENT,
            },
            track_visibility=True,
            track_border_color=ft.Colors.BLUE_GREY_50,
            thumb_visibility=True,
            thumb_color={
                ft.ControlState.HOVERED: ft.Colors.GREY_400,
                ft.ControlState.DEFAULT: ft.Colors.GREY_300,
            },
            thickness=15,
            radius=15,
            main_axis_margin=5,
            cross_axis_margin=10,
        )
    )
    

    
    def route_change(e):        
        # ページ生成処理
        if page.route == "/":
            from view.timeline_page import TimelinePage
            page.views = [TimelinePage(page).initialize_components()]
        elif page.route == "/chart":
            from view.chart_page import ChartPage
            page.views = [ChartPage(page).create()]
        elif page.route == "/calendar":
            from view.calender_page import CalenderPage
            page.views = [CalenderPage(page).create()]
        elif page.route == "/settings":
            from view.setting_page import SettingPage
            page.views = [SettingPage(page).create()]
        page.update()

    def view_pop(e):
        page.views.pop()
        if page.views:
            page.navigate(page.views[-1].route)
        else:
            page.navigate("/")

    page.on_route_change = route_change
    page.on_view_pop = view_pop

    
    # 初期ルートが既に "/" の場合、page.navigate("/") では
    # route_change が発火せず画面が空白になることがあるため、
    # 最初の画面生成は直接呼ぶ。
    page.route = "/"
    _startup_log("route_change start")
    route_change(None)
    _startup_log("route_change done")


ft.run(main)
