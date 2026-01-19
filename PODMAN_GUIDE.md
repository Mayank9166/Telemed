# Using Podman with this Project

This project uses **Podman** and **podman-compose** instead of Docker.

## Installation

### Windows
```powershell
# Install Podman Desktop (includes Podman)
# Download from: https://podman-desktop.io/downloads

# Or via Chocolatey
choco install podman-desktop

# Install podman-compose
pip install podman-compose
```

### Linux
```bash
# Install Podman
sudo apt-get install podman  # Ubuntu/Debian
sudo dnf install podman      # Fedora/RHEL

# Install podman-compose
pip install podman-compose
```

### macOS
```bash
# Install Podman
brew install podman

# Initialize Podman machine
podman machine init
podman machine start

# Install podman-compose
pip install podman-compose
```

## Podman vs Docker

Podman is a daemonless container engine that's Docker-compatible:

- **Daemonless**: No background daemon required
- **Rootless**: Run containers without root privileges
- **Docker-compatible**: Same Dockerfile and commands
- **Pod support**: Native Kubernetes pod support
- **Systemd integration**: Generate systemd units for containers

## Usage

All Docker commands work with Podman:

```bash
# Instead of: docker compose up
podman-compose up

# Instead of: docker ps
podman ps

# Instead of: docker build
podman build
```

## Podman Compose

`podman-compose` reads the same `docker-compose.yml` file:

```bash
# Start services
podman-compose up --build

# Stop services
podman-compose down

# View logs
podman-compose logs -f

# Execute command in container
podman-compose exec api bash
```

## Troubleshooting

### podman-compose not found
```bash
pip install --user podman-compose
# Add ~/.local/bin to PATH
```

### Permission issues (Linux)
```bash
# Enable rootless mode
podman system migrate
```

### Port conflicts
```bash
# List running containers
podman ps

# Stop conflicting container
podman stop <container-id>
```

### Podman machine not running (macOS/Windows)
```bash
podman machine start
```

## Advantages for Development

1. **No daemon** = faster startup, less resource usage
2. **Rootless** = better security
3. **Docker compatible** = use existing Dockerfiles
4. **Free & open source** = no licensing concerns

## Converting from Docker

If you previously used Docker:

1. Existing `Dockerfile` works as-is
2. Existing `docker-compose.yml` works with `podman-compose`
3. Replace `docker` with `podman` in scripts
4. Replace `docker compose` with `podman-compose`

No container images need to be rebuilt!
