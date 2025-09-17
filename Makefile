.PHONY: up down aws-local aws-deploy test

up:
	./run.sh

down:
	docker compose down || true

aws-local:
	RUN_MODE=aws ./run.sh

aws-deploy:
	RUN_MODE=aws ./deploy.sh

test:
	./test.sh
