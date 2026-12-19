#グラフの描画期間を選択するハンドラ
class PeriodHandler:
    @staticmethod
    def select_period(e,dp_event):
        #選択された日付をElevatedButtonのdataとして格納する
        # Flet 1.x: DatePicker の選択値は dp_event.control.value
        value = dp_event.control.value
        date = str(value.date()) if value else ""
        e.control.data = date
        e.control.content=date
        e.control.update()

