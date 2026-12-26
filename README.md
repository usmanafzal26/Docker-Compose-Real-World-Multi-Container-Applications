# Docker Compose: Real-World Multi-Container Applications

![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Python](https://img.shields.io/badge/Python-Flask-3776AB?logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/Database-MySQL_8.4-4479A1?logo=mysql&logoColor=white)
![Redis](https://img.shields.io/badge/Cache-Redis_7-DC382D?logo=redis&logoColor=white)

A hands-on DevOps project demonstrating how to build, configure, manage, and scale a multi-container application using Docker Compose.

This project moves beyond basic Docker commands and explores practical scenarios commonly encountered when deploying containerized applications.

---

## 1. Project Overview

The objective of this project is to build a multi-container application consisting of three interconnected services:

- **Flask:** A Python-based web application.
- **MySQL:** A relational database for persistent data storage.
- **Redis:** An in-memory data store used for caching.

Docker Compose manages the application stack, allowing all services to be configured and operated through a single YAML file.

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

## 2. Application Architecture

### Initial Architecture

The application consists of three independent services communicating through a Docker network.

```text
                  ┌─────────────────────┐
                  │   User / Browser    │
                  └──────────┬──────────┘
                             │ HTTP :5000
  ┌─ Docker Compose Network ─┼────────────────────────────┐
  │                          ▼                            │
  │               ┌─────────────────────┐                 │
  │               │ Flask Web App (web) │                 │
  │               └──────────┬──────────┘                 │
  │                          │                            │
  │             ┌────────────┴────────────┐               │
  │             │ db:3306                 │ redis:6379    │
  │             ▼                         ▼               │
  │  ┌─────────────────────┐   ┌─────────────────────┐    │
  │  │  MySQL Database     │   │  Redis Cache        │    │
  │  └─────────────────────┘   └─────────────────────┘    │
  └───────────────────────────────────────────────────────┘
```

### Services and Their Responsibilities

| Service | Technology | Purpose |
|---|---|---|
| Web | Python Flask | Handles application requests and business logic |
| Database | MySQL 8.4 | Stores persistent application data |
| Cache | Redis 7 Alpine | Provides fast in-memory data access |

### Application Access

The Flask application is exposed on:

`http://localhost:5000`

MySQL and Redis communicate with the Flask application through the internal Docker network.

---

## 3. Project Structure

The project follows a structure similar to the following:

```text
multi-container-app/
│
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
│
├── app.py
│
├── README.md
│
└── .gitignore
```

**File responsibilities:**

| File | Purpose |
|---|---|
| `docker-compose.yml` | Defines services, networks, volumes, dependencies and restart policies |
| `Dockerfile` | Contains instructions for building the Flask application image |
| `requirements.txt` | Defines Python dependencies |
| `app.py` | Contains the Flask application logic |
| `README.md` | Project documentation |
| `.gitignore` | Prevents unnecessary or sensitive files from entering Git |

---

# 4. Task 1: Build a Multi-Container Application

### Objective

Build a three-service application using Docker Compose.

### Services

**1. Flask Web Application**

The Flask application provides the application interface and communicates with MySQL and Redis.

**2. MySQL Database**

MySQL stores persistent application data.

The project uses MySQL 8.4.

**3. Redis Cache**

Redis provides an in-memory caching layer that can reduce repeated database queries and improve response times.

### Docker Compose

The Compose configuration defines how the services are built, configured, connected, and managed.

Example configuration:

```yaml
services:
  web:
    build: .
    ports:
      - "5000:5000"

  db:
    image: mysql:8.4
    restart: always

  redis:
    image: redis:7-alpine
```

The actual project configuration may include additional environment variables, volumes, networks, healthchecks, and labels.

### Commands Used

Start the complete application:

```bash
docker compose up -d
```

List running containers:

```bash
docker ps
```

View all containers:

```bash
docker ps -a
```

View service logs:

```bash
docker compose logs
```

Stop the application:

```bash
docker compose down
```

### Key Learning

Docker Compose allows multiple services to be managed as a single application stack instead of manually creating and connecting individual containers.

---

# 5. Task 2: Service Dependencies and Healthchecks

### Objective

Understand the difference between a container being started and an application being ready to accept connections.

### Problem

When Docker starts multiple services, the database container may start before MySQL has completed its initialization.

A Flask application that immediately attempts to connect to MySQL may encounter connection errors.

### Solution: Healthchecks

Docker healthchecks allow Docker to monitor whether a service is functioning properly.

Example MySQL healthcheck:

```yaml
db:
  image: mysql:8.4

  healthcheck:
    test:
      - CMD-SHELL
      - mysqladmin ping -h localhost -uroot -p"$${MYSQL_ROOT_PASSWORD}"
    interval: 10s
    timeout: 5s
    retries: 5
    start_period: 30s
```

The healthcheck periodically checks whether MySQL is responding.

### depends_on with service_healthy

```yaml
web:
  build: .

  depends_on:
    db:
      condition: service_healthy
```

This tells Docker Compose to wait until the database reports a healthy status before starting the dependent web service.

### Important Difference

| Configuration | Behaviour |
|---|---|
| `depends_on` | Controls service startup order |
| `condition: service_started` | Waits for the dependency to start |
| `condition: service_healthy` | Waits for the dependency's healthcheck to pass |

### Testing

Bring down the application:

```bash
docker compose down
```

Start it again:

```bash
docker compose up -d
```

Check the health status:

```bash
docker ps
```

Expected database status:

```text
app-mysql   Up (healthy)
```

### Key Learning

A running container does not necessarily mean that the application inside it is ready.

Healthchecks provide a way to monitor service readiness, while `depends_on` with `service_healthy` controls dependent service startup.

**Production consideration:** A healthcheck and startup dependency do not automatically guarantee that an application can recover from a database failure occurring later. Applications should also implement connection retries and reconnection handling.

---

# 6. Task 3: Docker Restart Policies

### Objective

Understand how Docker automatically handles containers that stop or unexpectedly terminate.

Docker provides four main restart policies.

| Policy | Behaviour |
|---|---|
| `no` | Never automatically restart |
| `always` | Restart automatically after termination |
| `unless-stopped` | Restart unless the container was explicitly stopped |
| `on-failure` | Restart when the container exits with a non-zero status |

### Configuration

Example:

```yaml
db:
  image: mysql:8.4
  restart: always
```

### Practical Experiment 1: Manual Container Termination

Execute:

```bash
docker compose kill db
```

Check the container:

```bash
docker ps -a
```

The container exits with status code 137.

This command explicitly kills the container. Docker treats this as a manual stop operation, so the restart policy does not immediately restart it while the daemon remains running.

### Practical Experiment 2: Unexpected Process Termination

Start MySQL:

```bash
docker compose up -d db
```

Terminate its main process from inside the container:

```bash
docker exec app-mysql sh -c 'kill -9 1'
```

Check:

```bash
docker ps -a
```

Docker detects the unexpected termination and applies the restart policy.

With a correctly configured restart policy, the container should start again.

### Practical Experiment 3: Verify Restart Count

```bash
docker inspect app-mysql \
  --format '{{.RestartCount}}'
```

Check the configured policy:

```bash
docker inspect app-mysql \
  --format '{{.HostConfig.RestartPolicy.Name}}'
```

### Practical Experiment 4: Compare always and unless-stopped

**Test A: Container was running before Docker daemon restart**

With either policy, Docker attempts to restart the container when the daemon restarts.

**Test B: Container was manually stopped before Docker daemon restart**

With `always`, Docker starts the container again after the daemon restarts.

With `unless-stopped`, Docker remembers the manual stop and leaves the container stopped.

### Restart Policy Comparison

| Scenario | always | unless-stopped |
|---|---|---|
| Unexpected process crash | Restart | Restart |
| Manual `docker stop` | Stays stopped initially | Stays stopped |
| Manual `docker kill` | Stays stopped initially | Stays stopped |
| Daemon restarts after manual stop | Restarts | Remains stopped |
| Daemon restarts while previously running | Restarts | Restarts |

### Key Learning

Restart policies help improve container availability, but different policies behave differently when containers are intentionally stopped.

They are not a replacement for application monitoring, healthchecks, or proper failure recovery.

---

# 7. Task 4: Custom Dockerfiles in Compose

### Objective

Build a custom Docker image for the Flask application instead of relying on a pre-built application image.

### Dockerfile

The Dockerfile defines the environment and instructions required to package the application.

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

### Docker Compose Build Configuration

```yaml
web:
  build:
    context: .
    dockerfile: Dockerfile

  ports:
    - "5000:5000"
```

### Rebuild After Code Changes

After modifying the Flask application, rebuild and recreate the service:

```bash
docker compose up -d --build web
```

Check the running container:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs web
```

### Key Learning

Dockerfiles provide repeatable image-building instructions.

Using `build:` in Docker Compose allows developers to build custom application images directly from their project source.

The `--build` flag rebuilds the image before starting the service.

---

# 8. Task 5: Named Networks, Volumes and Labels

### Objective

Organize container communication, persistent storage, and service identification.

## A. Custom Docker Networks

Docker networks allow containers to communicate with each other.

Example:

```yaml
services:
  web:
    networks:
      - app-network

  db:
    networks:
      - app-network

  redis:
    networks:
      - app-network

networks:
  app-network:
    driver: bridge
```

### Why use custom networks?

- Isolate application services.
- Control which services can communicate.
- Use service names for internal DNS resolution.
- Organize containers into logical groups.

For example, the Flask application can connect to MySQL using:

```text
db:3306
```

It does not need to know the database container's IP address.

## B. Named Volumes

Containers are designed to be replaceable.

If a MySQL container is removed, its writable container filesystem can also disappear.

Named volumes provide persistent storage outside the container's lifecycle.

Example:

```yaml
services:
  db:
    image: mysql:8.4

    volumes:
      - mysql-data:/var/lib/mysql

volumes:
  mysql-data:
```

### Why use named volumes?

- Preserve database files.
- Survive container removal and recreation.
- Separate application data from container lifecycle.
- Simplify persistent storage management.

Verify volumes:

```bash
docker volume ls
```

Inspect a volume:

```bash
docker volume inspect mysql-data
```

**Important:** `docker compose down` does not normally remove named volumes. The `-v` option removes Compose-managed named volumes and can delete database data.

## C. Docker Labels

Labels are key-value metadata attached to Docker resources.

Example:

```yaml
services:
  web:
    labels:
      project: multi-container-app
      environment: development
      component: frontend

  db:
    labels:
      project: multi-container-app
      component: database

  redis:
    labels:
      project: multi-container-app
      component: cache
```

### Why use labels?

- Organize Docker resources.
- Identify application components.
- Filter containers.
- Support monitoring and automation tools.

Find containers using a label:

```bash
docker ps --filter "label=project=multi-container-app"
```

Inspect labels:

```bash
docker inspect app-mysql
```

### Key Learning

Networks manage communication, volumes manage persistent data, and labels provide metadata for organization and automation.

---

# 9. Task 6: Scaling the Web Application

### Objective

Experiment with horizontal scaling by running multiple instances of the Flask web service.

Horizontal scaling means increasing the number of application instances to handle more incoming requests.

### Scaling Command

```bash
docker compose up -d --scale web=3
```

Check the running services:

```bash
docker compose ps
```

### What Happens?

Docker attempts to create three replicas of the Flask web application.

However, if the web service contains:

```yaml
ports:
  - "5000:5000"
```

All replicas attempt to publish the same host port.

Only one service can bind the same host IP and port combination at a time.

This can result in an error similar to:

```text
Bind for 0.0.0.0:5000 failed:
port is already allocated
```

### Why Does Simple Scaling Break with Port Mapping?

Each container has its own internal network namespace.

Therefore, multiple containers can listen on their own internal port 5000.

However, publishing the same host port for multiple containers creates a conflict.

For example:

```text
Host Machine
    |
    | Port 5000
    |
    +---- Web Replica 1:5000
    |
    +---- Web Replica 2:5000
    |
    +---- Web Replica 3:5000
```

The host cannot independently bind the same address and port to all three replicas.

### Solution: Reverse Proxy with Nginx

A reverse proxy provides a single entry point for incoming application traffic and forwards requests to available application replicas.

Nginx is commonly used as a reverse proxy and load balancer.

#### Proposed Scalable Architecture

```mermaid
flowchart TD
    U[Users / Browser]
    N[Nginx Reverse Proxy]

    W1[Flask Replica 1]
    W2[Flask Replica 2]
    W3[Flask Replica 3]

    DB[(MySQL)]
    R[(Redis)]

    U -->|HTTP :80| N

    N --> W1
    N --> W2
    N --> W3

    W1 --> DB
    W2 --> DB
    W3 --> DB

    W1 --> R
    W2 --> R
    W3 --> R

    subgraph Docker Compose Environment
        N
        W1
        W2
        W3
        DB
        R
    end
```

### How This Architecture Works

1. Users send HTTP requests to Nginx.
2. Nginx receives requests through one published host port.
3. Nginx forwards requests to the Flask application replicas.
4. The Flask replicas communicate with MySQL and Redis through the internal Docker network.
5. MySQL maintains persistent application data through a named volume.

Only Nginx needs to publish a host port.

The Flask replicas can communicate internally without publishing their application ports to the host.

### Example Nginx Configuration

```nginx
events {}

http {
    upstream flask_backend {
        server web1:5000;
        server web2:5000;
        server web3:5000;
    }

    server {
        listen 80;

        location / {
            proxy_pass http://flask_backend;

            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
    }
}
```

**Important:** This is a conceptual configuration for a three-instance architecture. Docker Compose service discovery and replica naming must be configured appropriately. For dynamically scaled Compose services, a common alternative is to use the service DNS name with Docker's internal DNS and a compatible load-balancing configuration.

### Key Learning

Creating multiple containers is not the same as distributing incoming traffic between them.

Horizontal scaling requires a traffic distribution mechanism such as a reverse proxy or load balancer.

---

# 10. Common Docker Compose Commands

| Command | Purpose |
|---|---|
| `docker compose up -d` | Start all services in the background |
| `docker compose down` | Stop and remove containers and networks |
| `docker compose ps` | Display Compose services |
| `docker compose logs` | Display service logs |
| `docker compose logs -f web` | Follow Flask logs |
| `docker compose restart` | Restart services |
| `docker compose up -d --build` | Rebuild and start services |
| `docker compose up -d --scale web=3` | Scale web service to three replicas |
| `docker compose kill db` | Send SIGKILL to the database container |
| `docker compose stop db` | Gracefully stop the database |
| `docker compose start db` | Start an existing stopped database container |
| `docker inspect app-mysql` | Inspect container configuration and state |
| `docker volume ls` | List Docker volumes |
| `docker network ls` | List Docker networks |

---

# 11. Skills and Concepts Learned

This project provided practical exposure to the following DevOps concepts:

| Area | Skills Practiced |
|---|---|
| Containerization | Dockerfiles and custom images |
| Orchestration | Docker Compose |
| Application architecture | Multi-container applications |
| Networking | Custom bridge networks and service discovery |
| Database management | MySQL and persistent volumes |
| Caching | Redis |
| Reliability | Restart policies |
| Monitoring | Container healthchecks |
| Dependencies | `depends_on` and service health |
| Image management | Rebuilding custom images |
| Scaling | Multiple application replicas |
| Load balancing | Reverse proxy architecture with Nginx |
| Organization | Docker labels |

---

# 12. Conclusion

This project demonstrates how Docker Compose can be used to build and manage a multi-container application.

Instead of running a single container, the application is separated into independent services, each responsible for a specific function.

The project explores important production-oriented concepts, including:

- Service orchestration and dependencies.
- Database readiness and health monitoring.
- Automatic container restart behaviour.
- Persistent database storage.
- Internal container networking.
- Custom image building.
- Horizontal scaling limitations.
- Reverse proxy and load-balancing architecture.

The main takeaway is that running containers is only one part of deploying an application.

A reliable containerized environment also requires proper service communication, persistent storage, failure recovery, health monitoring, and traffic management.

**Project:** Real-World Multi-Container Applications with Docker Compose  
**Learning Path:** DevOps Engineering | Docker | Container Orchestration | Application Deployment

---

## Author

**Usman Afzal**

