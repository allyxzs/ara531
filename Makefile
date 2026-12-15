# ARA 531 — Pets
.PHONY: test demo serve grafico assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara531 demo

serve:
	./bin/ara531 serve

grafico:
	./bin/ara531 grafico assets/grafico.svg

assets:
	python3 tools/make_assets.py

check: test demo
	./bin/ara531 grafico /tmp/grafico-531.svg
	diff assets/grafico.svg /tmp/grafico-531.svg

clean:
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
