FROM python:3.11-slim

# 1. Hugging Face Spaces用の非rootユーザー（UID 1000）を作成
RUN useradd -m -u 1000 user

WORKDIR /app

# 2. 構文エラーの修正と、音声処理によく必要なパッケージの追加
# （不要であれば ffmpeg と libsndfile1 は削除してください）
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY core/ ./core/
COPY features/ ./features/
COPY data/ ./data/
COPY static/ ./static/

# 3. 永続化ディレクトリの作成と、所有権の変更
RUN mkdir -p /app/data && chown -R user:user /app/data

# 4. 以降のコマンドを非rootユーザーで実行
USER user

# Expose port
EXPOSE 7860

# Run the application
CMD ["python", "app.py"]