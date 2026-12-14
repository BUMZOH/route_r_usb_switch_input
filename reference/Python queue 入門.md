# Python queue 入門 ― 基礎からスレッド間通信、Tkinterへの応用まで

## はじめに

本教材の目的は、`queue.Queue()` の使い方だけでなく、なぜ必要なのかを理解することである。Python標準ライブラリを中心に、短いサンプルから段階的に学ぶ。最後にF13キー入力をTkinterへ伝える方法を扱う。

学習時間の目安：基礎30分、スレッド編45分、GUI編45分。各コードは別々の `.py` ファイルに保存して実行する。Python 3を前提とし、F13の実習のみ外部ライブラリ `keyboard` が必要となる。

## 第1章 queueとは何か

queue（キュー）は待ち行列を意味する。スーパーのレジでは、先に並んだ人から順に会計する。Pythonの `queue.Queue` も同様に、登録されたデータを順番に取り出すための仕組みである。

重要なのは、データを渡す側と受け取る側が同じタイミングで動作する必要がないことである。受け取る側が忙しくても、渡す側はキューにデータを預けられる（容量に空きがある場合）。

```text
データを作る側                 データを使う側
 Producer                      Consumer
    |                              ^
    | put()                        | get()
    v                              |
    +--------+--------+--------+---+
    | 新しい |        | 古い   |
    +--------+--------+--------+
             queue.Queue
```

例えば工場の検査設備から異常通知が次々と届く場合、通知をキューに預け、画面表示側が順番に取り出すことができる。キュー自身が通知を処理するわけではない。処理するコードは別途必要である。

## 第2章 FIFO（先入れ先出し）

FIFOは First In, First Out の略である。A、B、Cの順番で登録した場合、A、B、Cの順番で取り出す。

```text
操作          キューの中身（左が出口）    取り出した値
put(A)        [A]                         -
put(B)        [A, B]                      -
put(C)        [A, B, C]                   -
get()         [B, C]                      A
get()         [C]                         B
get()         []                          C
```

取り出したデータはキューからなくなる。閲覧するだけの操作ではない。複数のスレッドが取り出す場合、取り出し順はFIFOでも、処理完了順は一致するとは限らない。

## 第3章 queueの基本操作

### 実習1：01_queue_basic.py

```python
import queue


def main():
    q = queue.Queue()

    q.put("A")
    q.put("B")
    q.put("C")

    print("データ数:", q.qsize())
    print(q.get())
    print(q.get())
    print(q.get())
    print("データ数:", q.qsize())


if __name__ == "__main__":
    main()
```

実行結果：

```text
データ数: 3
A
B
C
データ数: 0
```

`import queue` はモジュールの読み込み、`queue.Queue()` はキューオブジェクトの生成である。`q` はそのオブジェクトを参照する変数である。`put()` は登録、`get()` は取り出しを意味する。

| メソッド | 役割 |
|---|---|
| `put(data)` | データを登録する |
| `get()` | データを取り出す。空なら待つ |
| `get_nowait()` | 待たずに取り出す。空なら例外 |
| `qsize()` | おおよその登録件数 |
| `empty()` | 空かどうかを確認 |
| `full()` | 容量上限に達しているか確認 |

文字列だけでなく整数、タプル、辞書なども登録できる。

```python
import queue

q = queue.Queue()
q.put({"machine_no": 413, "alarm": "寸法異常"})
data = q.get()
print(data["machine_no"])
print(data["alarm"])
```

キューはオブジェクトを自動でコピーしない。登録後に同じ辞書を別スレッドで変更すると競合する可能性がある。変更しないデータを渡すか、必要に応じてコピーする。

## 第4章 ブロッキングとノンブロッキング

### 4.1 get() は空の場合に待機する

ブロッキングとは、処理が完了できる条件が整うまで呼び出し元が待つことをいう。

実習2：02_queue_blocking.py

```python
import queue


def main():
    q = queue.Queue()
    q.put("A")
    print(q.get())
    print("2回目のgetを開始")
    print(q.get())
    print("終了")


if __name__ == "__main__":
    main()
```

2回目の `get()` で待機する。エラーもNoneも返らない。この例ではデータを追加する処理が存在しないため、自動的には終了しない。実習はターミナルから実行し、Ctrl+Cで中断する。

### 4.2 get_nowait() は待機しない

実習3：03_queue_nowait.py

```python
import queue


def main():
    q = queue.Queue()
    q.put("A")

    for _ in range(2):
        try:
            data = q.get_nowait()
            print(data)
        except queue.Empty:
            print("キューが空です")

    print("終了")


if __name__ == "__main__":
    main()
```

```text
A
キューが空です
終了
```

`queue.Empty` は空のキューから待たずに取り出そうとしたことを示す例外クラスである。`try` 内で例外が発生すると `except` に移る。GUIの定期確認では空であることは正常な状態なので、`except queue.Empty: pass` とすることが多い。

### 4.3 タイムアウト

```python
import queue

q = queue.Queue()
try:
    data = q.get(timeout=2)
except queue.Empty:
    print("2秒以内にデータが届きませんでした")
```

| 操作 | 空の場合 |
|---|---|
| `get()` | データが入るまで待つ |
| `get_nowait()` | 直ちに `queue.Empty` |
| `get(block=False)` | `get_nowait()` と同等 |
| `get(timeout=2)` | 最大約2秒待ち、空なら `queue.Empty` |

GUIのメインスレッドでは、長い待機を避ける必要がある。

## 第5章 リストとqueueの違い

リストでもFIFOを実現できる。

```python
data = []
data.append("A")
data.append("B")
print(data.pop(0))
print(data.pop(0))
```

| 項目 | list | queue.Queue |
|---|---|---|
| FIFO | append/pop(0)で実現 | 標準動作 |
| 空の場合 | popでIndexError | 待機またはEmpty |
| スレッド間の同期 | 複合操作などは自分で設計 | put/getに同期機構がある |
| 容量制限と待機 | 自分で実装 | maxsizeで指定可能 |
| 先頭の取り出し | 要素の移動が必要 | FIFOに適した内部構造 |

単一スレッドで単にFIFOが必要なら `collections.deque` も有力である。`append()` と `popleft()` が使える。queueの強みは単なる入れ物ではなく、スレッド間で安全にデータを渡すための同期機構を備えることである。

## 第6章 スレッドの基礎知識

通常のプログラムはメインスレッドで順番に処理する。別スレッドを作ると、メイン処理とは独立して処理を進められる。I/O待ちやイベント監視に便利である。ただしCPU処理が必ず並列に高速化されるという意味ではない。

実習4：04_thread_basic.py

```python
import threading
import time


def worker():
    for i in range(3):
        print("サブ:", i)
        time.sleep(1)


def main():
    thread = threading.Thread(target=worker)
    thread.start()

    for i in range(3):
        print("メイン:", i)
        time.sleep(0.5)

    thread.join()
    print("終了")


if __name__ == "__main__":
    main()
```

`Thread(target=worker)` はスレッドの準備、`start()` は開始、`join()` はそのスレッドが終了するまで待つ操作である。`target=worker()` と書くと関数をその場で呼んでしまうため注意する。表示順は実行ごとに変わり得る。

スレッド同士は同じプロセスのメモリを共有する。そのため同じキューを引数で渡して利用できる。

## 第7章 スレッド間でのデータの受け渡し

### 実習5：05_queue_thread.py

```python
import queue
import threading
import time


def producer(q):
    for i in range(1, 4):
        time.sleep(1)
        q.put(i)
        print("登録:", i)

    q.put(None)


def main():
    q = queue.Queue()
    thread = threading.Thread(target=producer, args=(q,))
    thread.start()

    while True:
        data = q.get()
        if data is None:
            break
        print("受信:", data)

    thread.join()
    print("終了")


if __name__ == "__main__":
    main()
```

実行結果の一例：

```text
登録: 1
受信: 1
登録: 2
受信: 2
登録: 3
受信: 3
終了
```

`args=(q,)` は引数が1個のタプルである。末尾のカンマが必要。producerは1秒ごとにデータを登録し、メインスレッドは `get()` で到着を待つ。登録と受信のprint順はスケジューリングによって前後することがある。

最後のNoneは終了を伝えるための特別なデータ（センチネル）である。queueがNoneを特別扱いするわけではない。本例では通常データが整数なのでNoneを終了の合図に選んだ。

### 実習6：06_queue_buffer.py

```python
import queue
import threading
import time


def producer(q):
    for i in range(1, 6):
        q.put(i)
        print("登録:", i)
        time.sleep(0.1)
    q.put(None)


def main():
    q = queue.Queue()
    thread = threading.Thread(target=producer, args=(q,))
    thread.start()

    while True:
        data = q.get()
        if data is None:
            break
        time.sleep(0.5)
        print("処理完了:", data)

    thread.join()


if __name__ == "__main__":
    main()
```

登録側は0.1秒間隔、処理側は0.5秒かかる。処理が間に合わないデータはキューに蓄積される。単一の共有変数に最新値だけを書き込む方式では、中間の通知が上書きされる可能性がある。キューは受信したイベントを順番に保持できる。ただし入力速度が処理速度を長時間上回ると、メモリ消費や遅延が増える。

## 第8章 排他制御とスレッドセーフ

排他制御とは、共有データを扱う重要な処理に複数のスレッドが同時に入り込まないようにする仕組みである。

例えば、共有リストに1件だけデータがある場合を考える。

```text
スレッドA: リストが空でないと確認
スレッドB: リストが空でないと確認
スレッドA: 1件取り出す
スレッドB: 取り出そうとする → 空なので失敗
```

確認と取り出しが別操作であることが問題となる。queueでも次の書き方は同じ競合を起こし得る。

```python
if not q.empty():
    data = q.get_nowait()
```

推奨する書き方：

```python
try:
    data = q.get_nowait()
except queue.Empty:
    pass
```

`Queue` は内部のロックと条件変数によって登録・取り出し・待機・通知を調整する。通常のput/getのために利用者が別途ロックを用意する必要はない。これをスレッドセーフな操作という。ただし、キューに入れた可変オブジェクトの変更や、複数の操作を組み合わせた処理全体まで自動的に安全になるわけではない。

`qsize()` や `empty()` は観察・デバッグには便利だが、他スレッドが直後に状態を変更するため、取り出し成功の保証には使えない。

## 第9章 Tkinterとqueueの組み合わせ

Tkinterはメインループでボタン操作、画面描画などのイベントを処理する。メインスレッドで空のキューに `get()` を実行すると、イベント処理が止まり、画面が反応しなくなる可能性がある。

そこで `root.after()` と `get_nowait()` を組み合わせる。

```text
サブスレッド                メインスレッド
    |                       Tkinter mainloop
    | put()                      |
    v                            | after(100, ...)
 [ queue ] -- get_nowait() ----> |
                                 v
                           ラベルの更新
```

実習7：07_queue_tkinter.py（外部ライブラリ不要）

```python
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk


def producer(q):
    for i in range(1, 6):
        time.sleep(1)
        q.put(f"データ {i}")


def main():
    q = queue.Queue()
    root = tk.Tk()
    root.title("queue学習")
    root.geometry("400x150")

    lbl_status = ttk.Label(root, text="待機中")
    lbl_status.pack(pady=20)

    def check_queue():
        try:
            data = q.get_nowait()
            lbl_status.config(text=data)
        except queue.Empty:
            pass

        root.after(100, check_queue)

    thread = threading.Thread(target=producer, args=(q,), daemon=True)
    thread.start()
    root.after(100, check_queue)
    root.mainloop()


if __name__ == "__main__":
    main()
```

1秒ごとにラベルがデータ1〜5へ変化する。サブスレッドはキューに文字列を登録するだけで、画面操作を行わない。

`root.after(100, check_queue)` は約100ミリ秒後に関数を実行するよう予約する。100ミリ秒間メインスレッドを停止させる命令ではない。関数の末尾で次回を予約することで定期確認を実現する。実際の間隔はメインループの負荷にも左右される。

本例は1回につき1件処理する。単純で理解しやすいが、毎秒約10件を超える入力が続くと滞留する可能性がある。大量入力では1回の処理件数を制限しながら複数件処理する方法も検討する。

`daemon=True` はメイン処理終了時にこの学習用スレッドがプロセス終了を妨げないようにする指定である。重要なファイル保存や設備通信を行う実運用スレッドでは、停止イベントやjoinによる正常終了を設計する。

## 第10章 F13キー入力アプリへの応用

`keyboard.add_hotkey()` のコールバックはGUIのメインスレッドとは別のスレッドで実行される。そこで直接Tkinterを操作するのではなく、queueを介してGUIへ通知する。

Tkinterの他スレッドからの呼び出しが常に失敗するわけではない。Tcl/Tkの構成によってはメインスレッドへ処理が転送されるが、イベントループの状態や終了時のタイミングなどに依存する。GUI操作をメインスレッドに集約する方針は、こうした依存を減らす。

実習8：08_queue_f13.py

事前準備（仮想環境を有効化して実行）：

```powershell
python -m pip install keyboard
```

```python
import queue
import tkinter as tk
from tkinter import ttk

import keyboard


def main():
    event_queue = queue.Queue()

    root = tk.Tk()
    root.title("F13入力確認")
    root.geometry("400x150")

    frm_status = ttk.Frame(root)
    frm_status.pack(pady=30)

    lbl_status = ttk.Label(frm_status, text="待機中")
    lbl_status.pack(side=tk.LEFT, padx=10)

    def reset():
        lbl_status.config(text="待機中")

    btn_reset = ttk.Button(frm_status, text="リセット", command=reset)
    btn_reset.pack(side=tk.LEFT)

    def stop_alarm():
        event_queue.put("アラーム停止")

    def check_queue():
        try:
            message = event_queue.get_nowait()
            lbl_status.config(text=message)
        except queue.Empty:
            pass

        root.after(100, check_queue)

    hotkey = keyboard.add_hotkey("f13", stop_alarm)
    try:
        root.after(100, check_queue)
        root.mainloop()
    finally:
        keyboard.remove_hotkey(hotkey)


if __name__ == "__main__":
    main()
```

処理の流れ：F13入力 → keyboardのコールバック → put → メインスレッドの定期確認 → get_nowait → ラベル更新。

重要なのは、queueがスレッドを切り替えるのではなく、別々のスレッドが同じキューを操作していることである。画面を変更するのは `check_queue()` である。

本例は学習用に1回1件の処理とした。リセット直後に未処理の通知が残っていると、再びアラーム停止と表示される場合がある。また長押しや連打で複数通知される場合がある。実設備の停止制御は行っていない。

GUI操作を伴わない独立した処理なら、コールバックから直接実行できる場合もある。ただし処理時間、共有データ、再入、例外処理を考慮する。queueを使うこと自体を目的にしない。

## 第11章 その他の機能と注意事項

### 11.1 容量制限

```python
import queue

q = queue.Queue(maxsize=2)
q.put("A")
q.put("B")
try:
    q.put_nowait("C")
except queue.Full:
    print("満杯です")
```

デフォルトのmaxsize=0は論理的な容量制限なし（物理メモリは有限）。上限ありの場合、通常のputは空きができるまで待つ。put_nowaitは満杯ならFullを発生させる。設備通知を捨てるか待つかは要求に応じて決める。

### 11.2 task_doneとjoin

`get()` は取り出し、`task_done()` は取り出した仕事の完了報告、`q.join()` は登録した仕事がすべて完了するまで待つ操作である。

```python
import queue
import threading


def worker(q):
    data = q.get()
    try:
        print("処理:", data)
    finally:
        q.task_done()


q = queue.Queue()
q.put("検査結果")
thread = threading.Thread(target=worker, args=(q,))
thread.start()
q.join()
thread.join()
print("全処理終了")
```

`q.join()` と `thread.join()` は別物である。前者は仕事の完了、後者はスレッドの終了を待つ。task_doneはgetした1件につき1回呼ぶ。センチネルもjoinを使う場合は完了報告が必要。過剰な呼び出しはValueErrorとなり、不足するとjoinが待ち続ける。単なるGUI通知ではjoinを使わないため、前章では省略した。

### 11.3 キューの種類

| 種類 | 特徴 |
|---|---|
| `queue.Queue` | FIFO、一般的なスレッド間通信 |
| `queue.LifoQueue` | 後入れ先出し |
| `queue.PriorityQueue` | 優先順位の小さい値から取り出す |
| `queue.SimpleQueue` | シンプルな無制限FIFO、task_done/joinなし |
| `multiprocessing.Queue` | 別プロセス間の通信向け |
| `asyncio.Queue` | asyncioのタスク間通信用、スレッドセーフではない |

まずはqueue.Queueを理解すれば十分である。

### 11.4 実運用上の注意

- キューは通常メモリ上に存在し、アプリ終了やPC再起動で内容は失われる。永続化が必要ならSQLiteなどを検討する。
- 1件の通知が必ず1回処理されるという永続的な保証はない。取り出し後に処理が失敗する場合もある。
- キューはハードウェアの入力取りこぼしを防ぐものではない。受信できたイベントを渡す仕組みである。
- GUIスレッドで重い処理を行うと、queueを使っても画面は停止する。
- 例外は必要なものだけ捕捉し、予期しないエラーまで握りつぶさない。

## 第12章 練習問題とまとめ

### 練習問題

1. A、B、Cを登録し、1件取り出した後にDを登録する。残りの取り出し順は？
2. 空のキューにget()とget_nowait()を実行した場合の違いは？
3. 実習5のproducerの待機時間を2秒に変えると、メインスレッドはどうなるか？
4. 実習6で処理時間を2秒に変更すると何が起こるか？
5. 実習7のget_nowait()をget()に変えると何が問題か？
6. F13アプリのstop_alarm()がラベルを直接変更しない理由は？
7. q.empty()がFalseでも次のget_nowait()が失敗する理由は？

### 解答

1. B、C、D。Aは既に取り出されている。
2. getは待機し、get_nowaitは直ちにqueue.Emptyを発生させる。
3. データが到着するまでgetで待つ。到着した順に処理する。
4. 入力より処理が遅くなり、キューにデータが滞留する。
5. 空の場合にメインスレッドが待ち続け、GUIのイベント処理が止まる。実習7では最後のデータを取り出した後にも発生する。
6. GUI操作をメインスレッドに集約し、別スレッドからのTkinter呼び出しに伴う問題を避けるため。
7. 確認と取り出しの間に他のスレッドがデータを取り出す可能性があるため。

### チートシート

```python
import queue

q = queue.Queue()
q.put("データ")

try:
    data = q.get_nowait()
    print(data)
except queue.Empty:
    pass
```

### 最終結論

queueは単なるデータの入れ物ではない。異なるタイミングで動作する処理の間に置く、同期機構を備えた受け渡し場所である。

Tkinterアプリでは、別スレッドがputし、メインスレッドがafterとget_nowaitで受け取る方式を基本とする。必要以上に複雑な抽象化を行わず、まずはこの小さな構成を理解して使い回すことが重要である。

参考：Python公式ドキュメント https://docs.python.org/ja/3/library/queue.html 、https://docs.python.org/ja/3/library/threading.html 、https://docs.python.org/ja/3/library/tkinter.html （参照先として掲載。今回オンラインでの照合は行っていない。）
