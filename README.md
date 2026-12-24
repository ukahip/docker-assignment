# DevCards: DevOps Flash Cards

DevCards is a small website for learning DevOps terms, built with Python and Flask, and run with Docker Compose.


![The app running](screenshots/app-running.png)

## Project structure

```text
devcards/                         
│
├── app.py                       
├── requirements.txt               
├── Dockerfile                     
├── compose.yaml                  
├── README.md
│
└── screenshots/
    ├── app-running.png
    ├── container-running.png
    ├── docker-build.png
    ├── docker-compose.png
    ├── docker-compose-up.png
    ├── docker-hub-push.png
    ├── docker-images.png
    ├── docker-network.png
    ├── docker-volumes.png
    ├── dockerhub-repository.png
    ├── volume-after-restart.png
    └── volume-test.png
```

## What the application does

The app shows a random flash card. Click the card to turn it over and see the meaning, a simple comparison and an example. Click **I learned this** to add 1 to your count, or **Next card** to see another one.

There are 45 cards on DevOps basics, Linux, Git, Docker, CI/CD, cloud and Terraform, Kubernetes, and monitoring and security.

The count is saved in a Redis database, so it is still there after a restart.

## How to start the application using Docker Compose

You need Docker Desktop, or Docker Engine with the Compose plugin.

```bash
git clone https://github.com/ukahip/docker-assignment.git
cd docker-assignment
docker compose up -d
```

Then open <http://localhost:8000>.

| Command | What it does |
| --- | --- |
| `docker compose up -d` | Starts both containers in the background |
| `docker compose ps` | Shows the running containers |
| `docker compose down` | Removes the containers and keeps the saved count |
| `docker compose down -v` | Removes the containers **and** the saved count |

## How to build and run it

You need to  build the image from the `Dockerfile` then you start the app with the commands below:

```bash
docker compose build
docker compose up -d
```

The `Dockerfile` starts from `python:3.13-slim`, installs the packages in `requirements.txt`, copies in `app.py`, and runs the app as a normal user instead of the administrator.

![Building the image](screenshots/docker-build.png)

![Docker images](screenshots/docker-images.png)

## The services

| Service | Image | Job |
| --- | --- | --- |
| `web` | `jadefoxprime/devcards:1.0` | The flash card website, on port 8000 |
| `redis` | `redis:8-alpine` | The database that saves the count |

![Docker Compose images and containers](screenshots/docker-compose.png)

![Both containers running](screenshots/container-running.png)

## How the Docker volume works

A container loses its data when it is deleted. To avoid that, Redis saves its data in a named volume called `redis-data`, which Docker keeps outside the container.

```yaml
volumes:
  - redis-data:/data
```

`/data` is the folder inside the container where Redis writes its files. The option `--appendonly yes` makes Redis write every change to disk.

![Docker volumes](screenshots/docker-volumes.png)

**Test:** I had 4 cards learned. I ran `docker compose down` to delete both containers, then `docker compose up -d` to create new ones. The count was still 4.

![Deleting and recreating the containers](screenshots/volume-test.png)

![The count after the restart](screenshots/volume-after-restart.png)

## How the containers communicate

Both containers are on a private Docker network called `app-net`. On this network, containers can find each other by service name, so the app connects to the database using the name `redis`:

```python
database = redis.Redis(host="redis", decode_responses=True)
```

Only the `web` service publishes a port (`8000:8000`). Redis publishes none, so it can be reached by containers on the network but not directly from the browser or from other computers.

```text
Browser --> localhost:8000 --> web --> redis --> redis-data volume
                               (network: app-net)
```

![Docker networks](screenshots/docker-network.png)

Docker Hub Link: https://hub.docker.com/r/jadefoxprime/devcards

The image is public and can be downloaded with:

```bash
docker pull jadefoxprime/devcards:1.0
```

The app uses Redis and Docker Compose is used to run it.

![Docker Hub repository](screenshots/dockerhub-repository.png)

## What I learned

An image contains the app, which was written in Python for this assignment, while a container is the running copy of the image.

I wanted to understand how the app kept the count after I clicked "I learned this", so I deleted the containers to test it. I discovered that Redis saves the count in a volume each time I click "I learned this". Docker keeps the volume outside the containers, so the count is still there even after the Redis container is deleted.

I also discovered the difference between these two commands:

```bash
docker compose down      # kept my count
docker compose down -v   # wiped my count, because it also deletes the volume
```

I had issues uploading my image to Docker Hub. It didn't work at first because I had to put my Docker Hub username in the image name in the compose.yaml file. After I changed it and built the image again, I could upload it.
EOF
