# RI-SWCB1からのF13キー入力をグローバルホットキーとして検知する。
# スイッチが押されたらラベルに「アラーム停止」と表示する。
# リセットボタンで初期表示に戻し、繰り返しテストできるようにする。
#
# ＜注意事項＞
# 本プログラムはRI-SWCB1の動作確認を目的とした簡易プログラムである。
# keyboardのコールバックはメインスレッドとは別のスレッドで実行される。
# 本プログラムでは、その別スレッドからTkinterウィジェットを直接操作する。
# 通常は動作するが、GUIの状態や終了処理のタイミングによっては
# エラーが発生する可能性がある。
# 業務用アプリではqueue.Queue()を使用してメインスレッドに通知を渡し、
# メインスレッドからTkinterウィジェットを操作する方法の方が安全である。

import tkinter as tk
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
        # keyboard側の別スレッドからラベルを直接変更する。
        lbl_status.config(text="アラーム停止")

    # F13キーをグローバルホットキーとして登録する。
    # アプリが非アクティブな状態でもF13キーを検知できる。
    hotkey = keyboard.add_hotkey("f13", stop_alarm)

    try:
        # GUIのイベントループを開始する。
        root.mainloop()
    finally:
        # ウィンドウを閉じたらホットキーの登録を解除する。
        keyboard.remove_hotkey(hotkey)


# このファイルを直接実行した場合のみメイン処理を開始する。
if __name__ == "__main__":
    main()