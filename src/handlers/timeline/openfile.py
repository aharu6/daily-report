import flet as ft
import pandas as pd
from flet import BoxShape
import re
from handlers.timeline.handlers import Handlers
import json
from handlers.timeline.make_popup import MakePopup
from handlers.timeline.task_constants import is_counter_hidden_task, SUMMARY_TASK, SUMMARY_DESTINATIONS
from handlers.timeline.handdrag_will_accept import Add_will_accept, log_drag
from handlers.timeline.drag_leave import DragLeave
#csvファイル読み込みハンドラ
class Openfile:
    def __init__(self):
        pass
    
    
    @staticmethod
    def file_picker_result(e:ft.FilePickerResultEvent,page,
                        calender,drawer,draggable_data_for_move,
                        comments,model_times,drag_data,comment,columns,
                        count_dict,phName,custumDrawerAm,custumDrawerPm,
                        phNameList,comment_dict,draggable_data,require_name,
                        require_location,update_location_data,
                        radio_selected_data,date,total_num_am,total_num_pm,):
        try:
            log_drag(f"csv_load_start path={e.files[0].path}")
            csv_file = pd.read_csv(e.files[0].path, keep_default_na=False)
            # 読み込み前に既存のタイムラインデータをクリアする
            # （残したまま読み込むと、CSVに無い時間帯へ前のデータが残る）
            drag_data.clear()
            comment_dict.clear()
            update_location_data.clear()
            radio_selected_data.clear()
            for count_entry in count_dict.values():
                count_entry["count"] = 0
            #csvfileのクリーニング
            y = csv_file["task"]
            csv_file["task_counts"] = y.groupby((y != y.shift()).cumsum()).cumcount()#同じタスクが複数行にわたっているとき、最初の行以外を判別するための列
            z = csv_file["count"]
            csv_file["count_counts"] = z.groupby((z != z.shift()).cumsum()).cumcount() + 1#同じ件数が複数行にわたっているとき、最初の行以外を判別するための列
            #読み込んだファイル内容を元にcolumnへ再転記する
            len_load_data = csv_file.index.size
            for i in range(len_load_data):
                if csv_file.at[i,"task_counts"]>=1 and csv_file.at[i,"count_counts"]>=1 and csv_file.at[i,"task"] != "":#同じタスクが複数行にわたっているとき、最初の行以外はドラッグできないようにする
                    print(f"{csv_file.at[i,'time']}のタスクが複数行にわたっているため、ドラッグできないようにします")#デバック用
                    columns[i].content = ft.DragTarget(
                        group="timeline_accepted",
                        content = ft.Column(
                            controls=[
                                ft.Container(
                                    content=ft.Icon(ft.Icons.DOUBLE_ARROW,color="#2D6E7E"),
                                    width=50,
                                    height=50,
                                    border_radius=50,
                                    alignment=ft.Alignment.TOP_CENTER,
                                )
                            ]
                        ),
                        on_accept=lambda e:Handlers.drag_accepted(
                            e=e,
                            page=page,
                            draggable_data_for_move=draggable_data_for_move,
                            columns=columns,
                            times=model_times,
                            drag_data=drag_data,
                            comment=comment,
                            count_dict=count_dict,
                            phNameList=phNameList,
                            phName=phName,
                            comment_dict=comment_dict,
                            draggable_data=draggable_data,
                            customDrawerAm=custumDrawerAm,
                            customDrawerPm=custumDrawerPm,
                            update_location_data=update_location_data,
                            radio_selected_data=radio_selected_data,
                            date=date,
                        ),
                        on_will_accept=lambda e:Add_will_accept.drag_will_accept(
                            e=e,
                            page=page,
                            columns=columns,
                            drag_data=drag_data,
                        ),
                        on_leave=lambda e:DragLeave.drag_leave(e=e,page=page),
                        data = {
                            "time":csv_file.at[i,"time"],
                            "num":i,
                            "task":"will_accept"
                        }
                    )

                elif isinstance(csv_file.at[i,"task"],str) and re.search(r'.+', csv_file.at[i,"task"])and csv_file.at[i,"task_counts"]==0:#タスクが空でないとき、かつ同じタスクが複数行にわたっていないとき
                    columns[i].content = ft.DragTarget(
                        group="timeline",
                        content = ft.Column(
                            controls=[
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    visible=False,
                                    icon_size=20,
                                    icon_color="red",
                                    on_click = lambda e:Handlers.delete_content(
                                        e=e,
                                        page=page,
                                        drag_data=drag_data,
                                        count_dict=count_dict,
                                        comment_dict=comment_dict,
                                        columns=columns,
                                        times=model_times,
                                        draggable_data=draggable_data,
                                        comment=comment,
                                        phNameList=phNameList,
                                        phName=phName,
                                        draggable_data_for_move=draggable_data_for_move,
                                        update_location_data=update_location_data,
                                        customDrawerAm=custumDrawerAm,
                                        customDrawerPm=custumDrawerPm,
                                        radio_selected_data=radio_selected_data,
                                        date=date,
                                        comments=comments,
                                    ),
                                    data = {
                                        "time":csv_file.at[i,"time"],
                                        "num":i,
                                        "task":csv_file.at[i,"task"],
                                    },
                                ),
                                ft.Draggable(
                                    group = "timeline_accepted",
                                    content = ft.Container(
                                        content = ft.Text(csv_file.at[i,"task"],color = "white"),
                                        width = 50,
                                        height = 130,
                                        bgcolor = Handlers.change_color(csv_file.at[i,"task"]),
                                        border_radius = ft.BorderRadius.only(top_left = 5,bottom_left = 5),
                                        shape =BoxShape.RECTANGLE,
                                    ),
                                    data = {
                                        "time":csv_file.at[i,"time"],
                                        "num":i,
                                        "task":csv_file.at[i,"task"],
                                    },
                                ),
                                ft.PopupMenuButton(
                                    items = MakePopup.add_popup(
                                        time = csv_file.at[i,"time"],update_location_data=update_location_data,
                                        num = i,columns = columns,page=page,
                                        radio_selected_data = radio_selected_data,date=date,
                                        task=csv_file.at[i,"task"],
                                        comment_dict=comment_dict,
                                        initial_destination=csv_file.at[i,"comment"],
                                    ),
                                    icon = ft.Icons.MORE_VERT,
                                    tooltip = "編集",
                                    icon_size = 20,
                                    on_open = lambda e:MakePopup.pop_up_reload(
                                        e=e,customDrawerAm =custumDrawerAm,
                                        customDrawerPm = custumDrawerPm,page = page
                                        ),
                                    data={
                                        "time":csv_file.at[i,"time"],
                                    }
                                ),
                                ft.Container(),
                            ],
                            height = 370,
                            spacing = 0,
                            data = {
                                "time":csv_file.at[i,"time"],
                                "num":i,
                                "task":csv_file.at[i,"task"],
                            }
                        ),
                        data = {
                            "time":csv_file.at[i,"time"],
                            "num":i,
                            "task":csv_file.at[i,"task"],
                        }
                    )
                
                    #データ内容に基づくカスタム
                    match csv_file.at[i,"task"]:
                        case "その他":
                            columns[i].content.content.controls.append(comments[i])
                        # 件数入力不要の業務名、カウンターを非表示にする
                        case task_name if is_counter_hidden_task(task_name):
                            pass
                        #カウンターの再表示
                        case _:
                            columns[i].content.content.controls.append(Handlers.create_counter(e= csv_file.at[i,"time"],count_dict=count_dict))
                            if csv_file.at[i,"task"] == SUMMARY_TASK:
                                # 宛先表示の場所（controls[5]）。保存済み宛先があれば表示する
                                destination = csv_file.at[i,"comment"]
                                columns[i].content.content.controls.append(
                                    ft.Container(
                                        ft.Text(destination.replace("のサマリー", ""), size=10)
                                        if destination in SUMMARY_DESTINATIONS else None
                                    )
                                )
                            #カウンターデータの再表示
                            #1以上の場合には表示する
                            if csv_file.at[i,"count"] > 0:
                                columns[i].content.content.controls[4].controls[1].value = csv_file.at[i,"count"]
                                #self.count_dictの初期化
                                count_dict[csv_file.at[i,"time"]]["count"] = 0
                                #self.count_dict にデータを反映する
                                count_dict[csv_file.at[i,"time"]]["count"] = int(csv_file.at[i,"count"])
                        
                #何も文字が入っていないカラムは初期状態へ
                # keep_default_na=False のため空欄は "" になる（NaNではない）
                elif csv_file.at[i,"task"] == "" or pd.isna(csv_file.at[i,"task"]):
                    columns[i].content = ft.DragTarget(
                        group  = "timeline",
                        content = ft.Container(
                            width=50,
                            height=370,
                            bgcolor = "#CBDCEB",
                            border_radius=5,
                        ),
                        on_accept=lambda e:Handlers.drag_accepted(
                            e = e,
                            page = page,
                            draggable_data=draggable_data,
                            columns=columns,
                            comments=comments,
                            times = model_times,
                            drag_data=drag_data,
                            comment=comment,
                            count_dict=count_dict,
                            phNameList=phNameList,
                            phName=phName,
                            comment_dict=comment_dict,
                            draggable_data_for_move=draggable_data_for_move,
                            customDrawerAm=custumDrawerAm,
                            customDrawerPm=custumDrawerPm,
                            update_location_data=update_location_data,
                            radio_selected_data=radio_selected_data,
                            date=date,
                        ),
                        on_will_accept=lambda e:Add_will_accept.drag_will_accept(
                            e=e,page=page,
                            columns=columns,
                            drag_data = drag_data,
                        ),
                        on_leave=lambda e:DragLeave.drag_leave(e=e,page=page),
                        data = {"time":csv_file.at[i,"time"],"num":i,"task":csv_file.at[i,"task"]},
                    )
                #辞書データの更新
                #delete content で使用する辞書で０たを読み込みデータに合わせて更新する
                #使用辞書:drag_data,comment_dict,count_dict
                drag_data[csv_file.at[i,"time"]] = {"task":csv_file.at[i,"task"]}
                if csv_file.at[i,"comment"] !="NaN":
                    comment_dict[csv_file.at[i,"time"]] = {"comment":csv_file.at[i,"comment"]}            
            #カレンダーの更新
            update_date = csv_file["date"].unique()[0]
            calender.content = update_date
            calender.data = update_date

            #薬剤師名の再表示
            update_phName = csv_file["phName"].unique()[0]
            Handlers.ensure_name_option(phName, update_phName)
            phName.value = update_phName

            #病棟名の再表示
            #読み込んだcsv_fileにam,pmの区別をつける
            from models.models import DataModel
            am_data = DataModel.amTime(self=None)
            pm_data = DataModel.pmTime(self=None)
            
            # "am_or_pm"列を追加
            csv_file["am_or_pm"] = csv_file["time"].apply(
                lambda x: "AM" if x in am_data else ("PM" if x in pm_data else "")
            )


            #初期化
            total_num_am["count"] = 0
            total_num_pm["count"] = 0
            
            for i in range(len(custumDrawerAm.content.controls)):
                custumDrawerAm.content.controls[i].value = False
            for i in range(len(custumDrawerPm.content.controls)):
                custumDrawerPm.content.controls[i].value = False
                
            def parse_location_data(data):
                if pd.isna(data) or data in [None,"", "[]"]:
                    return []
                if isinstance(data,list):
                    return [str(x) for x in data if str(x).strip()]
                if isinstance(data,str):
                    try:
                        parsed = json.loads(data.replace("'", '"'))
                        if isinstance(parsed,list):
                            return [str(x) for x in parsed if str(x).strip()]
                        elif parsed:
                            return [str(parsed)]
                    except Exception:
                        cleaned = data.strip().strip("'\"")
                        if cleaned and cleaned.lower() != "nan":
                            return [cleaned]
                return []
            
            csv_file["parsed_locate"]  = csv_file["locate"].apply(parse_location_data)
            #AM/PM全体のチェック復元用
            am_reload_data = csv_file[csv_file["am_or_pm"] == "AM"]["parsed_locate"].tolist()
            am_reload_list = []
            for i in am_reload_data:
                am_reload_list.extend(i)
            am_reload_list = list(dict.fromkeys(am_reload_list))
            #1病棟のみの選択の時にはradio buttonの再表示を行う
            if len(am_reload_list)>1:
                for i in range(0,16):
                    split_data = []
                    dat = csv_file.at[i, "locate"]
                    time = csv_file.at[i, "time"]
                    if dat and dat != '[]':
                        try:
                            if isinstance(dat,str):
                                dat_cleaned = dat.replace("'", '"')
                                split_data = json.loads(dat_cleaned)
                            else:
                                split_data = dat
                        except json.JSONDecodeError as e:
                            print(f"JSON decode error for data: {dat} - {e}")

                    if len(split_data) ==1 :
                        target = columns[i].content                        
                        if(isinstance(target,ft.DragTarget)and isinstance(target.content,ft.Column) and len(target.content.controls)>3):
                            target.content.controls[3].content = ft.Text(split_data)
                        
            pm_reload_data = csv_file[csv_file["am_or_pm"] == "PM"]["parsed_locate"].tolist()
            pm_reload_list = []
            for i in pm_reload_data:
                pm_reload_list.extend(i)
            pm_reload_list = list(dict.fromkeys(pm_reload_list))
            
            #時間ごとの単独病棟を復元
            for i in range(len_load_data):
                split_data = csv_file.at[i, "parsed_locate"]
                time = csv_file.at[i, "time"]
                
                
                if len(split_data) == 1:
                    selected_location = split_data[0]

                    if isinstance(columns[i].content.content,ft.Column) and len(columns[i].content.content.controls)>3:
                        columns[i].content.content.controls[3].content = ft.Text(selected_location)
                        
                    update_location_data[time] = selected_location
                    radio_selected_data[time] = {
                        "date":update_date,
                        "time":time,
                        "num":i,
                        "radio_select":selected_location,
                    }
            #Am病棟全体を復元,初期化済み
            #TODO:taskがある時間帯のみ病棟情報を反映する
            for loc in am_reload_list:
                for j in range(len(custumDrawerAm.content.controls)):
                    if custumDrawerAm.content.controls[j].label == loc:
                        custumDrawerAm.content.controls[j].value = True
                        total_num_am["count"] +=1
                    else:
                        pass
            
            #PM
            for i in pm_reload_list:
                for j in range(len(custumDrawerPm.content.controls)):
                    if custumDrawerPm.content.controls[j].label == i:
                        custumDrawerPm.content.controls[j].value = True
                        total_num_pm["count"] +=1
                    else:
                        pass
            
            #病棟単数選択(radiobutton)の再表示
            #複数病棟を選択しているうち、書き出しデータが１のみの場合に再表示をおこなう
            
            #名前を入力してくださいの表示は消す
            require_name.visible = False

            #病棟を選択してくださいの表示は消す
            if total_num_am["count"] >0 and total_num_pm["count"] >0:#AM,PM両方とも複数病棟が選択されている場合には全ての表示を消す
                #am
                require_location.content.controls[1].title.color = "green"
                require_location.content.controls[1].leading = ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE,color="green")
                require_location.content.controls[1].data = "true"
                require_location.content.controls[1].visible =False
                #pm
                require_location.content.controls[2].title.color = "green"
                require_location.content.controls[2].leading = ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE,color="green")
                require_location.content.controls[2].data = "true"
                require_location.content.controls[2].visible =False

                #病棟を選択してくださいの表示は消す
                require_location.content.controls[0].visible =False

            elif total_num_am["count"] ==0 and total_num_pm["count"] > 0:#AMの病棟が選択されていない、PMは複数病棟が選択されている場合
                print("amの病棟が選択されていません")
                #am　            
                require_location.content.controls[1].title.color = "red"
                require_location.content.controls[1].leading = ft.Icon(ft.Icons.HIGHLIGHT_OFF,color="red")
                require_location.content.controls[1].data = "false"
                require_location.content.controls[0].visible =True
                require_location.content.controls[1].visible =True
                #pmの表示のみ消す
                require_location.content.controls[2].data = "true"
                require_location.content.controls[2].visible =False
            elif total_num_pm["count"] ==0 and total_num_am["count"] > 0:#PMの病棟が選択されていない、AMは複数病棟が選択されている場合
                #am 
                require_location.content.controls[1].data = "true"
                #pm
                require_location.content.controls[2].title.color = "red"
                require_location.content.controls[2].leading = ft.Icon(ft.Icons.HIGHLIGHT_OFF,color="red")
                require_location.content.controls[2].data = "false"
                require_location.content.controls[0].visible =True
                require_location.content.controls[1].visible =False
                #pmの表示のみ消す
                require_location.content.controls[2].visible =True
            
            elif total_num_am["count"] ==0 and total_num_pm["count"] == 0:#AM,PM両方とも複数病棟が選択されていない場合
                #am
                require_location.content.controls[1].title.color = "red"
                require_location.content.controls[1].leading = ft.Icon(ft.Icons.HIGHLIGHT_OFF,color="red")
                require_location.content.controls[1].data = "false"
                #pm
                require_location.content.controls[2].title.color = "red"
                require_location.content.controls[2].leading = ft.Icon(ft.Icons.HIGHLIGHT_OFF,color="red")
                require_location.content.controls[2].data = "false"
                require_location.content.controls[0].visible =True
                require_location.content.controls[1].visible =True
                require_location.content.controls[2].visible =True
            
            page.update()
            log_drag("csv_load_done")
        except Exception as ex:
            print(f"Error reading CSV file: {ex}")
            import traceback
            log_drag("csv_load_error\n" + traceback.format_exc())
            traceback.print_exc()