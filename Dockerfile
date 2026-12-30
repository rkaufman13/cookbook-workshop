FROM python:3.12.16-bookworm
RUN apt-get update \
    && apt-get install -y libxml2 libffi-dev
WORKDIR /app
COPY requirements.txt ./
COPY app/ ./

ENV ADMIN_EMAIL=$ADMIN_EMAIL
ENV GITHUB_API_KEY=$GITHUB_API_KEY
ENV GITHUB_USER=$GITHUB_USER
ENV GITHUB_REPO=$GITHUB_REPO

RUN pip install --no-cache-dir -r requirements.txt
CMD ["python", "start.py"]
