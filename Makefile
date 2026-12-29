.PHONY : clean dist run venv test

VENV = .venv

dist: trelby/names.txt.gz trelby/dict_en.dat.gz trelby/manual.html trelby/trelby.1.gz
	cp trelby/trelby.1.gz doc/

trelby/names.txt.gz: trelby/names.txt
	gzip -c trelby/names.txt > trelby/names.txt.gz

trelby/dict_en.dat.gz: trelby/dict_en.dat
	gzip -c trelby/dict_en.dat > trelby/dict_en.dat.gz

trelby/manual.html: doc/*
	make -C doc html && mv doc/manual.html trelby/

trelby/trelby.1.gz: doc/*
	make -C doc manpage && mv doc/trelby.1.gz trelby/

venv: $(VENV)/.requirements-installed

$(VENV)/.requirements-installed: requirements.txt
	python3 -m venv $(VENV_FLAGS) $(VENV)
	$(VENV)/bin/python -m pip install -r requirements.txt
	touch $@

run: dist venv
	$(VENV)/bin/python trelby.py

clean:
	rm -f trelby/*.pyc tests/*.pyc trelby/names.txt.gz trelby/dict_en.dat.gz trelby/manual.html trelby/trelby.1.gz doc/trelby.1.gz
	rm -rf build dist *.egg-info trelby/*.egg-info tests/__pycache__ trelby/__pycache__

test:
	pytest
