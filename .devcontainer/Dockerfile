ARG TARGETPLATFORM=linux/amd64
FROM --platform=${TARGETPLATFORM} manjarolinux/base:latest

ARG USERNAME=dev
ARG USER_UID=1001
ARG USER_GID=1001

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN pacman -Syu --noconfirm && \
    pacman -S --noconfirm --needed \
      ca-certificates \
      curl \
      docker \
      docker-buildx \
      docker-compose \
      fd \
      fzf \
      git \
      git-lfs \
      jq \
      less \
      nodejs \
      npm \
      ripgrep \
      sudo \
      unzip \
      wget \
      which \
      yq \
      zip && \
    pacman -Scc --noconfirm

# UV for Python bootstrap (no system Python needed)
RUN curl -LsSf https://astral.sh/uv/install.sh | sh && \
    mv /root/.local/bin/uv /usr/local/bin/uv

# Non-root user (1001 avoids conflict with Manjaro base which uses 1000)
RUN groupadd --gid "${USER_GID}" "${USERNAME}" && \
    useradd --uid "${USER_UID}" --gid "${USER_GID}" -m "${USERNAME}" && \
    usermod -aG wheel,docker "${USERNAME}" && \
    echo "%wheel ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/wheel-nopasswd && \
    chmod 0440 /etc/sudoers.d/wheel-nopasswd

# Agentic coding CLIs (one per RUN)
RUN npm install -g @openai/codex
RUN npm install -g opencode-ai
RUN npm install -g @anthropic-ai/claude-code

ENV SHELL=/bin/bash
WORKDIR /workspace
USER ${USERNAME}
