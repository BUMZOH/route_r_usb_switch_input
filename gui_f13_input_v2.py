# RI-SWCB1からのF13キー入力をグローバルホットキーとして検知する。
# スイッチが押されたらラベルに「アラーム停止」と表示する。
# リセットボタンで初期表示に戻し、繰り返しテストできるようにする。
#
# ＜注意事項・実装方針＞
# F13キーは別スレッドでポーリング監視する。
# v1では別スレッドからTkinterウィジェットを直接操作しているが、
# GUIの状態や終了処理のタイミングによってはエラーが発生する可能性がある。
# 本プログラム（v2）ではqueue.Queue()を使用して通知を受け渡し、
# Tkinterウィジェットの操作をメインスレッドに集約する。
# 直接操作で問題が発生する場合や、GUI操作を安全に集約したい場合に使用する。
# ただし、GUI操作やスレッド間の同期が不要な処理ではキューは必須ではない。

import queue
import time
import tkinter as tk
from threading import Thread
from tkinter import ttk

import keyboard


# -----------------------------------------------------------------------------
# メイン処理
# -----------------------------------------------------------------------------
def main():
    # スレッド間でスイッチ入力を安全に受け渡すためのキューを作成する。
    event_queue = queue.Queue()

    # メインウィンドウを作成する。
    root = tk.Tk()
    root.title("F13スイッチ入力テスト")
    root.geometry("400x150")

    # ラベルとボタンを横並びに配置するためのフレームを作成する。
    frm_main = ttk.Frame(root)
    frm_main.pack(fill=tk.X, expand=True, padx=20)

    # スイッチ入力の状態を表示するラベルを作成する。
    lbl_status = ttk.Label(
        frm_main,
        text="スイッチ入力待機中...",
        font=("Yu Gothic UI", 16),
        anchor="center",
    )
    lbl_status.pack(side=tk.LEFT, fill=tk.X, expand=True)

    def reset_alarm():
        # ボタンの処理はメインスレッドで実行されるため、
        # キューを経由せずにラベルを直接初期化できる。
        lbl_status.config(text="スイッチ入力待機中...")

    # ラベルの右側にリセットボタンを配置する。
    btn_reset = ttk.Button(
        frm_main,
        text="リセット",
        command=reset_alarm,
    )
    btn_reset.pack(side=tk.RIGHT, padx=(10, 0))

    def stop_alarm():
        # F13キーの立ち上がり検知時に監視スレッドから呼び出される。
        # Tkinterを直接操作せず、キューに通知を登録する。
        event_queue.put("アラーム停止")

    def check_queue():
        # メインスレッドでキューに登録された通知を確認する。
        try:
            # 待機せずに通知を1件取り出す。
            message = event_queue.get_nowait()
            # メインスレッドからラベルを更新する。
            lbl_status.config(text=message)

        except queue.Empty:
            # キューが空の場合は何もしない。
            pass

        # 100ミリ秒後に再びキューを確認する。
        root.after(100, check_queue)

    def monitor_hotkey():
        # 前回のキー押下状態を初期化する。
        previous = False

        while True:
            # 現在のF13キーの押下状態を取得する。
            pressed = keyboard.is_pressed("f13")

            # 立ち上がり検知（False → True）。長押しでも1回だけ実行する。
            if pressed and not previous:
                stop_alarm()

            # 今回の状態を次回の判定用に保存する。
            previous = pressed

            # CPU負荷を抑えるため10ms待機する。
            time.sleep(0.01)

    # 別スレッドでキー監視を開始する。
    # daemon=Trueにより、メインプログラム終了時に監視スレッドも終了する。
    thread = Thread(target=monitor_hotkey, daemon=True)
    thread.start()

    # キューの定期確認を開始する。
    root.after(100, check_queue)

    # メインスレッドでGUIのイベントループを開始する。
    root.mainloop()


# このファイルを直接実行した場合のみメイン処理を開始する。
if __name__ == "__main__":
    main()
