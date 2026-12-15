# RI-SWCB1からのF13キー入力をグローバルホットキーとして検知する。
# スイッチが押されたらラベルに「アラーム停止」と表示する。
# リセットボタンで初期表示に戻し、繰り返しテストできるようにする。
#
# ＜注意事項＞
# 本プログラムはRI-SWCB1の動作確認を目的とした簡易プログラムである。
# F13キーは別スレッドでポーリング監視する。
# 本プログラムでは、その別スレッドからTkinterウィジェットを直接操作する。
# 通常は動作するが、GUIの状態や終了処理のタイミングによっては
# エラーが発生する可能性がある。
# シンプルな直接操作を基本形とし、問題がある場合はv2のQueue方式を検討する。
# 重要なGUIではメインスレッドに操作を集約する方が安全である。

import time
import tkinter as tk
from threading import Thread
from tkinter import ttk

import keyboard


# -----------------------------------------------------------------------------
# メイン処理
# -----------------------------------------------------------------------------
def main():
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
        # ラベルを初期表示に戻す。
        # この処理はTkinterのメインスレッドで実行される。
        lbl_status.config(text="スイッチ入力待機中...")

    # ラベルの右側にリセットボタンを配置する。
    btn_reset = ttk.Button(
        frm_main,
        text="リセット",
        command=reset_alarm,
    )
    btn_reset.pack(side=tk.RIGHT, padx=(10, 0))

    def stop_alarm():
        # F13キーが押されたときに実行される。
        # 監視スレッドからラベルを直接変更する。
        lbl_status.config(text="アラーム停止")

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

    # メインスレッドでGUIのイベントループを開始する。
    root.mainloop()


# このファイルを直接実行した場合のみメイン処理を開始する。
if __name__ == "__main__":
    main()
