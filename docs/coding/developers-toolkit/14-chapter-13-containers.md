# Chapter 13: Containers


A container packages a program together with everything it needs to run: the right language version, libraries, system tools and configuration. The same container image runs identically on your laptop, a colleague's machine, a CI runner and a production server. That is the most complete answer to "it works on my machine" yet invented.

## 13.1 Containers, images and virtual machines

| Term | What it is |
| --- | --- |
| Image | A read-only template: a file system plus instructions for how to start. Built from a `Dockerfile` |
| Container | A running (or stopped) instance of an image, with its own writable layer, processes and network |
| Registry | A server that stores and shares images: Docker Hub, GitHub Container Registry (ghcr.io), cloud providers' registries |
| Dockerfile | A text recipe that builds an image step by step |

A container is not a virtual machine. A virtual machine emulates a whole computer with its own operating system kernel, takes gigabytes of memory and boots in tens of seconds. A container is a group of ordinary processes on the host's own Linux kernel, isolated with kernel features (namespaces for what a process can see, cgroups for what it can use). It starts in well under a second and costs little more than the program itself.

On macOS and Windows, Docker Desktop runs containers inside a small hidden Linux virtual machine, because containers need a Linux kernel. Linux containers are the standard; Windows containers exist but are a separate, much smaller world.

The format is an open standard from the [Open Container Initiative](https://opencontainers.org/), so images built with Docker also run under Podman, containerd and Kubernetes. This chapter uses Docker, the most common tool, at Docker Engine 29.10. Podman's command line is designed to be compatible: `podman build`, `podman run` and so on.

## 13.2 Running containers

Every example in this chapter was run as shown.

```
$ docker run --rm python:3.13-slim python -c "print('hello from a container')"
hello from a container
```

| Command | Effect |
| --- | --- |
| `docker run IMAGE [CMD]` | Create and start a container |
| `docker run -d` | Detached: run in the background |
| `docker run --rm` | Delete the container when it exits |
| `docker run -p 8080:8000` | Publish container port 8000 on host port 8080 |
| `docker run -e NAME=value` | Set an environment variable |
| `docker run -v "$PWD":/data` | Mount a host folder into the container |
| `docker run -it IMAGE bash` | Interactive shell inside a new container |
| `docker ps` / `docker ps -a` | Running / all containers |
| `docker logs NAME` | A container's output (`-f` to follow) |
| `docker exec -it NAME bash` | Open a shell inside a running container |
| `docker stop NAME` / `docker rm NAME` | Stop / delete a container |
| `docker images` / `docker rmi IMAGE` | List / delete images |
| `docker system df` / `docker system prune` | Disk use / remove stopped containers and unused data |

## 13.3 Writing a Dockerfile

Here is a tiny web service in `app.py`, using only Python's standard library:

```
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"message": "hello from a container",
                           "user": os.getenv("USER_NAME", "anonymous")}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("listening on port 8000", flush=True)
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
```

And its `Dockerfile`:

```
# syntax=docker/dockerfile:1
FROM python:3.13-slim

# Run as an unprivileged user rather than root.
RUN useradd --create-home appuser
WORKDIR /app
COPY app.py .
USER appuser

EXPOSE 8000
CMD ["python", "app.py"]
```

| Instruction | Purpose |
| --- | --- |
| `FROM` | The base image to start from. Pin a version tag, never rely on `latest` |
| `RUN` | Run a command at build time, creating a new layer |
| `WORKDIR` | Set the working folder for later instructions and the container |
| `COPY` | Copy files from the build context into the image |
| `USER` | Run later steps and the container as this user |
| `EXPOSE` | Document the port the program listens on (it does not publish it) |
| `ENV` | Set an environment variable in the image |
| `CMD` | The default command when the container starts |
| `ENTRYPOINT` | A fixed executable; `CMD` then supplies its default arguments |

The server listens on `0.0.0.0`, all network interfaces, not `127.0.0.1`. Inside a container, `localhost` means the container itself, so a server bound to it is unreachable from outside. This is the most common "my container runs but I cannot connect" bug.

Add a `.dockerignore` file so the build does not send unneeded or secret files to the builder:

```
.git
__pycache__/
.venv/
*.log
```

Build, run and test it:

```
$ docker build -t hello-web:1.0 .
$ docker run -d --name web -p 8080:8000 -e USER_NAME=Ada hello-web:1.0
$ curl -s localhost:8080
{"message": "hello from a container", "user": "Ada"}
$ docker ps --format '{{.Names}} {{.Image}} {{.Status}} {{.Ports}}'
web hello-web:1.0 Up 2 seconds 0.0.0.0:8080->8000/tcp
$ docker logs web
listening on port 8000
172.17.0.1 - - [21/Dec/2026 19:54:06] "GET / HTTP/1.1" 200 -
$ docker exec web whoami
appuser
$ docker stop web && docker rm web
```

## 13.4 Layers and caching

Each `RUN`, `COPY` and similar instruction creates a **layer**. Docker caches layers and reuses them when an instruction and its inputs have not changed. `docker history` shows them:

```
$ docker history hello-web:1.0 --format '{{.CreatedBy}} {{.Size}}'
CMD ["python" "app.py"] 0B
EXPOSE 8000/tcp 0B
USER appuser 0B
COPY app.py . # buildkit 12.3kB
WORKDIR /app 8.19kB
...
```

Once a layer changes, every layer after it is rebuilt. So **order instructions from least to most frequently changed**. For a project with dependencies, copy the dependency list and install it before copying the source code:

```
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev        # cached until dependencies change
COPY src/ ./src/                     # code changes only rebuild from here
```

Editing your code then rebuilds in seconds instead of reinstalling every package.

## 13.5 Multi-stage builds: small, safe images

Compilers and build tools are needed to build software but not to run it. A **multi-stage build** compiles in one stage and copies only the result into a minimal final image. Here is the C program from Chapter 12:

```
# syntax=docker/dockerfile:1

# Stage 1: compile with a full toolchain (gcc image, about 2 GB).
FROM gcc:14 AS build
WORKDIR /src
COPY src/ .
RUN gcc -O2 -static -o calc main.c mathx.c

# Stage 2: ship only the binary, on an empty base image.
FROM scratch
COPY --from=build /src/calc /calc
ENTRYPOINT ["/calc"]
```

```
$ docker build -t calc:static .
$ docker run --rm calc:static
7 squared is 49
$ docker images --format '{{.Repository}}:{{.Tag}} {{.Size}}'
calc:static 1.36MB
gcc:14 2.16GB
...
```

The final image is 1.36 MB, against 2.16 GB for the build image, because `scratch` is completely empty and the binary was linked statically. Smaller images download faster, start faster and contain far less software that could have vulnerabilities. For languages that need a runtime, use a slim or distroless base image for the final stage.

## 13.6 Data, configuration and secrets

A container's writable layer disappears when the container is removed. Keep anything that must last outside it:

| Need | Use |
| --- | --- |
| Persistent data, such as a database's files | A **named volume**: `-v pgdata:/var/lib/postgresql/data` |
| Edit code on the host and run it in a container | A **bind mount** of a host folder: `-v "$PWD":/app` |
| Configuration | Environment variables (`-e`, `--env-file`) |
| Secrets | Runtime secrets from your platform or `docker run --env-file` kept out of Git. Never `COPY` secrets or put them in `ENV` or build arguments, because they stay readable in the image layers |

A bind mount in action. The container writes a file that appears on the host:

```
$ docker run --rm -v "$PWD":/data python:3.13-slim sh -c 'echo written-in-container > /data/from_container.txt'
$ cat from_container.txt
written-in-container
```

## 13.7 Several containers: Docker Compose

Real applications have several parts: a web service, a database, a cache. **Docker Compose** describes them in one `compose.yaml` and starts them together on a shared network where each service can reach the others by name.

```
services:
  web:
    build: .
    image: hello-web:1.0
    ports:
      - "8080:8000"
    environment:
      USER_NAME: Ada
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000')"]
      interval: 5s
      retries: 3

  checker:
    image: python:3.13-slim
    depends_on:
      web:
        condition: service_healthy
    command: ["python", "-c", "import urllib.request; print(urllib.request.urlopen('http://web:8000').read().decode())"]
```

```
$ docker compose up -d web
$ docker compose ps --format '{{.Service}} {{.Status}}'
web Up 7 seconds (healthy)
$ docker compose run --rm checker
{"message": "hello from a container", "user": "Ada"}
$ docker compose down
```

The `checker` container reached the web service at `http://web:8000`: Compose's network gives each service a DNS name. The health check lets other services wait until `web` is actually ready, not just started. Compose (here Docker Compose 5.8) is ideal for local development and simple deployments. Larger production systems usually move to an orchestrator such as Kubernetes, which runs the same images across many machines.

## 13.8 Development containers

The same idea can define a whole development environment. A `.devcontainer/devcontainer.json` file in a repository tells VS Code, JetBrains IDEs or GitHub Codespaces which image to use and which tools and extensions to install ([containers.dev](https://containers.dev/)):

```
{
  "name": "greeter",
  "image": "mcr.microsoft.com/devcontainers/python:3.13",
  "postCreateCommand": "pip install uv && uv sync",
  "customizations": {
    "vscode": { "extensions": ["charliermarsh.ruff", "ms-python.python"] }
  }
}
```

(**Not run**: it needs VS Code or Codespaces.) A new contributor opens the repository and gets a ready environment, identical to everyone else's, without installing anything but the editor and Docker.

## 13.9 Image security checklist

1. **Pin base images** to a version tag (`python:3.13-slim`), or to a digest (`@sha256:...`) for full reproducibility. Rebuild regularly to pick up security fixes.
2. **Use minimal bases**: slim, Alpine, distroless or `scratch`.
3. **Run as a non-root user** (`USER`), as in Section 13.3.
4. **Keep secrets out of images** (Section 13.6).
5. **Scan images** for known vulnerabilities with tools such as Docker Scout, Trivy or Grype, ideally in CI (Chapter 14).
6. **Use official or verified images** from trusted publishers.

## Exercises

1. Run `docker run -it --rm python:3.13-slim bash`, look around (`cat /etc/os-release`, `whoami`, `ps`), and exit. Confirm the container is gone with `docker ps -a`.
2. Build and run the `hello-web` image. Change the message in `app.py`, rebuild, and note which steps came from the cache.
3. Change the server to listen on `127.0.0.1` instead of `0.0.0.0`, rebuild, and try `curl`. Explain the result.
4. Write a Dockerfile for a Python project with dependencies that copies `pyproject.toml` first, and measure rebuild time after a code-only change.
5. Build the multi-stage C image. Then change the final stage to `FROM debian:stable-slim` and compare image sizes.
6. Write a `compose.yaml` with your app and a PostgreSQL database that keeps its data in a named volume. Stop and restart everything and check the data survived.
