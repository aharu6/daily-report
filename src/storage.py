"""端末保存データ（旧 client_storage）の置き換えモジュール。

Flet 1.x では ``page.client_storage`` が廃止され、代わりに
``ft.SharedPreferences`` サービスを使う。ただし SharedPreferences の
メソッドはすべて非同期（await が必要）で、今までの同期的な
``get`` / ``set`` の呼び出し方とは合わない。

そこでこのモジュールでは、起動時に保存済みデータをすべてメモリ上の
キャッシュに読み込んでおき、読み書きはキャッシュに対して同期的に
行う。書き込みは裏側で SharedPreferences へ非同期に永続化する。
呼び出し側は今まで通り::

    from storage import storage

    value = storage.get("timeline_data")
    storage.set("timeline_data", data)
    storage.remove("folder_name")

と書ける。起動時（main の最初）に一度だけ ``await storage.load()``
を呼ぶこと。
"""

import asyncio
import json

import flet as ft


class Storage:
    """SharedPreferences を同期的に使えるようにするキャッシュ層。

    実データはメモリ上の ``_cache`` 辞書に持ち、``set`` / ``remove``
    のたびに SharedPreferences への書き込みをイベントループに
    スケジュールする。永続化が完了する前にアプリを終了すると
    直近の書き込みが失われる可能性があるが、保存操作はユーザーの
    明示的な操作（保存ボタン等）で行われるため、通常は問題にならない。
    """

    def __init__(self):
        # SharedPreferences サービス本体。load() で生成する。
        # サービスは Python 側の参照が無くなると登録解除されるため、
        # このインスタンスが参照を持ち続ける。
        self._prefs = None
        # 保存済みデータのキャッシュ。キーは文字列、値は
        # JSON 化可能なオブジェクト（list / dict / str など）。
        self._cache = {}
        # 永続化待ちのタスク。flush() で完了を待つために保持する。
        self._pending = set()

    async def load(self):
        """保存済みデータをすべてキャッシュに読み込む。

        アプリ起動時に一度だけ呼ぶ。キーの一覧を取得してから
        1件ずつ値を読む。
        """
        self._prefs = ft.SharedPreferences()
        # get_keys は key_prefix が必須。全キーを読むので空文字を渡す
        keys = await self._prefs.get_keys("")
        for key in keys:
            self._cache[key] = self._decode(await self._prefs.get(key))

    def get(self, key):
        """キーに対応する値を返す。無ければ None。

        旧 client_storage.get と同じ挙動（存在しないキーは None）。
        """
        return self._cache.get(key)

    def set(self, key, value):
        """値をキャッシュに保存し、永続化をスケジュールする。"""
        self._cache[key] = value
        self._schedule(self._prefs.set(key, self._encode(value)))

    # SharedPreferences が保存できるのは str / int / float / bool /
    # list[str] だけ。旧 client_storage は dict や list[dict] も
    # そのまま保存できたため、ここでは全値を JSON 文字列化して
    # マーカー付きで保存し、読み込み時に元の型へ戻す。
    _MARKER = "__json__:"

    @classmethod
    def _encode(cls, value):
        return cls._MARKER + json.dumps(value, ensure_ascii=False)

    @classmethod
    def _decode(cls, value):
        # マーカーの無い値は旧 client_storage 時代のデータなので
        # そのまま返す（JSON 文字列や list[str] など）
        if isinstance(value, str) and value.startswith(cls._MARKER):
            try:
                return json.loads(value[len(cls._MARKER):])
            except json.JSONDecodeError:
                return value
        return value

    def remove(self, key):
        """キーをキャッシュから消し、永続化側の削除もスケジュールする。"""
        self._cache.pop(key, None)
        self._schedule(self._prefs.remove(key))

    def _schedule(self, coro):
        """非同期の永続化処理をイベントループに登録する。

        ハンドラはイベントループ上で動くため通常はそのまま
        create_task できる。ループ外から呼ばれた場合は
        永続化できないので、コルーチンを閉じて警告を出す
        （キャッシュには残るため、そのセッション内では読める）。
        """
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None
        if loop is not None:
            task = loop.create_task(self._persist(coro))
            self._pending.add(task)
            task.add_done_callback(self._pending.discard)
        else:
            coro.close()
            print("storage: イベントループ外のため永続化をスキップしました")

    async def flush(self):
        """永続化待ちの書き込みがすべて終わるまで待つ。

        保存ボタンの完了メッセージを出す前に呼ぶことで、
        「保存完了」と表示された時点でデータが端末に書き込まれて
        いることを保証する。
        """
        while self._pending:
            await asyncio.gather(*list(self._pending), return_exceptions=True)

    async def _persist(self, coro):
        """永続化を実行し、失敗してもアプリを落とさない。"""
        try:
            await coro
        except Exception as e:
            print(f"storage: 永続化に失敗しました: {e}")


# アプリ全体で共有する唯一のインスタンス。
storage = Storage()


def parse_json_value(value):
    """保存値を JSON としてほどく。二重に文字列化されていても dict/list に戻す。"""
    result = value
    while isinstance(result, str):
        try:
            result = json.loads(result)
        except Exception:
            break
    return result
