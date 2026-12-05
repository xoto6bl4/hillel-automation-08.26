# Lesson 24: Testing a Python app with Docker and PostgreSQL

The app (`homework_24.py`) squares an integer and saves the input and result in PostgreSQL. The test suite uses a real PostgreSQL instance to verify the connection, insert, select, update, and delete operations.

Docker isolates Python, its packages, and PostgreSQL from the host. The Dockerfiles specify the Python and PostgreSQL versions to use without changing anything installed locally. The containers communicate on a private Docker network by name; no database port is published to the host.

## Manual setup with `docker run`

Start Docker Desktop and open PowerShell in `lesson_24`. Use the same PowerShell session for the following commands. The password is generated locally, passed through the environment, and not stored in the source files.

```powershell
$env:POSTGRES_PASSWORD = [guid]::NewGuid().ToString('N')
docker build -t hillel-lesson24-app .
docker build -f Dockerfile.postgres -t hillel-lesson24-db .
docker network create hillel-lesson24-net
docker run -d --name hillel-lesson24-db --network hillel-lesson24-net -e POSTGRES_PASSWORD hillel-lesson24-db
docker exec hillel-lesson24-db pg_isready -h 127.0.0.1 -U lesson_user -d lesson_db
```

Repeat `pg_isready` until it says `accepting connections`. Run the app and then the tests using the same image. Without an override, the image runs pytest.

```powershell
$dbArgs = @('--network', 'hillel-lesson24-net', '-e', 'POSTGRES_HOST=hillel-lesson24-db', '-e', 'POSTGRES_USER=lesson_user', '-e', 'POSTGRES_DB=lesson_db', '-e', 'POSTGRES_PASSWORD')
docker run --name hillel-lesson24-app @dbArgs hillel-lesson24-app python homework_24.py 7
docker run --name hillel-lesson24-tests @dbArgs hillel-lesson24-app
docker exec hillel-lesson24-db psql -U lesson_user -d lesson_db -c 'SELECT id, number, result FROM results ORDER BY id;'
docker ps -a --filter 'name=hillel-lesson24'
```

The app prints `Saved 7 squared = 49`, pytest reports `5 passed`, and the SQL query shows the saved row. The app and tests stop with `Exited (0)` when done; only the database stays running. If you rerun the app or tests, choose new container names or remove the existing stopped containers first.

## Alternative: Docker Compose

From the same directory, set the password as above if it is not already set. Compose builds the images, sets up its own network, and waits until PostgreSQL accepts connections. The app uses `db`, the Compose service name, as the database host.

```powershell
docker compose up -d --build --wait db
docker compose build app
docker compose run --rm app python homework_24.py 7
docker compose run --rm app
```

When you no longer need the test data, use `docker compose down --volumes` to remove the Compose containers, network, and their database data. To remove the manual setup and its data, use `docker rm -v hillel-lesson24-app hillel-lesson24-tests`, `docker rm -f -v hillel-lesson24-db`, then `docker network rm hillel-lesson24-net`.

## Screenshots for submission

- [Docker Desktop: Containers view](screenshots/04-docker-desktop-containers.png)
- [Docker Desktop: test container logs showing five passing tests](screenshots/05-docker-desktop-test-logs.png)
