.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara746 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara746 demo

grafico:
	./bin/ara746 grafico assets/grafico.svg

serve:
	./bin/ara746 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara746 grafico /tmp/ara746-grafico-check.svg
	diff assets/grafico.svg /tmp/ara746-grafico-check.svg
	./bin/ara746 demo > /dev/null
	./bin/ara746 verificar exemplo/cadeia.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
