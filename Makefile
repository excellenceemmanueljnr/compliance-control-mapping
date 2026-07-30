.PHONY: build check test validate run

build:
	python3 scripts/build.py

validate:
	python3 scripts/validate.py

check:
	python3 scripts/build.py --check

test: validate
	python3 -m unittest discover -s tests -v

run: build
	python3 app.py
