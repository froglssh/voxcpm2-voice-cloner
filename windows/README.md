# Windows Version

此版本適合 Windows 10/11。安裝腳本會自動偵測 GPU：

- NVIDIA GPU: CUDA PyTorch
- Intel Arc GPU: XPU PyTorch + patch
- 無獨顯: CPU 模式

## Install

在檔案總管中雙擊：

```text
install.bat
```

或在 PowerShell 執行：

```powershell
.\install.bat
```

## Start

雙擊：

```text
start.bat
```

或執行：

```powershell
.\start.bat
```

瀏覽器會開啟：

```text
http://127.0.0.1:7860
```

## Workflow

1. 輸入聲音姓名。
2. 依畫面朗讀校準稿並錄音。
3. 按「儲存聲音」。
4. 在生成區選擇該聲音。
5. 輸入文字或上傳 `.txt` / `.md` 文字檔。
6. 按「生成語音檔案」。

## Notes

- 首次生成語音會下載 VoxCPM2 模型，約 5GB。
- `voices/` 與 `output/` 是本機資料，不會推送到 GitHub。
