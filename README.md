# Tickets IT - Primera version FastAPI

Primera version limpia del sistema de tickets IT.

Esta version no incluye login, bloqueo de usuarios, administracion de usuarios ni reset de contrasenas. Es una base simple para trabajar el modelo inicial del sistema.

## Incluye

- FastAPI.
- PostgreSQL.
- Docker Compose.
- Portainer como interfaz grafica de Docker.
- Dashboard inicial.
- Datos demo.
- Asignacion automatica basica por especialidad y carga.

## Puertos

- App Tickets IT: http://SERVIDOR:8000
- Portainer HTTPS: https://SERVIDOR:9443
- Portainer HTTP: http://SERVIDOR:9000
- PostgreSQL: interno dentro de Docker.

## Levantar

```bash
cp .env.example .env
docker compose up -d --build
docker compose ps
```

## Detener

```bash
docker compose down
```

No uses `docker compose down -v` si quieres conservar la base de datos.

