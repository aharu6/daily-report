import flet as ft
import datetime
class Chart_Download_Handler:
    @staticmethod
    async def open_directory(page,barchart,chart_name):
        #保存先を指定
        #フォルダを開く
        # Flet 1.x の FilePicker はサービスで、結果は await で直接返る
        picker = ft.FilePicker()
        directory_path = await picker.get_directory_path()
        if directory_path:
            Chart_Download_Handler.download_chart(
                directory_path=directory_path,
                barchart=barchart,
                chart_name=chart_name,
            )
    
    
    @staticmethod
    def download_chart(directory_path,barchart,chart_name):
        today = datetime.date.today()
        if directory_path:
            try:
                import os
                file_path = os.path.join(
                    directory_path,
                    f'{today.strftime("%Y%m%d")}_{chart_name}.jpg'
                    )
                # 画像の形式を指定
                barchart.write_image(file_path)
            except Exception as e:
                print(e)
                return
            