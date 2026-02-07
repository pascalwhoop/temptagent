ARG TARGETPLATFORM=linux/amd64
FROM --platform=${TARGETPLATFORM} manjarolinux/base:latest

ARG USERNAME=dev
ARG USER_UID=1001
ARG USER_GID=1001

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

# System packages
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
      nodejs-lts-iron \
      npm \
      ripgrep \
      sudo \
      unzip \
      wget \
      which \
      yq \
      zip && \
    pacman -Scc --noconfirm

# Shell ergonomics (separate layer)
RUN pacman -S --noconfirm --needed \
      zsh \
      zsh-autosuggestions \
      zsh-syntax-highlighting && \
    pacman -Scc --noconfirm && \
    { \
      echo 'export SHELL=/bin/zsh'; \
      echo 'export EDITOR=vim'; \
      echo 'export FZF_DEFAULT_COMMAND=\"fd --type f --hidden --follow --exclude .git\"'; \
      echo 'export FZF_CTRL_T_COMMAND=\"$FZF_DEFAULT_COMMAND\"'; \
      echo 'export FZF_ALT_C_COMMAND=\"fd --type d --hidden --follow --exclude .git\"'; \
      echo 'autoload -Uz compinit && compinit'; \
      echo 'source /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh'; \
      echo 'source /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh'; \
      echo '[ -f /usr/share/fzf/key-bindings.zsh ] && source /usr/share/fzf/key-bindings.zsh'; \
      echo '[ -f /usr/share/fzf/completion.zsh ] && source /usr/share/fzf/completion.zsh'; \
    } > /etc/zsh/zshrc

# Tools (after shell setup)
RUN curl -LsSf https://astral.sh/uv/install.sh | sh && \
    mv /root/.local/bin/uv /usr/local/bin/uv

# Non-root user (1001 avoids conflict with Manjaro base which uses 1000)
RUN groupadd --gid "${USER_GID}" "${USERNAME}" && \
    useradd --uid "${USER_UID}" --gid "${USER_GID}" -m "${USERNAME}" && \
    usermod -aG wheel,docker "${USERNAME}" && \
    echo "%wheel ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/wheel-nopasswd && \
    chmod 0440 /etc/sudoers.d/wheel-nopasswd

# Agentic coding CLIs
RUN npm install -g @openai/codex @anthropic-ai/claude-code opencode-ai

ENV SHELL=/bin/zsh
WORKDIR /workspace
USER ${USERNAME}
