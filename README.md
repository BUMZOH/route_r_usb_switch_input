# route_r_usb_switch_input

## 概要

ルートアールのUSBスイッチケーブル（RI-SWCB1）を使用し、外部スイッチの操作をPythonで検知するためのサンプルプロジェクトです。

F13キーをグローバルホットキーとして登録することで、他のアプリが最前面にある場合でもスイッチ操作を検知できます。

## 使用環境

- Windows
- Python 3
- RI-SWCB1
- keyboard ライブラリ
- Tkinter（GUI版で使用）

## 事前準備

1. メーカー公式サイトから設定ソフト FootSwitch V6.9.1R を入手する。
2. RI-SWCB1を接続し、特殊キーのF13を割り当てて保存する。
3. Pythonの実行環境にkeyboardをインストールする。

```powershell
pip install keyboard
```

メーカー公式サイト：https://route-r.co.jp/?p=2936

## サンプルプログラム

| ファイル名 | 内容 |
| --- | --- |
| `cli_f13_input.py` | F13入力を検知し、コンソールに「アラーム停止」と表示する。 |
| `gui_f13_input.py` | F13入力を検知し、Tkinterのラベルに「アラーム停止」と表示する。 |

## 実行方法

### CLI版

```powershell
python cli_f13_input.py
```

スイッチを押すたびに「アラーム停止」と表示されます。終了するにはCtrl+Cを押します。

### GUI版

```powershell
python gui_f13_input.py
```

スイッチを押すとラベルに「アラーム停止」と表示されます。「リセット」ボタンで初期表示に戻り、繰り返しテストできます。ウィンドウを閉じると終了します。

GUI版では `queue.Queue()` と `after()` を使用し、別スレッドからの通知をTkinterのメインスレッドで処理しています。

## 注意事項

- このサンプルはアラーム停止を模擬するものであり、実際の警報機器は制御しません。
- 非常停止など、安全に関わる用途には使用しないでください。
