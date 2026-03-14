#FROM python:3.14-slim
FROM ghcr.io/astral-sh/uv:python3.14-trixie-slim
#FROM ghcr.io/astral-sh/uv:python3.12-trixie-slim

LABEL version="1.2"
LABEL description="Basic django container"

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        sqlite3 ieee-data \
    && rm -rf /var/lib/apt/lists/*

# # Install uv (why not use apt?)
# COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/


# Copy the project into the image
COPY . /app

# Disable development dependencies
ENV UV_NO_DEV=1

# Sync the project into a new environment, asserting the lockfile is up to date
WORKDIR /app
RUN uv sync --locked
#RUN uv sync --frozen --no-cache


# This is mostly useless, as the volume doesn't persist.
# Use it to check for runtime errors.  Manually rerun migrate with -v option.
VOLUME ["/opt/db"]
RUN rm -f db.sqlite3 && ln -s /opt/db/db.sqlite3 && uv run manage.py migrate

EXPOSE 8000/tcp
STOPSIGNAL SIGTERM
ENTRYPOINT ["uv", "run", "manage.py"]
CMD ["runserver", "0.0.0.0:8000"]
