PY=python
MANAGE=$(PY) manage.py

.PHONY: run migrate makemigrations superuser collectstatic seed test start restart status

run:
	$(MANAGE) runserver 0.0.0.0:8080

migrate:
	$(MANAGE) migrate

makemigrations:
	$(MANAGE) makemigrations

superuser:
	$(MANAGE) createsuperuser

collectstatic:
	$(MANAGE) collectstatic --noinput

seed:
	$(MANAGE) seed_demo

test:
	pytest -q

start:
	sudo systemctl start wms

restart:
	sudo systemctl restart wms

status:
	sudo systemctl status wms --no-pager

