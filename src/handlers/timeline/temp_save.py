#端末に保存するだけのボタンを作成する
#保存したらメッセージを表示する
import json
from storage import storage, parse_json_value
from handlers.timeline.hide_message import HideMessageHandler
from handlers.timeline.dropdown_handlers import DropdownHandlers
from datetime import datetime
class Temp_Save:
    @staticmethod
    async def on_save(*args, **kwargs):
        """一時保存の入口。例外をログに残して画面にも出す。"""
        try:
            await Temp_Save._on_save_impl(*args, **kwargs)
        except Exception:
            import traceback
            from datetime import datetime as _dt
            from pathlib import Path as _Path
            try:
                with open(_Path.home() / "daily-report-error.log", "a", encoding="utf-8") as f:
                    f.write(f"[{_dt.now().isoformat()}] 一時保存エラー\n")
                    f.write(traceback.format_exc())
            except Exception:
                pass
            raise

    @staticmethod
    async def _on_save_impl(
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
        message,
        update_location_data,
        radio_selected_data,
    ):
        if isinstance(select_day.data, str):
            select_day.data = datetime.strptime(select_day.data, "%Y-%m-%d")
            
        date = f"{select_day.data.year}-{select_day.data.month}-{select_day.data.day}"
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
                "PhName": "",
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
        #　taskがある時のみ書き込む
        # AMの場合
        list_am_location_data = []
        for i in range(len(custumDrawerAm.content.controls)):
            if custumDrawerAm.content.controls[i].value == True:
                list_am_location_data.append(custumDrawerAm.content.controls[i].label)
            else:
                None

        for time in data_dict.keys():
            if list_am_location_data is not None:
                if data_dict[time]["locate"] == "AM":
                    if data_dict[time]["task"] != "":
                        data_dict[time]["locate"] = list_am_location_data
                    else:
                        pass
            else:
                None

            # PMの場合
        list_pm_location_data = []
        for i in range(len(custumDrawerPm.content.controls)):
            if custumDrawerPm.content.controls[i].value == True:
                list_pm_location_data.append(custumDrawerPm.content.controls[i].label)
            else:
                None

        for time in data_dict.keys():
            if list_pm_location_data is not None:
                if data_dict[time]["locate"] == "PM":
                    if data_dict[time]["task"] != "":
                        data_dict[time]["locate"] = list_pm_location_data
                    else:
                        pass
            else:
                None
                
        #ラジオボタンでの病棟選択データを反映
        #単数選択時もリスト形式に変換して保存する
        for time in data_dict.keys():
            update_loc_list = []
            if time in update_location_data:
                update_loc_list.append(update_location_data[time])
                data_dict[time]["locate"] = update_loc_list
            else:
                pass

        # phName データの書き込み
        for time in data_dict.keys():
            try:
                data_dict[time]["phName"] = phName.value
            except:
                data_dict[time]["phName"] = ""
        
        #pre_dataにdata_dictを追加
        #形式：日付と名前にて一意に
        #{date_phName}:data_dict} 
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
                message.content.controls[0].visible = False
                message.content.controls[1].value = "保存済みのタイムラインデータが読み込めませんでした。もう一度「一時保存」を押してください"
                message.content.controls[1].color = "red"
                message.content.controls[1].visible = True
                page.update()
                HideMessageHandler.hide_message(message, page)
                return
            save_data[data_key] = data_dict
            
        # その他コメントの書き込み
        for time, comment_data in comment_dict.items():
            if time in data_dict:
                data_dict[time]["comment"] = comment_data["comment"]
        
        #変更後のデータを保管する
        #コメントのデータが入っている？
        #save_client_storageの時はwill_acceptを変換する前の状態にて保存すれば読み込み時に再度変換する必要なく楽かも
        storage.set(
            "timeline_data", json.dumps(save_data, ensure_ascii=False)
            )
        # 未登録の名前なら端末の名前リストへ登録する（#323）
        DropdownHandlers.register_name(page, phName, phName.value)
        
        #locateデータ（全体選択）は別に保管しておく
            #初期ベースの作成
            #紐付けはdate_nameのdata_keyにて共通させる
        pre_old_location_data = storage.get("location_data")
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
                    pre_old_location_data = storage.get("location_data")
            if not isinstance(old_location_data, dict):
                # それでも読み込めない場合は上書きせず、ユーザーに確認と再保存を促す
                message.content.controls[0].visible = False
                message.content.controls[1].value = "保存済みの病棟データが読み込めませんでした。病棟を選択し直して、もう一度「一時保存」を押してください"
                message.content.controls[1].color = "red"
                message.content.controls[1].visible = True
                page.update()
                HideMessageHandler.hide_message(message, page)
                return
            dict_location_data = old_location_data | {data_key: {
                "locate_AM": [],
                "locate_PM": [],
            }}
        dict_location_data[data_key]["locate_AM"] = [
            control.label for control in custumDrawerAm.content.controls if control.value
        ]
        dict_location_data[data_key]["locate_PM"] = [
            control.label for control in custumDrawerPm.content.controls if control.value
        ]
        storage.set(
            "location_data",
            json.dumps(dict_location_data, ensure_ascii=False)
        )
        #radio_selected_dataの保存
        preload = storage.get("radio_selected_data")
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
                    preload = storage.get("radio_selected_data")
            if not isinstance(load_radio_data, dict):
                # それでも読み込めない場合は上書きせず、ユーザーに確認と再保存を促す
                message.content.controls[0].visible = False
                message.content.controls[1].value = "保存済みの単一選択データが読み込めませんでした。選択を確認して、もう一度「一時保存」を押してください"
                message.content.controls[1].color = "red"
                message.content.controls[1].visible = True
                page.update()
                HideMessageHandler.hide_message(message, page)
                return

        # 新規データを追加していくと増えるだけだから、日付データにてフィルタして削除する
        #radio_selected_dataのキーをdate_nameのキーに変更（削除時の挙動と合わせるため）
        selected_data = {data_key:radio_selected_data}
        #新規データを結合
        marge_radio_dict=load_radio_data|selected_data
        storage.set("radio_selected_data", json.dumps(marge_radio_dict, ensure_ascii=False))

                    
        
        # 永続化が終わるまで待ってから完了メッセージを表示する
        # （表示時点で端末への書き込みが済んでいることを保証する）
        await storage.flush()

        #保存できたら完了メッセージを表示
        #メッセージは一定時間経過後に削除
        message.content.controls[0].visible = True
        message.content.controls[1].value = "一時保存が完了しました"
        message.content.controls[1].color = "green"
        message.content.controls[1].visible = True
        page.update()
        HideMessageHandler.hide_message(message,page)

