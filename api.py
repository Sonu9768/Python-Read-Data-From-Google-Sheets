import os
import subprocess
import sys
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Local Project API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PROJECT = {
    "id": "sheets",
    "category": "🌐 Web & Network",
    "name": "Google Sheets Reader",
    "folder": ".",
    "desc": "View/export sheets",
    "emoji": "📊"
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@app.get("/api/projects")
def get_projects():
    return [PROJECT]

@app.post("/api/launch/{project_id}")
def launch_project(project_id: str):
    if project_id != PROJECT["id"]:
        raise HTTPException(status_code=404, detail="Project not found")

    main_script = os.path.join(BASE_DIR, "main.py")

    if not os.path.exists(main_script):
        raise HTTPException(status_code=404, detail=f"main.py not found in {BASE_DIR}")

    try:
        python_exe = sys.executable
        if sys.platform == "win32" and python_exe.endswith("pythonw.exe"):
            python_exe = python_exe.replace("pythonw.exe", "python.exe")
        
        creationflags = 0
        if sys.platform == "win32":
            creationflags = subprocess.CREATE_NO_WINDOW

        log_file_path = os.path.join(BASE_DIR, "run.log")
        log_file = open(log_file_path, "w", encoding="utf-8")
        
        process = subprocess.Popen(
            [python_exe, "main.py"], 
            cwd=BASE_DIR, 
            creationflags=creationflags,
            stdout=log_file,
            stderr=subprocess.STDOUT
        )

        try:
            process.wait(timeout=0.5)
            log_file.close()
            if process.returncode != 0:
                with open(log_file_path, "r", encoding="utf-8") as f:
                    error_msg = f.read()
                raise HTTPException(status_code=500, detail=f"Project failed to start:
{error_msg}")
        except subprocess.TimeoutExpired:
            log_file.close()

        return {"status": "success", "message": f"Launched {PROJECT['name']}"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=True)
