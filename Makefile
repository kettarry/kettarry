.PHONY: ci refresh
ci:
	git diff --cached --check "$$(git hash-object -t tree /dev/null)"
	python3 -B -m unittest -v
	bash tests/publication.sh

refresh:
	python3 -B catalog.py
