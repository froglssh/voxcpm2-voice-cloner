# VoxCPM2 Voice Cloner

一套以 VoxCPM2 為核心的本機語音錄製與語音生成工具。使用者可以先錄製參考聲音，再選擇已錄製的姓名，輸入文字或上傳文字檔，生成對應聲音的 WAV 音檔。

設計者：臺北麗山高中林獻升老師

## Features

- 單頁式 Gradio UI：錄音、儲存、選聲音、輸入文字、生成音檔在同一畫面完成。
- 支援多個聲音姓名：每個聲音會儲存在 `voices/<name>/`。
- 支援手動輸入文字或上傳 `.txt` / `.md` 文字檔。
- Windows 一鍵安裝腳本：自動偵測 NVIDIA CUDA、Intel Arc XPU 或 CPU。
- macOS 啟動與安裝腳本：適合 Apple Silicon / Intel Mac 的 CPU 模式測試與使用。
- 內附 Codex skill：可讓 Codex 依自然語言指令呼叫本機語音生成流程。

## Safety And Privacy

請只錄製並生成你本人或已取得明確同意者的聲音。`voices/`、`output/`、`.venv/`、模型權重與所有 WAV 檔都已加入 `.gitignore`，不會推送到公開 GitHub。

首次生成語音時，VoxCPM2 可能需要下載約 5GB 模型權重。CPU 可以執行，但速度會明顯較慢。

## Project Layout

```text
voxcpm2-voice-cloner/
├── app.py                         # 單頁式錄音與語音生成 UI
├── clone.py                       # CLI：用已錄製聲音生成語音
├── record.py                      # CLI：錄製參考音備案
├── dialogue.py                    # 多聲音對話生成範例
├── install.bat                    # Windows 安裝入口
├── install.ps1                    # Windows 自動安裝邏輯
├── start.bat                      # Windows 啟動入口
├── start_mac.sh                   # macOS 啟動入口
├── macos/                         # macOS 使用說明與輔助腳本
├── windows/                       # Windows 使用說明
├── codex-skills/my-voice-tts/     # Codex 自動語音生成 skill
├── texts/sample_text.txt          # 錄音時朗讀的校準稿
├── voices/                        # 本機聲音資料，不進版控
└── output/                        # 生成音檔，不進版控
```

## Windows Version

詳見 [windows/README.md](windows/README.md)。

快速使用：

```powershell
install.bat
start.bat
```

瀏覽器開啟後：

1. 在左欄輸入聲音姓名並錄音。
2. 按「儲存聲音」。
3. 在右欄選擇聲音姓名。
4. 輸入文字或上傳文字檔。
5. 按「生成語音檔案」。

## macOS Version

詳見 [macos/README.md](macos/README.md)。

快速使用：

```bash
bash macos/install_macos.sh
bash macos/start_macos.sh
```

或如果已經安裝好 `.venv`：

```bash
./start_mac.sh
```

## CLI Usage

錄製參考音：

```bash
.venv/bin/python record.py --voice 我的聲音
```

用已錄製聲音生成語音：

```bash
.venv/bin/python clone.py "這是一段測試文字。" --voice 我的聲音 --output output/test.wav
```

從文字檔生成：

```bash
.venv/bin/python clone.py --file script.txt --voice 我的聲音 --output output/result.wav
```

## Codex Skill

本專案附帶一個 Codex skill：

```text
codex-skills/my-voice-tts
```

安裝方式：

```bash
mkdir -p ~/.codex/skills
cp -R codex-skills/my-voice-tts ~/.codex/skills/
```

使用方式：

```text
$my-voice-tts 用我的聲音產生以下文字：
大家好，今天想和你分享一個好用的 AI 工具。
```

如果 skill 安裝在專案外，請在執行前讓 Codex 使用本專案路徑作為 `VOXCPM_PROJECT_DIR`。

## Credits

- VoxCPM2 / VoxCPM: [OpenBMB/VoxCPM](https://github.com/OpenBMB/VoxCPM)
- 本專案 UI 與自動化流程：臺北麗山高中林獻升老師

## License

本專案腳本與 UI 採 MIT License。VoxCPM2 模型與其原始程式碼依 OpenBMB/VoxCPM 的授權條款使用。
