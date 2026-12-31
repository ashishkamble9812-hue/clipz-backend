from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import subprocess, os, shutil, uuid, imageio_ffmpeg

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

os.makedirs("uploads", exist_ok=True)
os.makedirs("outputs", exist_ok=True)
ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

@app.get("/")
def home():
    return {"status": "ClipZ AI Backend is Running!"}

@app.post("/process-video")
async def process_video(video: UploadFile = File(...)):
    file_id = str(uuid.uuid4())[:8]
    input_path = f"uploads/{file_id}_{video.filename}"
    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(video.file, buffer)

    timestamps = [("00:00:00", "00:00:15"), ("00:00:15", "00:00:30")]
    clips = []

    for i, (start, end) in enumerate(timestamps):
        out_name = f"clip_{i+1}_{file_id}.mp4"
        out_path = f"outputs/{out_name}"
        cmd = [ffmpeg_exe, "-y", "-i", input_path, "-ss", start, "-to", end, "-vf", "crop=ih*(9/16):ih", "-c:v", "libx264", "-preset", "fast", "-c:a", "aac", out_path]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(out_path):
            clips.append({"title": f"Clip #{i+1} ({start} - {end})", "url": f"/download/{out_name}"})

    return {"clips": clips}

@app.get("/download/{filename}")
def download(filename: str):
    return FileResponse(f"outputs/{filename}", media_type="video/mp4", filename=filename)
