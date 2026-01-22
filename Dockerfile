FROM python:3.11-slim

WORKDIR /app

# Copy all files to the container
COPY . .

# Set the default command to bash for development environment
CMD ["/bin/bash"]