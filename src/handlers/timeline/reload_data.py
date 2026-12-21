import flet as ft
from storage import storage, parse_json_value
from flet import BoxShape
from handlers.timeline.handdrag_will_accept import Add_will_accept
from handlers.timeline.drag_leave import DragLeave
from handlers.timeline.handlers import Handlers
import re
import json
from handlers.timeline.make_popup import MakePopup
from handlers.timeline.task_constants import is_counter_hidden_task, SUMMARY_TASK, SUMMARY_DESTINATIONS
#ドロワーを展開する
#保管しているデータを取得して表示する
#右側にtimeline適用用のボタンを合わせて表示する
class ReloadDataHandler:
    @staticmethod
    def toggle_Reload_Data(
        e,
        page,
        calender,
        drawer,
        columns,
        #delete_buttons,
        draggable_data_for_move,
        comments,
        model_times,
        drag_data,
        comment,
        count_dict,
        phName,
        custumDrawerAm,
        custumDrawerPm,
        phNameList,
        comment_dict,
        draggable_data,
        require_name,
        require_location,
        update_location_data,
        radio_selected_data,
        date,
        total_num_am,
        total_num_pm,
        ):
        import json
        try:
            page.end_drawer = drawer
            page.update()
            # Flet 1.x の show_end_drawer は非同期。run_task で実行する
            page.run_task(page.show_end_drawer)
        except Exception:
            import traceback
            from pathlib import Path
            with open(Path.home() / "daily-report-error.log", "a", encoding="utf-8") as f:
                f.write("ドロワー表示エラー\n")
                f.write(traceback.format_exc())
            raise
        #保存しているデータを読み出す
        #write csv時の保存名：timeline_data
        try:
            load_data = storage.get("timeline_data")
        except:
            load_data = {}
        try:
            dat = parse_json_value(load_data) or {}
        except:
            dat = {}
        #save_data = {"date_phName":dict_data}
        #日付と名前それぞれのデータを取り出す
        #ドロワーには保管されている　key = date_phNameにて表示
        #編集ボタンを追加して、押すと再編集できるように
        
        #date_phName のデータを取り出す
        key = list(dat.keys())
        #keyに基づいてドロワーを作成 reloadDrawer   controls
        #drawer.controls.append(ft.Card(content = ft.Column()))
        
        
        
        drawer.controls[1].content.controls = []
        for i in key:
            drawer.controls[1].content.controls.append(ft.ListTile(
                title = ft.Text(i),
                trailing = ft.IconButton(
                    ft.Icons.EDIT_SQUARE, 
                    on_click = lambda e:ReloadDataHandler.open_saved_data(
                        e=e,
                        page=page,
                        calender=calender,
                        columns=columns,
                        dat=dat,
                        #delete_buttons,
                        draggable_data_for_move=draggable_data_for_move,
                        comments=comments,
                        model_times=model_times,
                        drag_data = drag_data,
                        comment=comment,
                        count_dict=count_dict,
                        phName=phName,
                        custumDrawerAm=custumDrawerAm,
                        custumDrawerPm=custumDrawerPm,
                        phNameList=phNameList,
                        comment_dict=comment_dict,
                        draggable_data=draggable_data,
                        require_name=require_name,
                        require_location=require_location,
                        update_location_data=update_location_data,
                        radio_selected_data=radio_selected_data,
                        date=date,
                        total_num_am=total_num_am,
                        total_num_pm=total_num_pm,
                        ),
                    data = i
                    ),
                data = i,
                ))            
        page.update()
        
    #保存したデータを開いてcolumnに再転記する
    @staticmethod
    def open_saved_data(
        e,
        page,
        calender,
        columns,
        dat,
        #delete_buttons,
        draggable_data_for_move,
        comments,
        model_times,
        drag_data,
        comment,
        count_dict,
        phName,
        custumDrawerAm,
        custumDrawerPm,
        phNameList,
        comment_dict,
        draggable_data,
        require_name,
        require_location,
        update_location_data,
        radio_selected_data,
        date,
        total_num_am,
        total_num_pm,
        ):
        
        #業務調整デフォルト入力オンオフも反映する
        
        #columns = self.columns
        #選択したkeyに該当するデータを取り出す
        selected_key = e.control.data
        load_data = dat[selected_key]
        #取り出したデータの長さに従ってcolumns[0] = data[0] の辞書データにてcontentsを更新していく
        
        len_load_data = len(list(load_data.keys()) ) 
        
        #load dataを編集　最初のtask名は残して、2番目以降はwill_accept
        #willacceptの時は矢印ボタンだけを表示する もしくは続く間はwhileにて継続する
        # matchにて分岐する？
        #前のコンテンツが残っていて、追加される形式となっているので全てクリアしてから追加する
        
        #カレンダーの更新
        #適応に最初のkey
        key_for_reload = list(load_data.keys())[0]
        update_date = load_data[key_for_reload]["date"]
        calender.content = update_date
        calender.data = update_date 
        
        #薬剤師名の再表示
        update_phName = load_data[key_for_reload]["phName"] 
        Handlers.ensure_name_option(phName, update_phName)
        phName.value = update_phName
        
        #name_dateにて紐づける中から取り出す
        load_data_key=f"{update_date}_{update_phName}"
        #病棟単数選択（radiobutton）での再表示,保存データの読み出し
        radio_raw = storage.get("radio_selected_data")
        if radio_raw is None:
            # 保存データなし（初回）→ 空でよい
            load_radio_data={}
        else:
            # 読み込み失敗時はgetから取り直して3回までリトライする
            load_radio_data=None
            for _ in range(3):
                try:
                    load_radio_data=parse_json_value(radio_raw)
                    break
                except:
                    radio_raw = storage.get("radio_selected_data")
            if not isinstance(load_radio_data,dict):
                # それでも読み込めない場合は開く操作を中止し、ユーザーに知らせる
                # Flet 0.28 では page.snack_bar が廃止されたため、
                # SnackBar を生成して page.show_dialog() で表示する（画面更新も page.show_dialog() が行う）
                snack_bar = ft.SnackBar(ft.Text("保存済みの単一選択データが読み込めませんでした。開く操作を中止しました"))
                page.show_dialog(snack_bar)
                return
        
        location_raw = storage.get("location_data")
        if location_raw is None:
            # 保存データなし（初回）→ 空でよい
            load_location_data = {}
        else:
            # 読み込み失敗時はgetから取り直して3回までリトライする
            load_location_data = None
            for _ in range(3):
                try:
                    load_location_data = parse_json_value(location_raw)
                    break
                except:
                    location_raw = storage.get("location_data")
            if not isinstance(load_location_data,dict):
                # それでも読み込めない場合は開く操作を中止し、ユーザーに知らせる
                # Flet 0.28 では page.snack_bar が廃止されたため、
                # SnackBar を生成して page.show_dialog() で表示する（画面更新も page.show_dialog() が行う）
                snack_bar = ft.SnackBar(ft.Text("保存済みの病棟データが読み込めませんでした。開く操作を中止しました"))
                page.show_dialog(snack_bar)
                return
        
        
        for i in range(len_load_data):
            #taskがあれば基づいてcolumns内容を更新するが、will_acceptの場合には矢印ボタンだけを表示する
            key = list(load_data.keys())[i]
            task = load_data[key].get("task","")
            if not isinstance(task,str):
                task = ""
            task = task.strip()
            
            
            if load_data[key]["task"] ==  "will_accept":
                columns[i].content  = ft.DragTarget(
                    group ="timeline_accepted", 
                    content=ft.Column(
                        controls = [
                            ft.Container(
                                content = ft.Icon(ft.Icons.DOUBLE_ARROW,color = "#2D6E7E"),
                                width = 50,
                                height = 50,
                                border_radius = 50,
                                alignment=ft.Alignment.TOP_CENTER,
                            ),
                        ],
                        
                    ),
                    on_accept =lambda e:Handlers.drag_accepted(
                        e=e,
                        page=page,
                        draggable_data_for_move=draggable_data_for_move,
                        columns=columns,
                        comments=comments,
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
                    data={
                            "time": load_data[key]["time"],
                            "num": i,
                            "task": load_data[key]["task"],
                        }
                )
                
            elif task:
                columns[i].content = ft.DragTarget(
                    group  = "timeline",
                    content=ft.Column(
                        controls = [
                            ft.IconButton(
                                icon=ft.Icons.DELETE_OUTLINE,
                                visible=False,
                                icon_size=20,
                                icon_color="red",
                                on_click=lambda e: Handlers.delete_content(
                                    e=e,
                                    page=page,
                                    drag_data=drag_data,
                                    count_dict=count_dict,
                                    comment_dict=comment_dict,
                                    columns=columns,
                                    comments=comments,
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
                                ),
                                data = {
                                    "time": load_data[key]["time"],
                                    "num":i,
                                    "task":load_data[key]["task"],
                                    }
                            ),   
                            ft.Draggable(
                                group = "timeline_accepted",
                                content = ft.Container(
                                    content = ft.Text(load_data[key]["task"],color = "white"),
                                    width = 50,
                                    height = 130,
                                    bgcolor = Handlers.change_color(load_data[key]["task"]),
                                    border_radius=ft.BorderRadius.only(top_left = 5,bottom_left=5),
                                    shape=BoxShape.RECTANGLE,
                                ),
                                data = {
                                    "time": load_data[key]["time"],
                                    "num": i,
                                    "task": load_data[key]["task"],
                                },
                            ),
                            ft.PopupMenuButton(
                                items = MakePopup.add_popup(
                                    time = load_data[key]["time"],update_location_data=update_location_data,
                                    num = i,columns = columns,page = page,
                                    radio_selected_data=radio_selected_data,
                                    date=date,
                                    task=load_data[key]["task"],
                                    comment_dict=comment_dict,
                                    initial_destination=load_data[key]["comment"],
                                ),
                                icon = ft.Icons.MORE_VERT,
                                tooltip = "編集",
                                icon_size = 20,
                                on_open = lambda e:MakePopup.pop_up_reload(e=e,customDrawerAm=custumDrawerAm,customDrawerPm=custumDrawerPm,page=page,
                                                                        load_radio_data=load_radio_data,
                                        load_data_key = load_data_key,#load_radio_dataから該当する保存データを取り出すためのkey
                                        ),
                                data = {
                                    "time": load_data[key]["time"]
                                }
                            ),
                            ft.Container(),
                        ],
                        height = 370,
                        spacing = 0,
                        data = {
                            "time": load_data[key]["time"],
                            "num": i,
                            "task": load_data[key]["task"],
                        }
                    ),
                    data = {
                        "time":load_data[key]["time"],
                        "num":i,
                        "task":load_data[key]["task"],
                    }
                )
                #カウンターデータ0のときには何も表示されない
                #一番左のカラムだけは0でもカウンターが必要になるから、1以上の指定ではなくて、 key の比較
                # move関数とaccepted関数と同じように左のカラムkeyと比較して表示する　update前だからcolumnsに保管されているkeyは使えない
                #load_dataのうち、最初にkeyが出てきた辞書データを取り出してnum countsを取得、更新する
                
                #カウンター内の値も保存データに基づいて更新
                
                #コメントがある場合にはコメントボタンを追加
                match load_data[key]["task"]:
                    case "その他":
                        #columns
                        columns[i].content.content.controls.append(comments[i])
                    # 件数入力不要の業務名、カウンターを非表示にする
                    case task_name if is_counter_hidden_task(task_name):
                        pass
                    #カウンターの再表示
                    case _:
                        columns[i].content.content.controls.append(Handlers.create_counter(load_data[key]["time"],count_dict))
                        if load_data[key]["task"] == SUMMARY_TASK:
                            # 宛先表示の場所（controls[5]）。保存済み宛先があれば表示する
                            destination = load_data[key]["comment"]
                            columns[i].content.content.controls.append(
                                ft.Container(
                                    ft.Text(destination.replace("のサマリー", ""), size=10)
                                    if destination in SUMMARY_DESTINATIONS else None
                                )
                            )
                        #カウンターデータの再表示
                        #１以上の場合には表示する
                        if load_data[key]["count"] >0:
                            columns[i].content.content.controls[4].controls[1].value = load_data[key]["count"]
                            #self.count_dictの初期化
                            time_key = load_data[key]["time"]
                            count_dict[time_key]["count"] = 0
                            #self.count_dict にデータを反映する
                            count_dict[time_key]["count"] = int(load_data[key]["count"])
                
                #radiobuttonでの選択内容は別データにて保管し、ある場合には再表示
                #何も文字が入っていないカラムは初期状態へ
            elif load_data[key]["task"] == "":
                columns[i].content = ft.DragTarget(
                    group="timeline",
                    content=ft.Container(
                        width=50,
                        height=370,
                        bgcolor="#CBDCEB",
                        border_radius=5,
                    ),
                    on_accept=lambda e:Handlers.drag_accepted(
                        e=e,
                        page=page,
                        draggable_data=draggable_data,
                        columns=columns,
                        comments=comments,
                        times=model_times,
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
                        e=e,
                        page=page,
                        columns=columns,
                        drag_data=drag_data,
                    ),
                    on_leave=lambda e:DragLeave.drag_leave(e=e,page=page),
                    data={"time":load_data[key]["time"],"num":i,"task":load_data[key]["task"]},
                )
                
            #辞書データの更新
            #delete contentで使用する辞書データを読み込みデータに合わせて更新する
            #使用辞書：drag_data,comment_dict,count_dict
            drag_data[load_data[key]["time"]] = {"task":load_data[key]["task"]}
            if load_data[key]["comment"]!= "":
                comment_dict[load_data[key]["time"]] = {"comment":load_data[key]["comment"]}
                print(comment_dict)

        
        
        #病棟名の再表示
        #writeにてlocateデータば辞書データと別に保管しておく
        
        am_data = load_location_data.get(load_data_key,{}).get("locate_AM",[])
        pm_data = load_location_data.get(load_data_key,{}).get("locate_PM",[])
        #初期化
        for i in range(len(custumDrawerAm.content.controls)):
            custumDrawerAm.content.controls[i].value = False
        for i in range(len(custumDrawerPm.content.controls)):
            custumDrawerPm.content.controls[i].value = False
        total_num_am["count"]=0
        total_num_pm["count"]=0
        #再表示
        for j in range(len(am_data)):            
            for i in range(len(custumDrawerAm.content.controls)):
                if custumDrawerAm.content.controls[i].label == am_data[j]:
                    custumDrawerAm.content.controls[i].value = True
                    total_num_am["count"]+=1
                else:
                    pass
        
        for j in range(len(pm_data)):
            for i in range(len(custumDrawerPm.content.controls)):
                if custumDrawerPm.content.controls[i].label == pm_data[j]:
                    custumDrawerPm.content.controls[i].value = True
                    total_num_pm["count"]+=1
                else:
                    pass
        
        
        #name_dataにて紐づける中から取り出す
        radio_data=load_radio_data.get(load_data_key,{})
        
        for time_key,data in radio_data.items():
            column_num=data["num"]
            columns[column_num].content.content.controls[3].content=ft.Text(data["radio_select"])
        #名前を入力してくださいの表示は消す
        require_name.visible = False

        #病棟を選択してくださいの表示は消す
        if total_num_am["count"]>0:
            require_location.content.controls[1].title.color="green"
            require_location.content.controls[1].leading=ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE, color="green")
            require_location.content.controls[1].data="true"
        elif total_num_am["count"]==0:
            require_location.content.controls[1].title.color="red"
            require_location.content.controls[1].leading=ft.Icon(ft.Icons.HIGHLIGHT_OFF, color="red")
            require_location.content.controls[1].data="false"
            require_location.content.controls[0].visible =True
            require_location.content.controls[2].visible =True
        
        if total_num_pm["count"]>0:
            require_location.content.controls[2].title.color="green"
            require_location.content.controls[2].leading=ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE, color="green")
            require_location.content.controls[2].data="true"
        elif total_num_pm["count"]==0:
            require_location.content.controls[2].title.color="red"
            require_location.content.controls[2].leading=ft.Icon(ft.Icons.HIGHLIGHT_OFF, color="red")
            require_location.content.controls[2].data="false"
            require_location.content.controls[0].visible =True
            require_location.content.controls[1].visible =True

        if require_location.content.controls[1].data=="true" and require_location.content.controls[2].data=="true":
            require_location.content.controls[0].visible =False
            require_location.content.controls[1].visible =False
            require_location.content.controls[2].visible =False

                

        page.update()
        
        #カラムのgroupを受け取り後の状態に