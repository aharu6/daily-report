import flet as ft
from pathlib import Path


def log_drag(message):
    """ドラッグ切り分け用ログを ~/daily-report-error.log に追記する。

    drag_start（パレット側でドラッグ開始）→ drag_will_accept（枠の上に
    来たか、accept の真偽と group）→ drag_accepted（ドロップ受理）の
    どこまで進んだかで、効かない原因の場所を切り分けるための一時的な
    記録。原因が分かったら呼び出しごと削除してよい。
    """
    try:
        with open(Path.home() / "daily-report-error.log", "a", encoding="utf-8") as f:
            f.write(message + "\n")
    except Exception:
        pass


class Add_will_accept:
    @staticmethod
    def drag_will_accept(e,page,columns,drag_data):
        log_drag(
            f"drag_will_accept accept={getattr(e, 'accept', None)} "
            f"group={getattr(e.control, 'group', None)} "
            f"num={e.control.data.get('num') if isinstance(e.control.data, dict) else None}"
        )
        #TrueかFalseで帰ってくるはず
        #Falseならgroup = "timeline"に変更してon_moveを追加する
        #on_moveコンテンツを減らして、・だけにする、data = {"time","task","num"}だけ渡しておく
        #on_acceptにて全てのからむに対して data = {}中身がある場合にのみcolumns.content を更新する
        #Falseの時だけ　 data = {}を渡してcolumnsに・を追加することはできる？
        #data = winllacceptだけ渡してaccept関数にて更新
        #左にドラッグしないようにする
        left_key = columns[e.control.data["num"]-1].content.data["task"]
        if not e.accept:  # Flet 1.x: accept は bool（旧: e.data == 'false'）
            #deleteiconがonになっているときは矢印も表示しない
            #編集できないようにする
            if e.control.group == "timeline":
                match left_key:
                    case "":
                        pass
                    case _:
                        e.control.content = ft.Column(
                            controls=[
                                ft.Draggable(
                                    group = "timeline_accepted",
                                    content = ft.Container(
                                        #keyは受け取れないから後でaccept時に追加する
                                        width  = 50,
                                        height = 50,
                                        border_radius = 50,
                                        #colorもkeyによるのでacceptにて適用する
                                        #右にスライドしたら右矢印、左にドラッグしたら左矢印　コンテンツのみの更新
                                        #コピーの方向は右移動だけに限定する？　データ編集が楽
                                        #右と左それぞれからドラッグされた時バッティングするため
                                        #表示矢印も右矢印だけですむ
                                        content = ft.Icon(ft.Icons.DOUBLE_ARROW,color = "#2D6E7E"),
                                        alignment = ft.Alignment.TOP_CENTER,
                                    ),
                                    data = {
                                        "time":e.control.data["time"],
                                        "num":e.control.data["num"],
                                        "task":"will_accept"
                                    },
                                    )
                            ]
                        )
                        e.control.data["task"] = "will_accept"
                        e.control.on_will_accept = None
                        # e.controlに新しいdrag_accceptを追加する
                        #無理なら先にpage.updateする                        
                        drag_data[e.control.data["time"]] = {"task":"will_accept"}
            elif e.control.group == "delete_toggle":
                pass
        #trueの時（初回ドラッグの時はドラッグ可能であることを示す色をつける）
        elif e.accept:
            e.control.content.border = ft.Border.all(1, "#B6EB7A")
            
        page.update()
