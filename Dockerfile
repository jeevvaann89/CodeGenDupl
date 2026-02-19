FROM node:18-slim

# Install K6 and its browser extension dependencies
RUN apt-get update && apt-get install -yq \
    wget \
    gnupg \
    unzip \
    ca-certificates

# Install k6
RUN wget https://github.com/grafana/k6/releases/download/v0.42.0/k6-v0.42.0-linux-amd64.tar.gz
RUN tar -xvf k6-v0.42.0-linux-amd64.tar.gz
RUN mv k6-v0.42.0-linux-amd64/k6 /usr/local/bin/

# Install a browser (e.g., Chromium) and its dependencies
RUN apt-get update && apt-get install -yq \
    chromium \
    libnss3 \
    libnspr4 \
    libcups2 \
    libcups2-dev \
    libasound2 \
    libasound2-dev \
    libatk-bridge2.0-0 \
    libxcomposite1 \
    libxdamage1 \
    libxext6 \
    libxfixes3 \
    libxi6 \
    libxrandr2 \
    libxrender1 \
    libxss1 \
    libxtst6 \
    libappindicator3-1 \
    libgconf-2-4 \
    libdrm-dev

# Set the working directory
WORKDIR /app

# Ensure k6 browser is in PATH
ENV PATH="/usr/local/bin:$PATH"

# Set a command to keep the container running
CMD ["tail", "-f", "/dev/null"]