@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist .venv (
  echo [HeatMind] 首次运行，正在创建虚拟环境并安装依赖（需要联网，约几分钟）...
  python -m venv .venv
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
)
echo [HeatMind] 启动中，浏览器将自动打开 http://localhost:8501
start "" http://localhost:8501
".venv\Scripts\python.exe" -m streamlit run app.py --server.port 8501
