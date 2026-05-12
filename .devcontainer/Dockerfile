FROM mcr.microsoft.com/devcontainers/python:1-3.12-bullseye as base

RUN export DEBIAN_FRONTEND=noninteractive && \
    apt-get update && apt-get upgrade -y && \
    apt-get install -y --no-install-recommends \
        build-essential \
        pkg-config \
        gcc \
        g++ \
        libomp-dev \
        libssl-dev \
        libffi-dev \
        curl \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

ENV CC=gcc
ENV CXX=g++

RUN pipx install rust-just
RUN pipx install uv
ENV UV_HTTP_TIMEOUT=300
ENV UV_LINK_MODE=copy
