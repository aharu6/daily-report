import flet as ft
import datetime
class DataframeDownloadHandler:
    def __init__(self):
        pass

    @staticmethod
    async def open_directory_for_dataframe(page,dataframe,name):
        print(dataframe)
        #保存先を指定
        #フォルダを開く
        # Flet 1.x の FilePicker はサービスで、結果は await で直接返る
        picker = ft.FilePicker()
        directory_path = await picker.get_directory_path()
        if directory_path:
            DataframeDownloadHandler.download_dataframe(
                dataframe=dataframe,
                file_name=name,
                directory_path=directory_path,
                )

    @staticmethod
    def download_dataframe(dataframe,file_name,directory_path):
        today = datetime.date.today()
        if directory_path:
            try:
                import os
                file_path=os.path.join(
                    directory_path,
                    f'{today.strftime("%Y%m%d")}_{file_name}.csv'
                )
                dataframe.to_csv(file_path, index=False, encoding="utf-8-sig")
            except Exception as e:
                print(e)
                return
        #csvファイルとして保存する