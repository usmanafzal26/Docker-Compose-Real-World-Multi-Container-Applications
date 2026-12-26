# Docker Compose: Real-World Multi-Container Applications

A hands-on Docker Compose project demonstrating how to build, configure, connect, and manage a multi-container application using **Flask, MySQL, and Redis**.

This project is part of my DevOps learning journey and focuses on practical Docker Compose concepts used in real-world application environments.

## Project Overview

The application consists of three independent services:

- **Flask:** Handles application logic and HTTP requests.
- **MySQL:** Stores application data in a relational database.
- **Redis:** Provides an in-memory caching service.

Docker Compose manages all three services and allows them to communicate through a shared Docker network.

## Technologies Used

| Technology | Purpose |
|---|---|
| Docker | Containerization |
| Docker Compose | Multi-container orchestration |
| Python / Flask | Web application |
| MySQL 8.4 | Relational database |
| Redis 7 Alpine | In-memory cache |
| Linux | Development environment |

### Project Objectives

- Build and run multiple interconnected containers.
- Understand service dependencies using `depends_on`.
- Implement database healthchecks.
- Configure and test Docker restart policies.
- Build custom Docker images using Dockerfiles.
- Create custom Docker networks.
- Persist database data using named volumes.
- Organize services using Docker labels.
- Experiment with horizontal scaling.
- Understand why reverse proxies and load balancers are important when scaling applications.

---

```
```
### Services and Their Responsibilities
## Initial Architecture

The application consists of three independent services communicating through a Docker network.

```mermaid
flowchart TD
    U["User / Browser"]
    W["Flask Web Application"]
    D[("MySQL Database")]
    R[("Redis Cache")]

    U -->|"HTTP :5000"| W
    W -->|"Database Connection"| D
    W -->|"Cache Connection"| R

    subgraph Docker_Compose["Docker Compose Environment"]
        W
        D
        R
    end
```

### How the Architecture Works

1. The user accesses the Flask application through port `5000`.
2. Flask processes incoming requests.
3. Flask communicates with MySQL to store or retrieve application data.
4. Flask communicates with Redis for caching.
5. Docker Compose manages the lifecycle and networking of all services.

**Important:** MySQL and Redis communicate with Flask using their Docker Compose service names, rather than requiring their internal ports to be exposed publicly.

## Project Tasks and Implementation

### Task 1: Build a Three-Service Application

Created a multi-container application containing:

- Flask web application
- MySQL database
- Redis cache

**Purpose:** Understand how multiple independent containers work together to provide a complete application.

### Task 2: Service Dependencies and Health Checks

Configured service dependencies using `depends_on` and MySQL health checks.

Example:

```yaml
depends_on:
  db:
    condition: service_healthy
```

Example MySQL health check:

```yaml
healthcheck:
  test: ["CMD-SHELL", "mysqladmin ping -h localhost -uroot -p\"$${MYSQL_ROOT_PASSWORD}\""]
  interval: 10s
  timeout: 5s
  retries: 5
```

**Purpose:** Understand the difference between a container being started and a service being ready to accept connections.

The health check allows Docker Compose to wait for MySQL to become healthy before starting dependent services.

### Task 3: Container Restart Policies

Explored Docker restart policies:

| Restart Policy | Behavior |
|---|---|
| `no` | Does not automatically restart the container. |
| `always` | Restarts after unexpected exits and starts again when Docker restarts. |
| `unless-stopped` | Restarts after unexpected exits unless manually stopped. |
| `on-failure` | Restarts when the container exits with a non-zero exit code. |

Example:

```yaml
restart: unless-stopped
```

Tested container behavior using Docker commands.

Check running containers:

```bash
docker compose ps
```

Inspect restart policy:

```bash
docker inspect app-mysql --format '{{.HostConfig.RestartPolicy.Name}}'
```

Stop a service manually:

```bash
docker compose stop db
```

Test an unexpected main-process failure:

```bash
docker exec app-mysql sh -c 'kill -9 1'
```

Check the container status:

```bash
docker compose ps
```

**Purpose:** Understand how Docker handles unexpected container failures and how restart policies improve service availability.

**Note:** A manual `docker stop` or `docker kill` does not cause an immediate automatic restart while the Docker daemon remains running. The behavior also depends on the configured restart policy.

### Task 4: Custom Dockerfile and Image Rebuilding

Created a custom Dockerfile to define the Flask application's container image.

Example:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

Rebuild the application image:

```bash
docker compose build
```

Start the application:

```bash
docker compose up -d
```

**Purpose:** Understand how Docker images are built from Dockerfiles and how custom application images are integrated into Docker Compose.

### Task 5: Networks, Named Volumes, and Labels

Explored additional Docker Compose configuration features.

**Custom Networks**

Networks allow containers to communicate with one another.

Example:

```yaml
networks:
  app-network:
    driver: bridge
```

**Named Volumes**

Named volumes provide persistent storage for application data.

Example:

```yaml
volumes:
  mysql-data:
```

A named volume can be mounted into the MySQL container to preserve database files beyond the container lifecycle.

**Labels**

Labels attach metadata to Docker resources.

Example:

```yaml
labels:
  project: multi-container-app
  environment: development
```

**Purpose:** Understand container networking, persistent storage, and resource organization.

### Task 6: Scaling and Nginx Reverse Proxy

Explored horizontal scaling of the Flask web service.

Scale the web service:

```bash
docker compose up -d --scale web=3
```

Check the running containers:

```bash
docker compose ps
```

#### Why Does Port Mapping Become a Problem?

If every Flask replica uses the same host port mapping:

```yaml
ports:
  - "5000:5000"
```

Docker cannot bind all replicas to the same host port.

This demonstrates an important limitation when scaling services with fixed host-port mappings.

#### Proposed Solution: Nginx Reverse Proxy

A reverse proxy provides a single entry point and distributes incoming requests across multiple application instances.

The following diagram illustrates the proposed architecture. It is a conceptual design, not a claim that Nginx has already been deployed in this project.

```mermaid
flowchart TD
    U["User / Browser"]
    N["Nginx Reverse Proxy"]
    W1["Flask Replica 1"]
    W2["Flask Replica 2"]
    W3["Flask Replica 3"]
    D[("MySQL Database")]
    R[("Redis Cache")]

    U -->|"HTTP :80"| N

    N --> W1
    N --> W2
    N --> W3

    W1 --> D
    W2 --> D
    W3 --> D

    W1 --> R
    W2 --> R
    W3 --> R

    subgraph Docker_Compose["Docker Environment"]
        N
        W1
        W2
        W3
        D
        R
    end
```

### How Nginx Helps

1. The user sends an HTTP request to Nginx.
2. Nginx receives the request through a single exposed port.
3. Nginx forwards requests to available Flask application instances.
4. Flask instances communicate with the shared MySQL and Redis services.
5. Nginx helps distribute incoming application traffic.

**Purpose:** Understand horizontal scaling, reverse proxies, load balancing, and why production-style deployments often use a reverse proxy in front of application containers.

## Useful Docker Commands

| Command | Description |
|---|---|
| `docker compose up -d` | Start services in detached mode |
| `docker compose down` | Stop and remove containers and networks |
| `docker compose ps` | Display service status |
| `docker compose logs` | Display service logs |
| `docker compose logs -f` | Follow service logs |
| `docker compose restart` | Restart services |
| `docker compose build` | Build or rebuild images |
| `docker compose pull` | Pull service images |
| `docker compose config` | Validate and display Compose configuration |
| `docker ps -a` | List all containers |
| `docker images` | List local images |
| `docker volume ls` | List Docker volumes |
| `docker network ls` | List Docker networks |

## Project Structure

```text
multi-container-app/
│
├── app.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

**Note:** The `.env` file contains environment-specific configuration and should not be committed if it contains passwords or other secrets.

## Key Concepts Learned

Through this project, I practiced:

- Building multi-container applications.
- Managing services with Docker Compose.
- Configuring service dependencies.
- Implementing container health checks.
- Understanding Docker restart policies.
- Building custom Docker images.
- Configuring Docker networks.
- Using named volumes for persistent storage.
- Applying Docker labels.
- Scaling application services.
- Understanding reverse proxies and load balancing with Nginx.

## Running the Project

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate into the project:

```bash
cd multi-container-app
```

Create your local `.env` file with the required environment variables.

Build and start the application:

```bash
docker compose up -d --build
```

Check the running services:

```bash
docker compose ps
```

Access the Flask application:

```text
http://localhost:5000
```

Stop the application:

```bash
docker compose down
```

**Note:** `docker compose down` does not normally remove named volumes. Avoid using `docker compose down -v` unless you intend to delete the associated persistent data.

## Conclusion

This project demonstrates how to build and manage a multi-container application using Docker Compose.

It provided practical experience with service communication, health checks, restart policies, custom images, persistent storage, networking, and application scaling.

These concepts form an important foundation for more advanced DevOps topics, including container orchestration, Kubernetes, CI/CD pipelines, and production deployment architectures.

---

**Author:** Usman Afzal


