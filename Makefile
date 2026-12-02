check_env:
	docker compose --env-file .env.template.docker run --build --rm check-env

dup:
	make check_env
	docker compose --env-file .env.docker up app -d

dbuild:
	make check_env
	docker compose --env-file .env.docker build --no-cache app

ddown:
	make check_env
	docker compose --env-file .env.docker down --remove-orphans

app_bash:
	make check_env
	docker compose --env-file .env.docker exec app bash

dtest:
	make check_env
	docker compose --env-file .env.docker exec app tox -e py314-django52

dtest_all:
	make check_env
	docker compose --env-file .env.docker exec app tox
