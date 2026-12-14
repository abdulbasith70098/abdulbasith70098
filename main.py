
import asyncio
import os
import urllib.parse
import requests
import edge_tts
from moviepy.editor import AudioFileClip, ImageClip, concatenate_videoclips

WIDTH = 1080
HEIGHT = 1920
VOICE = "en-US-ChristopherNeural"
STYLE_SUFFIX = ", cinematic lighting, ultra detailed, 8k, digital art"

async def generate_audio(text, filename):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(filename)

def download_image(prompt, filename):
    encoded_prompt = urllib.parse.quote(prompt + STYLE_SUFFIX)
    url = f"https://pollinations.ai{encoded_prompt}?width={WIDTH}&height={HEIGHT}&nologo=true&seed={abs(hash(prompt)) % 10000}"
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    with open(filename, "wb") as f:
        f.write(response.content)

async def build_video():
    os.makedirs("temp", exist_ok=True)
    with open("script.txt", "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    clips = []
    for i, line in enumerate(lines):
        print(f"Processing scene {i+1}/{len(lines)}: {line}")
        audio_path = f"temp/audio_{i}.mp3"
        img_path = f"temp/image_{i}.jpg"

        await generate_audio(line, audio_path)
        download_image(line, img_path)

        audio_clip = AudioFileClip(audio_path)
        duration = audio_clip.duration

        img_clip = (
            ImageClip(img_path)
            .set_duration(duration)
            .resize(lambda t: 1 + 0.04 * (t / duration))
            .set_position("center")
            .set_audio(audio_clip)
        )
        clips.append(img_clip)

    final_video = concatenate_videoclips(clips, method="compose")
    final_video.write_videofile("output.mp4", fps=24, codec="libx264", audio_codec="aac")

if __name__ == "__main__":
    asyncio.run(build_video())
