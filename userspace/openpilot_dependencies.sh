#!/bin/bash -e

echo "Installing openpilot dependencies"

# Install necessary libs
apt-get update
apt-get install --no-install-recommends -yq \
    clang-20 \
    curl \
    evtest \
    g++ \
    libbz2-dev \
    libcurl4-openssl-dev \
    libdbus-1-dev \
    libdrm-dev \
    libeigen3-dev \
    libgbm-dev \
    libglib2.0-0t64 \
    libglib2.0-dev \
    libi2c-dev \
    libjpeg-dev \
    libportaudio2 \
    libsndio7.0 \
    libssl-dev \
    libstdc++6:armhf \
    libsystemd-dev \
    libusb-1.0-0-dev \
    libva-drm2 \
    libva-x11-2 \
    libvdpau1 \
    libx264-164 \
    libxcb-shape0 \
    libxv1 \
    libzmq3-dev \
    make \
    mobile-broadband-provider-info \
    nvme-cli \
    ocl-icd-opencl-dev \
    opencl-headers \
    pkg-config \
    portaudio19-dev \
    smartmontools \
    udev \
    wget \
    wireless-tools
