PY=python
PIP=$(PY) -m pip
SRC=src
MAIN=$(SRC)/atmo.py
REQ=$(SRC)/requirements.txt
NAME=Atmo

.PHONY: all install build run dist help

all: help

install:
	$(PIP) install -r $(REQ)

build:
	pyinstaller --onedir --noconsole --noconfirm --name $(NAME) $(MAIN)

	$(PY) -c "import shutil, pathlib; \
	src = pathlib.Path('src/sound'); \
	dst = pathlib.Path('dist/$(NAME)/sound'); \
	dst.exists() and shutil.rmtree(dst); \
	shutil.copytree(src, dst); \
	print('Copied sound folder to', dst)"

run:
	$(PY) $(MAIN)

dist: build
	cd dist && zip -r $(NAME).zip $(NAME)

clean:
    $(PY) -c "import shutil; \
    shutil.rmtree('build', ignore_errors=True); \
    shutil.rmtree('dist', ignore_errors=True)"

help:
	@echo "Targets: install build run dist help"