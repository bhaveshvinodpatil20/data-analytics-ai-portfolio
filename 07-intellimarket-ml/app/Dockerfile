FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY . .
ENV HOME=/tmp OMP_NUM_THREADS=1
USER 1000
EXPOSE 7860
CMD ["python","-m","streamlit","run","app.py","--server.port","7860","--server.address","0.0.0.0","--server.headless","true"]
