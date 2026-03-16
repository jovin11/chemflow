# Base image with Ubuntu 20.04
FROM ubuntu:20.04

# Set environment variables for non-interactive installations
ENV DEBIAN_FRONTEND=noninteractive

# Install required dependencies
RUN apt-get update && \
    apt-get install -y curl wget unzip rclone && \
    apt-get clean
   
# Set working directory
WORKDIR /workspace

# Set permissions for the working directory
RUN chmod -R 777 /workspace

# Ensure rclone config directory exists
RUN mkdir -p /root/.config/rclone/

# Copy rclone configuration file
COPY rclone.conf /root/.config/rclone/rclone.conf

# Default command for interactive use
CMD ["/bin/bash"]