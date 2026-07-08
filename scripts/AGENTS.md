# Scripts

Start and stop scripts for the Dockerized app. All are thin wrappers over
`docker compose` run from the project root.

- `start.sh` / `stop.sh` - Linux and Mac (bash)
- `start.ps1` / `stop.ps1` - Windows (PowerShell)

`start` builds the image and runs the container detached, serving the app at
http://localhost:8000. `stop` tears the container down.
