from datetime import datetime
from storage import storage, parse_json_value
import json
import flet as ft
import pandas as pd

from handlers.timeline.hide_message import HideMessageHandler
from handlers.timeline.dropdown_handlers import DropdownHandlers
from handlers.timeline.task_constants import SUMMARY_TASK, SUMMARY_DESTINATIONS

class WriteCSVHandler:
    def __init__(self):
        pass
    
    @staticmethod
    def check_locate_data(data):
        for time, locate in data["locate"].items():
            if isinstance(locate, list) and len(locate) > 1:
                print(f"エラー：時間{time}に複数の病棟が選択されています。locateデータ: {locate}")  # エラーデバッグ用出力
                return False  # 複数の病棟が選択されている場合はエラー
        return True  # 問題なし
    
    @staticmethod
    def write_csv_file(
        e,
        times,
        amTime,
        select_day,
        columns,
        drag_data,
        count_dict,
        custumDrawerAm,
        custumDrawerPm,
        phName,
        page,
        comment_dict,
        directory_path,
        save_error_message,
        require_location,
        require_name,
        save_message,
        update_location_data,
        radio_selected_data,
    ):
        if isinstance(select_day.data, str):
            select_day.data = datetime.strptime(select_day.data, "%Y-%m-%d")

        date = f"{select_day.data.year}-{select_day.data.month}-{select_day.data.day}"
        # 名前が入力されていない場合にはエラーを表示する
        if phName.value is None:
            save_error_message.content = ft.Text("名前を入力してください", color="red")
            page.update()
        else:
            save_error_message.content = None
            page.update()
            # 最後にデータベースに保管する

            # 入力された辞書データの長さ
            # first_key = list(drag_data.keys())[0]
            # first_value = drag_data[first_key]

            # 初期ベースの作成
            # 時間
            time_for_label = times
            # 初期ベースの作成
            set_data = [
                {
                    "time": time_for_label[i],
                    "task": "",
                    "count": 0,
                    "locate": "AM" if time_for_label[i] in amTime else "PM",
                    "date": str(date),
                    "phName": "",
                    "comment": "",
                }
                for i in range(len(columns))
            ]
            # リストを辞書形式に変換
            data_dict = {record["time"]: record for record in set_data}
            # 辞書データの更新
            # taskデータの書き込み
            # willacceptのみの記載の場合、前後のtaskを埋める挙動

            for time, task_data in drag_data.items():
                if time in data_dict:
                    data_dict[time]["task"] = task_data["task"]

            # countデータの書き込み
            for time, count in count_dict.items():
                if time in data_dict:
                    data_dict[time]["count"] = count["count"]

            # 病棟データの書き込み
            # AMの場合
            list_am_location_data = []
            for i in range(len(custumDrawerAm.content.controls)):
                if custumDrawerAm.content.controls[i].value == True:
                    print(f"AMの病棟選択データ: {custumDrawerAm.content.controls[i].label}")  # デバッグ用出力
                    list_am_location_data.append(
                        custumDrawerAm.content.controls[i].label
                    )
                else:
                    None
        
            for time in data_dict.keys():
                if list_am_location_data is not None:
                    if data_dict[time]["locate"] == "AM":
                        if data_dict[time]["task"] != "":
                            data_dict[time]["locate"] = list_am_location_data
                            print(f"時間{time}のlocateデータをAMの選択内容に更新: {data_dict[time]['locate']}")  # デバッグ用出力   
                        else:
                            data_dict[time]["locate"] = []
                else:
                    None

                # PMの場合
            list_pm_location_data = []
            for i in range(len(custumDrawerPm.content.controls)):
                if custumDrawerPm.content.controls[i].value == True:
                    list_pm_location_data.append(
                        custumDrawerPm.content.controls[i].label
                    )
                else:
                    None

            for time in data_dict.keys():
                if list_pm_location_data is not None:
                    if data_dict[time]["locate"] == "PM":
                        if data_dict[time]["task"] != "":
                            data_dict[time]["locate"] = list_pm_location_data
                            print(f"時間{time}のlocateデータをPMの選択内容に更新: {data_dict[time]['locate']}")  # デバッグ用出力
                        else:
                            data_dict[time]["locate"] = []
                else:
                    None


            # ラジオボタンでの病棟選択データを反映,上書き
            # 単選択時もリスト形式に変換して保存する
            # 選択した時のみ上書きするように
            for time in data_dict.keys():
                update_loc_list = []
                if time in update_location_data:
                    update_loc_list.append(update_location_data[time])
                    data_dict[time]["locate"] = update_loc_list
                else:
                    pass

            # phName データの書き込み
            for time in data_dict.keys():
                if phName.value is not None:
                    data_dict[time]["phName"] = phName.value
                else:
                    data_dict[time]["phName"] = ""

            # その他コメントの書き込み
            for time, comment_data in comment_dict.items():
                if time in data_dict:
                    data_dict[time]["comment"] = comment_data["comment"]

            # 薬剤サマリー作成の宛先と件数の整合チェック
            # 件数0なのに宛先が選ばれている、または件数があるのに宛先が
            # 未選択の時間帯があれば、保存せずにエラー表示する
            summary_errors = []
            for time, record in data_dict.items():
                if record["task"] != SUMMARY_TASK:
                    continue
                has_destination = record["comment"] in SUMMARY_DESTINATIONS
                count = record["count"] or 0
                if count == 0 and has_destination:
                    summary_errors.append(
                        f"{time}：件数が0なのに宛先が選択されています"
                    )
                elif count > 0 and not has_destination:
                    summary_errors.append(
                        f"{time}：件数がありますが宛先が選択されていません"
                    )
            if summary_errors:
                save_error_message.content = ft.Text(
                    "薬剤サマリー作成の入力を確認してください\n"
                    + "\n".join(summary_errors),
                    color="red",
                )
                page.update()
                return

            # 前のデータに追加していく形式へ
            # 追加前のデータ

            # pre_dataにdata_dictを追加
            # 形式：日付と名前にて一意に
            # {date_phName}:data_dict}
            try:
                data_key = f"{date}_{phName.value}"
            except:
                data_key = f"{date}_NoName"

            old_data = storage.get("timeline_data")
            if old_data is None:
                # 初回（保存データなし）→ 空から開始してよい
                save_data = {}
                save_data[data_key] = data_dict
            else:
                # 読み込み失敗時はgetから取り直して3回までリトライする
                save_data = None
                for _ in range(3):
                    try:
                        save_data = parse_json_value(old_data)
                        break
                    except:
                        old_data = storage.get("timeline_data")
                if not isinstance(save_data, dict):
                    # それでも読み込めない場合は上書きせず、ユーザーに再保存を促す
                    save_error_message.content = ft.Text("保存済みのタイムラインデータが読み込めませんでした。もう一度保存し直してください", color="red")
                    page.update()
                    return
                save_data[data_key] = data_dict

            # 変更後のデータを保管する
            # コメントのデータが入っている？
            # save_client_storageの時はwill_acceptを変換する前の状態にて保存すれば読み込み時に再度変換する必要なく楽かも
            # setなのでストレージがなくてもエラーにならない
            storage.set(
                "timeline_data", json.dumps(save_data, ensure_ascii=False)
            )
            # locateデータ（全体選択）は別に保管しておく
            # 初期ベースの作成
            pre_old_location_data=storage.get("location_data")
            if pre_old_location_data is None:
                # 初回（保存データなし）→ 新規作成してよい
                dict_location_data = {
                    data_key: {
                        "locate_AM": [],
                        "locate_PM": [],
                    }
                }
            else:
                # 読み込み失敗時はgetから取り直して3回までリトライする
                old_location_data = None
                for _ in range(3):
                    try:
                        old_location_data = parse_json_value(pre_old_location_data)
                        break
                    except:
                        pre_old_location_data=storage.get("location_data")
                if not isinstance(old_location_data, dict):
                    # それでも読み込めない場合は上書きせず、ユーザーに再保存を促す
                    save_error_message.content = ft.Text("保存済みの病棟データが読み込めませんでした。もう一度保存し直してください", color="red")
                    page.update()
                    return
                dict_location_data=old_location_data|{data_key:{
                    "locate_AM":[],
                    "locate_PM":[],
                }}
            dict_location_data[data_key]["locate_AM"] = [
                control.label
                for control in custumDrawerAm.content.controls
                if control.value
            ]
            print(f"AMの病棟選択データを保存: {dict_location_data[data_key]['locate_AM']}")  # デバッグ用出力   
            dict_location_data[data_key]["locate_PM"] = [
                control.label
                for control in custumDrawerPm.content.controls
                if control.value
            ]
            storage.set(
                "location_data", json.dumps(dict_location_data, ensure_ascii=False)
            )

            #病棟選択データradio_selected_dataを保存
            #最初からデータフレームにて作成する
            #既存のデータフレームあれば読み込んで、追加、削除時は日付データでフィルタして削除するか
            #初回データの作成
            #radio_selected_data = pd.DataFrame([[date, "", ""]], columns=["date", "time", "locate"])
            #radio_selected_dataをデータフレームに変換
            # 行列を入れ替える
            #元データを呼び出す　なければ初期データフレームを作成
            preload=storage.get("radio_selected_data")
            if preload is None:
                # 初回（保存データなし）→ 空から開始してよい
                load_radio_data = {}
            else:
                # 読み込み失敗時はgetから取り直して3回までリトライする
                load_radio_data = None
                for _ in range(3):
                    try:
                        load_radio_data = parse_json_value(preload)
                        break
                    except:
                        preload=storage.get("radio_selected_data")
                if not isinstance(load_radio_data, dict):
                    # それでも読み込めない場合は上書きせず、ユーザーに再保存を促す
                    save_error_message.content = ft.Text("保存済みの単一選択データが読み込めませんでした。もう一度保存し直してください", color="red")
                    page.update()
                    return

            #新規データを追加していくと増えるだけだから、日付データにてフィルタして削除する
            #radio_selected_dataのキーをdate_nameのキーに変更（削除時の挙動と合わせるため）
            radio_selected_data = {data_key:radio_selected_data}
            #新規データを結合
            marge_radio_dict=load_radio_data|radio_selected_data
            storage.set("radio_selected_data", json.dumps(marge_radio_dict, ensure_ascii=False))


            # 辞書データをdfに変換
            df = pd.DataFrame.from_dict(data_dict, orient="index")
        
            # will_accept時のlocationデータはデフォルト入力データで入っているため、ラジオボタンでの選択内容に書き換える
            # df['task'] == "will_accept"の時、df['locate'] == "uncomplete"に変更する
            print(f"変換まえのdf: \n{df}")#デバック用
            df.loc[df["task"] == "will_accept", "locate"] = "uncomplete"
            # uncompleteは前のlocateにて補完する
            print(f"will_acceptのタスクがある行のlocateデータをuncompleteに変更: \n{df[df['task'] == 'will_accept']}")  # デバッグ用出力    
            df["locate"] = df["locate"].replace("uncomplete", pd.NA).ffill()
            # will_acceptは前のタスクにて補完する
            df["task"] = df["task"].replace("will_accept", pd.NA).ffill()
            # 選択したラジオボタンでのデータに書き込み直し

            #データのチェック、複数病棟になっていないか
            check_locate_data = WriteCSVHandler.check_locate_data(df)

            # csvファイルの書き込み
            #phaName.value==Addのときはエラーを返す
            if phName.value=="Add":
                # csvファイルは書き出さずにエラーメッセージのみ表示に再設定する
                require_name.visible = True
                # Flet 0.28 では page.snack_bar が廃止されたため、
                # SnackBar を生成して page.show_dialog() で表示する（画面更新も page.show_dialog() が行う）
                snack_bar = ft.SnackBar(ft.Text("名前を選択してください"))
                page.show_dialog(snack_bar)
                return
            elif check_locate_data == False:
                #csvファイルは書き出さずにエラーメッセージのみ表示に再設定する
                require_location.visible = True
                # Flet 0.28 では page.snack_bar が廃止されたため、
                # SnackBar を生成して page.show_dialog() で表示する（画面更新も page.show_dialog() が行う）
                snack_bar = ft.SnackBar(ft.Text("複数の病棟が選択されている時間帯があります。病棟は1つのみ選択してください。"))
                page.show_dialog(snack_bar)
                return
            elif (
                directory_path
                and phName.value
                and list_am_location_data
                and list_pm_location_data
                and check_locate_data
            ):
                try:
                    file_path = (
                        directory_path
                        + f"/{date}"
                        + f"{phName.value}"
                        + ".csv"
                    )
                    # ファイル保存名に名前を使用しているので、名前が入力されていない場合にはエラーを表示する
                    # 病棟データが何も入力されていないときも処理を中断する
                    # 両者ともエラーメッセージをtrueに設定しなおす
                    df.to_csv(file_path, index=False)
                    # 未登録の名前なら端末の名前リストへ登録する（#323）
                    DropdownHandlers.register_name(page, phName, phName.value)
                    # 保存できたら完了メッセージを表示
                    save_message.content.controls[0].visible = True
                    save_message.content.controls[1].visible = True
                    page.update()
                    # 時間経過後に消す 「csvファイルを保存しました」
                    HideMessageHandler.hide_message(save_message, page)
                except:
                    # 別名で保存し直すと正しいファイル名で保存できていないことに気づけないため、
                    # 保存し直さず、失敗したことをユーザーに知らせる
                    save_error_message.content = ft.Text(f"CSVファイル「{date}{phName.value}.csv」を保存できませんでした。保存先を確認してもう一度保存してください", color="red")
                    page.update()
                    return
            elif (
                not list_am_location_data or not list_pm_location_data
            ):  # 薬剤師名がないとき、病棟データが入力されていないとき,
                # snackbar
                # csvファイルは書き出さずにエラーメッセージのみ表示に再設定する
                require_location.visible = True
                page.update()
            else:  # 薬剤師名が入力されていない時
                require_name.visible = True
                page.update()

