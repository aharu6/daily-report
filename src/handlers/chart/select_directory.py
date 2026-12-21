import flet as ft
from storage import storage
from handlers.chart.handlers_chart import Handlers_Chart
import os
import re
import pandas as pd
import threading
import ast
from models.models import DataModel
import concurrent.futures
#select directory
#フォルダ選択した結果
class SelectDirectoryHandler:
    @staticmethod
    def _hide(message):
        message.visible = False
        message.update()

    @staticmethod
    def get_directory_result(e:ft.FilePickerResultEvent,page,card,parent_instance,selected_files,file_filer_content):
        Handlers_Chart.show_progress_bar(card,parent_instance.page)
        if e.path:
            storage.set("selected_directory", e.path)
            page.update()
            print(f"Selected directory: {e.path}")
            select_directory_path=e.path
            #ディレクトリ内のcsvファイルを全て取得
            csv_files = [f for f in os.listdir(e.path) if f.endswith('.csv')]
            #一つ下の階層のフォルダがあれば読みにいく
            check_folders = [f for f in os.listdir(os.path.join(e.path)) if os.path.isdir(os.path.join(e.path,f))]
            if check_folders:
                for sub_folder in check_folders:
                    sub_folder_path = os.path.join(e.path,sub_folder)
                    sub_csv_files = [f for f in os.listdir(sub_folder_path) if f.endswith('.csv')]
                    for sub_csv in sub_csv_files:
                        csv_files.append(os.path.join(sub_folder,sub_csv))

            Handlers_Chart.pick_file_name(file_name=csv_files,card=card)
        else:
            select_directory_path = None
            print("No directory selected")

        #ファイル絞り込みボタンを表示する
        # DatePickerウィジェットを作成し、選択した日付をstart_day_fieldに格納する
        start_day_field = ft.TextField(label="開始日", read_only=True)
        start_day_picker = ft.DatePicker(
            on_change=lambda e: (
                setattr(start_day_field, 'value', str(e.control.value.date()) if e.control.value else ''),
                start_day_field.update()
            )
        )
        start_day = ft.Button(
            "開始日",
            on_click=lambda e: page.show_dialog(start_day_picker)
        )
        # 終了日も同様に作成
        end_day_field = ft.TextField(label="終了日", read_only=True)
        end_day_picker = ft.DatePicker(
            on_change=lambda e: (
                setattr(end_day_field, 'value', str(e.control.value.date()) if e.control.value else ''),
                end_day_field.update()
            )
        )
        end_day = ft.Button(
            "終了日",
            on_click=lambda e: page.show_dialog(end_day_picker)
        )

        
        filtering_Name = ft.TextField(
            label="名前",
            hint_text="絞り込み対象名を入力。複数入力する場合はカンマ区切りで入力,例えば: 名前1, 名前2, 名前3",
        )

        filtering_message = ft.Text("絞り込みが完了しました。集計を開始することができます。", color=ft.Colors.GREEN,visible=False)
        filtering_loading=ft.Container()
        #pick_file_nameに該当ファイル名を渡す
        #選択したファイルで結合dfを形成
        #dfを返す
        try:

            file_filer_content.height=1000
            # Flet 1.x の Tabs 構造（TabBar + TabBarView）に合わせて設定する
            parent_instance.file_filer_bar.tabs=[
                ft.Tab(label="絞り込みなし"),
                ft.Tab(label="絞り込みあり"),
            ]
            parent_instance.file_filer_view.controls=[
                ft.Column(),
                ft.Column(),
            ]
            file_filer_content.length=2
            file_filer_content.selected_index=0

            df_ready_message = ft.Text("選択したファイルを集計する準備ができました。集計を開始することができます。", color=ft.Colors.GREEN,visible = False)
            parent_instance.file_filer_view.controls[0].controls = [
                ft.Button("集計準備開始"),
                df_ready_message,
            ]
            am_locations=ft.ResponsiveRow(
                    controls=[
                        ft.Checkbox(
                            label=i,
                            col={"sm": 6, "md": 4, "xl": 2},
                            data = {"location":i,"time":"AM"}) 
                            for i in DataModel.locations()
                    ],
                    )
            pm_locations=ft.ResponsiveRow(
                    controls=[
                        ft.Checkbox(
                            label=i,
                            col={"sm": 6, "md": 4, "xl": 2},
                            data =  {"location":i,"time":"PM"})
                            for i in DataModel.locations()
                    ],
                )
            #絞り込みなしのタブ
            parent_instance.file_filer_view.controls[0].controls[0].on_click=lambda e:SelectDirectoryHandler.concat_files_standard(
                csv_files=csv_files,
                select_directory_path=select_directory_path,
                parent_instance=parent_instance,
                df_ready_message=df_ready_message
            )
            #絞り込みありのタブ
            parent_instance.file_filer_view.controls[1].controls = [
                ft.Text("ファイル絞り込み", size=20),
                ft.Text("絞り込みたい項目を入力してください"),
                #日付
                #開始日#終了日
                ft.Text("日付での絞り込み"),
                start_day_field,
                start_day,
                end_day_field,
                end_day,
                ft.Text("名前で絞り込み"),
                #名前
                filtering_Name,#カンマ区切りで入力してもらって、名前をリストに分解する
                ft.Text("病棟名での絞り込み"),
                ft.Text("AM"),
                am_locations,
                ft.Text("PM"),
                pm_locations,
                #絞り込むのsubmitボタン,
                filtering_loading,
                ft.Button(
                    "絞り込み",
                    on_click=lambda e:SelectDirectoryHandler.filter_files(
                        startDay=start_day_field,
                        endDay=end_day_field,
                        filteringName=filtering_Name,
                        fileList=csv_files,
                        filtering_message=filtering_message,
                        card=card,
                        select_directory=select_directory_path,
                        parent_instance=parent_instance,
                        filtering_loading=filtering_loading,
                        am_locations=am_locations,
                        pm_locations=pm_locations
                    )),
                filtering_message,
            ]
            file_filer_content.update()
        except Exception as e:
            print(f"Error in get_directory_result: {e}")
        
    @staticmethod
    def filter_files(
        startDay,endDay,filteringName,fileList,filtering_message,card,select_directory,parent_instance,
        filtering_loading,am_locations,pm_locations):
        filtering_loading.content = ft.Column(
            controls=[
                ft.Text("絞り込み処理を行っています。しばらくお待ちください。"),
                ft.ProgressBar(width=200, height=20),
            ]
        )
        filtering_loading.update()
        #ここで絞り込み処理を行う
        #選択したファイル名を取得して、絞り込み処理を行う
        #絞り込んだファイル名を返す
        startDay= startDay.value if startDay.value else None
        #YYYY-MM-DD形式に変換する
        #date形式に変換する
        startDay = pd.to_datetime(startDay, errors='coerce')
        endDay= endDay.value if endDay.value else None
        endDay = pd.to_datetime(endDay, errors='coerce')
        filteringName = filteringName.value if filteringName.value else None
        # filteringNameは複数入力の場合カンマ区切り、分ける
        if filteringName:
            filteringNameList = [name.strip() for name in filteringName.split(',')]
        else:
            filteringNameList = []

        #ここで絞り込み処理を行う
        ##日付の絞り込み
        #開始日から終了日までの期間に該当するファイルを絞り込む
        result_day_files= []
        for file in fileList:
            #ファイル名から日付を取得する
            file_date_str = re.search(r'\d{4}-\d{1,2}-\d{1,2}', file)
            #file_date_strから日付を取得する
            if file_date_str:
                file_date = file_date_str.group(0)
                #date形式に変換する
                file_date = pd.to_datetime(file_date, errors='coerce')                
                if startDay and endDay:
                    if startDay <= file_date <= endDay:
                        result_day_files.append(file)
                elif startDay and not endDay:
                    if startDay <= file_date:
                        result_day_files.append(file)
                elif not startDay and endDay:
                    if file_date <= endDay:
                        result_day_files.append(file)
                else:
                    pass
        #名前で絞り込み
        result_name_files=[]
        if filteringNameList:
            for file in fileList:
                for name in filteringNameList:
                    if re.search(name,file):
                        result_name_files.append(file)
        else:
            pass

        #病棟名での絞り込み
        #各ファイルをそれぞれ開いて、AM:一行目、PM:18もしくは19行目
        #checkboxで取得したデータと照合
        #午前の病棟データ
        AM_location= [loc.data["location"] for loc in am_locations.controls if loc.value]
        PM_location= [loc.data["location"] for loc in pm_locations.controls if loc.value]
        result_location_files_am=[]
        result_location_files_pm=[]
        for file in fileList:
            if os.path.isfile(os.path.join(select_directory, file)):
                df = pd.read_csv(os.path.join(select_directory, file), encoding=Handlers_Chart.detect_encoding(file_path=os.path.join(select_directory, file)))
                #AMの病棟名で絞り込み
                if AM_location:
                    #df['locate]は文字列のリスト形式
                    #午前が含まれるのは0行目から15行目まで
                    #ユニークな文字列を取得する
                    am_locate=df["locate"].head(16).unique()
                    result_am=any(loc in l for l in am_locate if isinstance(l, str) for loc in AM_location)
                    if result_am== True:
                        result_location_files_am.append(file)
                #PMの病棟名で絞り込み
                if PM_location:
                    #df['locate]は文字列のリスト形式
                    #午後が含まれるのは16行目から55行目まで
                    pm_locate=df["locate"].tail(40).unique()
                    print(f"午後の病棟名: {pm_locate}filename: {file}")
                    result_pm=any(loc in l for l in pm_locate if isinstance(l, str) for loc in PM_location)
                    if result_pm== True:
                        result_location_files_pm.append(file)
                
    
        #日付、名前、午前病棟、午後病棟全て入力あれば合致したファイルのみを返す
        #日付だけなら、日付で絞り込んだファイルを返す
        #名前だけなら、名前で絞り込んだファイルを返す
        #午前病棟だけなら、午前病棟で絞り込んだファイルを返す
        #午後病棟だけなら、午後病棟で絞り込んだファイルを返す
        #リストが空の場合には全てのファイル名を入れておく
        #最後に&条件で全てに合致するファイルだけを返す
        if not result_day_files and not (startDay or endDay):
            result_day_files = [l for l in fileList]
        print(f"日付で絞り込んだファイル: {result_day_files}")

        if not result_name_files and not filteringNameList:
            result_name_files = [l for l in fileList]
        print(f"名前で絞り込んだファイル: {result_name_files}")

        if not result_location_files_am and not AM_location:
            result_location_files_am=[l for l in fileList]
        print(f"午前病棟で絞り込んだファイル: {result_location_files_am}")

        if not result_location_files_pm and not PM_location:
            result_location_files_pm=[l for l in fileList]

        print(f"午後病棟で絞り込んだファイル: {result_location_files_pm}")
        #全ての条件で絞り込んだファイルを取得する
        result_files = list(set(result_day_files) & set(result_name_files) & set(result_location_files_am) & set(result_location_files_pm))

        #絞り込んだファイルにて 「読み込んだファイル一覧」を更新する
        Handlers_Chart.pick_file_name(file_name=result_files, card=card)
        #絞り込んだデータで結合dfを作成する
        SelectDirectoryHandler.concat_files(file_names=result_files, select_directory=select_directory,parent_instance=parent_instance,page=parent_instance.page)
        #絞り込みが完了したことを通知するメッセージを表示する
        #locadingを非表示にする
        filtering_loading.content=None
        filtering_loading.update()
        filtering_message.visible = True
        filtering_message.update()
        threading.Timer(
            10,
            lambda: SelectDirectoryHandler._hide(filtering_message)
        ).start()
        
        #該当データがないときはメッセージを表示する
        if len(result_files) == 0:
            filtering_message.value = "該当するデータがありません。条件を変更して再度絞り込みを行ってください。"
            filtering_message.color = ft.Colors.RED
            filtering_message.visible = True
            filtering_message.update()
            threading.Timer(
                10,
                lambda: SelectDirectoryHandler._hide(filtering_message)
            ).start()
    
    @staticmethod
    def concat_files(file_names,select_directory,parent_instance,page):
        def read_csv_file(file_path):
            try:
                full_path = os.path.join(select_directory, file_path)
                return pd.read_csv(full_path, encoding=Handlers_Chart.detect_encoding(file_path=full_path))
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
                return None
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            results = list(executor.map(read_csv_file, file_names))
            dfs = [df for df in results if df is not None]
        
        if not dfs:
            # Flet 0.28 では page.snack_bar プロパティが廃止されたため、
            # SnackBar を生成して page.show_dialog() で表示する方式に変更した。
            # page.show_dialog() は open=True の設定と画面更新まで行うので、
            # 旧方式の「page.snack_bar.open = True; page.update()」は不要。
            snack_bar = ft.SnackBar(
                content = ft.Text("有効なCSVファイルが選択されていません。"),
                bgcolor = ft.Colors.RED
            )
            page.show_dialog(snack_bar)
            return

        #選択したファイル名を取得して、結合処理を行う
        #結合したデータフレームを返す
        #選択したファイルのパスを取得        
        #データフレームを結合する
        df=pd.concat(dfs, ignore_index=True)       
        #病棟関係ない項目はlocationデータを削除　selfなどの名前にしておく
        none_locate_keywords=["委員会","勉強会参加","WG活動","1on1","業務調整","休憩"]
        df.loc[df["task"].isin(none_locate_keywords),"locate"]="['self']"
        
        df["locate"] = df["locate"].str.extract(r"\['?([^'.,\]]+)")
        parent_instance.dataframe= df
        
    @staticmethod
    def concat_files_standard(csv_files, select_directory_path, parent_instance,df_ready_message):
        SelectDirectoryHandler.concat_files(
                        file_names=csv_files,
                        select_directory=select_directory_path,
                        parent_instance=parent_instance,
                        page=parent_instance.page
                    )
        df_ready_message.visible= True
        df_ready_message.update()
        threading.Timer(
            10,
            lambda:SelectDirectoryHandler._hide(df_ready_message)
        ).start()