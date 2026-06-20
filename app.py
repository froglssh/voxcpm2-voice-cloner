#!/usr/bin/env python3
"""
app.py - VoxCPM2 語音錄製工具
UI：錄音 + 儲存 + 選擇聲音生成語音。

用法：
  python app.py              # http://127.0.0.1:7860
"""

import os
import re
import sys
import time
import html
import subprocess
import numpy as np
import gradio as gr

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_RATE = 16000

CUSTOM_CSS = """
body {
  font-family: 'Inter', 'Segoe UI', 'Microsoft JhengHei', sans-serif;
  background:
    radial-gradient(circle at 18% 0%, rgba(33, 150, 136, .12), transparent 30%),
    linear-gradient(180deg, #f2f7f5 0%, #e5edea 100%);
}
.gradio-container {
  max-width: 1220px !important;
}
.app-hero {
  background: linear-gradient(135deg, #0f2b2d 0%, #205752 58%, #e0a34c 100%);
  color: #fff;
  border-radius: 16px;
  padding: 20px 24px;
  margin-bottom: 12px;
  box-shadow: 0 10px 26px rgba(15, 43, 45, .15);
}
.app-hero h1 {
  font-size: 1.8rem;
  line-height: 1.2;
  margin: 0 0 6px;
  letter-spacing: -0.5px;
}
.app-hero p {
  margin: 0;
  color: rgba(255, 255, 255, .9);
  font-size: .98rem;
}
.designer {
  display: inline-block;
  margin-top: 10px;
  padding: 5px 12px;
  border: 1px solid rgba(255, 255, 255, .36);
  border-radius: 999px;
  background: rgba(255, 255, 255, .12);
  color: #fff;
  font-size: .84rem;
}
.step-box {
  background: rgba(255, 255, 255, 0.98);
  border-radius: 12px;
  padding: 16px;
  margin: 6px 0;
  border: 1px solid #d4e2de;
  box-shadow: 0 6px 20px rgba(15, 43, 45, 0.04);
  transition: all 0.25s ease;
}
.step-box:hover {
  box-shadow: 0 8px 24px rgba(15, 43, 45, 0.07);
}
.sample-text {
  background: #fff9ed;
  border: 1px solid #f2dbb1;
  border-left: 4px solid #e09f3e;
  border-radius: 10px;
  padding: 12px 14px;
  font-size: .95rem;
  line-height: 1.8;
  color: #2b302c;
  max-height: 480px;
  overflow-y: auto;
}
.sample-text p {
  margin: 0 0 10px;
}
.sample-text p:last-child {
  margin-bottom: 0;
}
.compact-title h3 {
  margin-top: 0 !important;
  margin-bottom: 8px !important;
  font-weight: 700;
  color: #0f2b2d;
}
.compact-status textarea {
  min-height: 60px !important;
}
.compact-generate textarea {
  min-height: 90px !important;
}
.footer-note {
  text-align: center;
  margin-top: 12px;
  padding: 8px;
  color: #65706c;
  font-size: .84rem;
}
.success-msg { color:#227847; font-weight:bold; }
"""


def slugify_filename(text):
    safe = re.sub(r"[^\w\-.]+", "_", text.strip(), flags=re.UNICODE).strip("_")
    return safe or "voice"


def list_voices():
    vdir = os.path.join(REPO_DIR, "voices")
    if not os.path.exists(vdir):
        return []
    return sorted(
        d for d in os.listdir(vdir)
        if os.path.isdir(os.path.join(vdir, d))
        and os.path.exists(os.path.join(vdir, d, "ref_voice.wav"))
    )


def load_sample_text():
    path = os.path.join(REPO_DIR, "texts", "sample_text.txt")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    return ""


def sample_text_html(text):
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not paragraphs:
        return '<div class="sample-text"></div>'
    body = "".join(f"<p>{html.escape(p)}</p>" for p in paragraphs)
    return f'<div class="sample-text">{body}</div>'


def read_uploaded_text(uploaded_file):
    if uploaded_file is None:
        return ""

    path = uploaded_file if isinstance(uploaded_file, str) else getattr(uploaded_file, "name", "")
    if not path:
        return ""

    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except UnicodeDecodeError:
        with open(path, "r", encoding="utf-8-sig") as f:
            return f.read().strip()


def build_voice_update(value=None):
    voices = list_voices()
    return gr.update(choices=voices, value=value or (voices[0] if voices else None))


def on_save(audio_mic, audio_upload, voice_name):
    audio_data = audio_mic or audio_upload
    if audio_data is None:
        return "⚠️ 請先按「開始錄音」錄下你的聲音。", build_voice_update()
    if not voice_name or not voice_name.strip():
        return "⚠️ 請為你的聲音取一個名字。", build_voice_update()

    name = voice_name.strip()
    try:
        sr, audio = audio_data
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        if sr != SAMPLE_RATE:
            import resampy
            audio = resampy.resample(audio, sr, SAMPLE_RATE)
        peak = np.abs(audio).max()
        if peak > 0 and peak < 0.01:
            return "⚠️ 錄到的音量太小，請靠近麥克風再錄一次。", build_voice_update()
        if peak > 0:
            audio = audio / peak * 0.95

        vdir = os.path.join(REPO_DIR, "voices", name)
        os.makedirs(vdir, exist_ok=True)
        import soundfile as sf
        sf.write(os.path.join(vdir, "ref_voice.wav"), audio.astype(np.float32), SAMPLE_RATE)
        with open(os.path.join(vdir, "prompt.txt"), "w", encoding="utf-8") as f:
            f.write(load_sample_text())

        duration = len(audio) / SAMPLE_RATE
        existing = list_voices()
        voice_list = "、".join(existing)
        return (
            f"✅ 聲音「{name}」錄製成功！（{duration:.0f} 秒）\n\n"
            f"目前已錄製的聲音：{voice_list}\n\n"
            f"👉 接下來，可在下方選擇「{name}」並輸入文字生成語音。"
        ), build_voice_update(name)
    except Exception as e:
        return f"❌ 儲存失敗：{e}", build_voice_update()
def on_generate(
    voice_name,
    text_input,
    uploaded_text_file,
    inference_timesteps,
    cfg_value,
    denoise,
    normalize,
    pitch,
    speed,
    eq_mode,
    emotion,
    rhythm,
):
    if not voice_name:
        return "⚠️ 請先錄製或選擇一個聲音。", None

    try:
        file_text = read_uploaded_text(uploaded_text_file)
    except Exception as e:
        return f"❌ 讀取上傳文字檔失敗：{e}", None

    gen_text = (file_text or text_input or "").strip()
    if not gen_text:
        return "⚠️ 請輸入要生成的文字，或上傳 .txt / .md 文字檔。", None

    voice_dir = os.path.join(REPO_DIR, "voices", voice_name)
    if not os.path.exists(os.path.join(voice_dir, "ref_voice.wav")):
        return f"❌ 找不到「{voice_name}」的參考聲音，請先錄製並儲存。", None

    output_dir = os.path.join(REPO_DIR, "output")
    os.makedirs(output_dir, exist_ok=True)
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    output_path = os.path.join(output_dir, f"{slugify_filename(voice_name)}_{timestamp}.wav")

    command = [
        sys.executable,
        os.path.join(REPO_DIR, "clone.py"),
        gen_text,
        "--voice",
        voice_name,
        "--output",
        output_path,
        "--inference-timesteps",
        str(int(inference_timesteps)),
        "--cfg-value",
        str(float(cfg_value)),
        "--pitch",
        str(float(pitch)),
        "--speed",
        str(float(speed)),
        "--eq-mode",
        eq_mode,
        "--emotion",
        emotion,
        "--rhythm",
        rhythm,
    ]
    if denoise:
        command.append("--denoise")
    if normalize:
        command.append("--normalize")

    try:
        result = subprocess.run(
            command,
            cwd=REPO_DIR,
            text=True,
            capture_output=True,
            check=False,
        )
    except Exception as e:
        return f"❌ 生成程序啟動失敗：{e}", None

    log = "\n".join(part for part in [result.stdout.strip(), result.stderr.strip()] if part)
    if result.returncode != 0:
        return f"❌ 生成失敗。\n\n{log}", None

    return (
        f"✅ 已生成「{voice_name}」的語音檔案。\n\n"
        f"文字長度：{len(gen_text)} 字\n"
        f"音檔位置：{output_path}\n\n"
        f"{log}"
    ), output_path

def on_delete_voice(voice_name):
    if not voice_name:
        gr.Warning("⚠️ 請先選擇要刪除的聲音。")
        return build_voice_update()

    vdir = os.path.join(REPO_DIR, "voices", voice_name)
    if not os.path.exists(vdir):
        gr.Warning(f"⚠️ 找不到「{voice_name}」的聲音檔案。")
        return build_voice_update()

    try:
        import shutil
        shutil.rmtree(vdir)
        gr.Info(f"🗑️ 已成功刪除聲音「{voice_name}」。")
    except Exception as e:
        gr.Warning(f"❌ 刪除失敗：{e}")

    return build_voice_update()


def build_ui():
    sample_text = load_sample_text()
    voices = list_voices()

    with gr.Blocks(title="VoxCPM2 錄音工具", css=CUSTOM_CSS) as app:
        gr.HTML("""
        <div class="app-hero">
          <h1>VoxCPM2 語音錄製與生成</h1>
          <p>同一畫面完成錄音、儲存聲音、選擇姓名、輸入文字與生成語音檔案。</p>
          <span class="designer">設計者：臺北麗山高中林獻升老師</span>
        </div>
        """)

        with gr.Row(equal_height=False):
            with gr.Column(elem_classes="step-box"):
                gr.Markdown("### 1. 錄製聲音", elem_classes="compact-title")
                voice_name_input = gr.Textbox(
                    label="聲音姓名",
                    placeholder="例如：王老師、林主任...",
                )
                audio_mic = gr.Audio(label="", type="numpy", sources=["microphone"], show_label=False)
                with gr.Row():
                    save_btn = gr.Button("⬇️ 儲存聲音", variant="primary")

                with gr.Accordion("或上傳已錄好的音檔", open=False):
                    audio_upload = gr.Audio(label="", type="numpy", sources=["upload"], show_label=False)
                save_msg = gr.Textbox(
                    label="儲存狀態",
                    lines=2,
                    interactive=False,
                    elem_classes="compact-status",
                )

            with gr.Column():
                with gr.Column(elem_classes="step-box"):
                    gr.Markdown("### 2. 請念這段文字", elem_classes="compact-title")
                    gr.HTML(sample_text_html(sample_text))

                with gr.Column(elem_classes="step-box"):
                    gr.Markdown("### 4. 參數調整", elem_classes="compact-title")
                    with gr.Accordion("📥 輸入與模型設定 (品質與速度)", open=False):
                        with gr.Row():
                            inference_timesteps = gr.Slider(
                                label="聲音精緻度 (步數)",
                                minimum=5,
                                maximum=50,
                                step=1,
                                value=10,
                            )
                            cfg_value = gr.Slider(
                                label="聲音還原度 (CFG)",
                                minimum=1.0,
                                maximum=5.0,
                                step=0.1,
                                value=2.0,
                            )
                        with gr.Row():
                            denoise = gr.Checkbox(label="降噪參考音", value=False)
                            normalize = gr.Checkbox(label="文字正規化", value=False)

                    with gr.Accordion("📤 輸出與後處理設定 (聲音效果)", open=False):
                        with gr.Row():
                            pitch = gr.Slider(
                                label="音調調整 (半音)",
                                minimum=-5.0,
                                maximum=5.0,
                                step=0.5,
                                value=0.0,
                            )
                            speed = gr.Slider(
                                label="語音速度 (1.0為正常)",
                                minimum=0.5,
                                maximum=2.0,
                                step=0.1,
                                value=1.0,
                            )
                        with gr.Row():
                            eq_mode = gr.Dropdown(
                                choices=[("預設 (無)", "none"), ("清晰高音", "clarity"), ("溫慢低音", "warm"), ("廣播電話", "telephone")],
                                value="none",
                                label="音質/等化器",
                            )
                            emotion = gr.Dropdown(
                                choices=[("預設", "none"), ("歡快", "laughter"), ("無奈", "sigh"), ("緊張", "gasp")],
                                value="none",
                                label="情緒",
                            )
                            rhythm = gr.Dropdown(
                                choices=[("預設", "none"), ("自然停頓", "uv_break"), ("多停頓", "lbreak")],
                                value="none",
                                label="節奏",
                            )

            with gr.Column(elem_classes="step-box"):
                gr.Markdown("### 3. 生成語音", elem_classes="compact-title")
                with gr.Row():
                    voice_dropdown = gr.Dropdown(
                        choices=voices,
                        value=voices[0] if voices else None,
                        label="已錄製聲音",
                        interactive=True,
                        scale=3,
                    )
                    refresh_btn = gr.Button("🔄", variant="secondary", scale=1)
                    delete_voice_btn = gr.Button("🗑️ 刪除", variant="stop", scale=1)
                
                generate_text = gr.Textbox(
                    label="要生成的文字",
                    placeholder="例如：大家好，今天想和你分享一個好用的 AI 工具。",
                    lines=3,
                    elem_classes="compact-generate",
                )
                
                with gr.Accordion("或上傳 .txt / .md 文字檔", open=False):
                    text_file = gr.File(
                        label="",
                        file_types=[".txt", ".md"],
                        type="filepath",
                        show_label=False,
                    )

                generated_audio = gr.Audio(label="生成結果", type="filepath", interactive=False)
                
                with gr.Row():
                    clear_btn = gr.Button("🗑️ 清除結果", variant="secondary")
                    generate_btn = gr.Button("▶️ 生成語音檔案", variant="primary")
                    
                generate_msg = gr.Textbox(
                    label="生成狀態",
                    lines=2,
                    interactive=False,
                    elem_classes="compact-status",
                )

        save_btn.click(
            fn=on_save,
            inputs=[audio_mic, audio_upload, voice_name_input],
            outputs=[save_msg, voice_dropdown],
        )

        refresh_btn.click(
            fn=build_voice_update,
            inputs=[],
            outputs=[voice_dropdown],
        )

        delete_voice_btn.click(
            fn=on_delete_voice,
            inputs=[voice_dropdown],
            outputs=[voice_dropdown],
        )

        generate_btn.click(
            fn=on_generate,
            inputs=[
                voice_dropdown,
                generate_text,
                text_file,
                inference_timesteps,
                cfg_value,
                denoise,
                normalize,
                pitch,
                speed,
                eq_mode,
                emotion,
                rhythm,
            ],
            outputs=[generate_msg, generated_audio],
        )

        def on_clear(audio_path):
            if audio_path and os.path.exists(audio_path):
                try:
                    os.remove(audio_path)
                    gr.Info("🗑️ 已從系統中刪除生成音檔。")
                except Exception as e:
                    gr.Warning(f"❌ 刪除實體檔案失敗：{e}")
            return "", None, "", None

        clear_btn.click(
            fn=on_clear,
            inputs=[generated_audio],
            outputs=[generate_text, text_file, generate_msg, generated_audio],
        )

        gr.HTML("""
        <div class="footer-note">
        VoxCPM2（Apache-2.0 可商用） · 設計者：臺北麗山高中林獻升老師 ·
        <a href="https://github.com/mathruffian-dot/voxcpm2-voice-cloner" target="_blank">GitHub</a>
        </div>
        """)

    return app


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--port", "-p", type=int, default=7860)
    args = p.parse_args()
    build_ui().launch(server_port=args.port, theme=gr.themes.Soft())
