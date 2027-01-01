.PHONY: ci refresh
ci:
	git diff --cached --check "$$(git hash-object -t tree /dev/null)"
	python3 -B -m unittest -v

refresh:
	python3 -B catalog.py
