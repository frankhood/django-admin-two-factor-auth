ARG PYTHON_VERSION=3.14

FROM python:${PYTHON_VERSION}-slim-bookworm

ARG DOCKER_USER_NAME=dockeruser
ARG DOCKER_USER_ID=1000
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    ssh-client \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd -g $DOCKER_USER_ID $DOCKER_USER_NAME && \
    useradd --shell /bin/bash -m -u $DOCKER_USER_ID -g $DOCKER_USER_NAME $DOCKER_USER_NAME

RUN pip install tox tox-uv

USER $DOCKER_USER_NAME

# Mount points of the uv volumes, created here so that they belong to the user.
RUN mkdir -p /home/$DOCKER_USER_NAME/.local/share/uv /home/$DOCKER_USER_NAME/.cache/uv
