# Docker-in-DevContainer Notes (Context7)

Last updated: 2026-02-07
Primary source: `/docker/docs` via Context7.

## Practical model used here
- Install Docker CLI inside the dev container.
- Mount host Docker socket into the dev container.
- Use Docker daemon on host/Desktop; do not run full daemon in container for this setup.

## Socket mount caveat
- Socket mount grants strong host-level control to the container user.
- Treat this as trusted development only.
- If permissions fail, align container user group with socket GID.

## Recommended checks inside container
```bash
docker version
docker ps
```

## Source links
- [Context7 library: /docker/docs](https://context7.com/docker/docs)
- [Docker docs repository](https://github.com/docker/docs)
