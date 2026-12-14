# -----------------------------------------------------------------------------
# F13～F15キー入力確認ツール
# -----------------------------------------------------------------------------
# ＜目的＞
# Windows標準のPowerShellとWindows APIを使用してF13～F15の入力を検知する。
# RI-SWCB1などのUSB HIDキーボード機器の動作確認に使用する。
# Pythonや外部ライブラリのインストールは不要である。
#
# ＜使い方＞
# 1. RI-SWCB1をPCのUSBポートに接続する。
# 2. 本ファイルを右クリックし、「PowerShellで実行」を選択する。
# 3. 「Waiting for F13-F15...」と表示されるまで待つ。
# 4. RI-SWCB1に接続されたスイッチを押す。
# 5. 押されたキーに対応する「F13 pressed」などの表示を確認する。
# 6. 終了する場合はCtrl+Cを押す。
#
# ＜注意事項＞
# スクリプトが実行できない場合はPowerShellの実行ポリシーを確認する。
# 確認コマンド：Get-ExecutionPolicy -List
#
# キーの入力状態を約10ミリ秒間隔で確認する方式であるため、
# 極端に短いキー入力は検知できない可能性がある。
# -----------------------------------------------------------------------------


Add-Type @"
using System.Runtime.InteropServices;

public class KeyCheck
{
    [DllImport("user32.dll")]
    public static extern short GetAsyncKeyState(int vKey);
}
"@

# 検知対象のキー名と仮想キーコードを定義する。
$keys = @{
    F13 = 0x7C
    F14 = 0x7D
    F15 = 0x7E
}

# 各キーの前回の入力状態を記憶する。
$previous = @{
    F13 = $false
    F14 = $false
    F15 = $false
}

Write-Host "Waiting for F13-F15... (Ctrl+C to exit)"

while ($true) {
    # すべての検知対象キーについて入力状態を確認する。
    foreach ($key in $keys.Keys) {
        $pressed = (
            [KeyCheck]::GetAsyncKeyState($keys[$key]) -band 0x8000
        ) -ne 0

        # キーが押されていない状態から押された状態に変化したら表示する。
        if ($pressed -and -not $previous[$key]) {
            Write-Host "$key pressed"
        }

        # 今回の入力状態を記憶する。
        $previous[$key] = $pressed
    }

    Start-Sleep -Milliseconds 10
}