# make            the C code
# make check      its values and gradients against PyTorch
# make export     the network in owlglass.pt -> ../owlglass.css and the rest
CFLAGS=-O3 -march=native -ffast-math -fopenmp -shared -fPIC
all: fast.so seg.so
%.so: %.c
	$(CC) $(CFLAGS) $< -o $@ -lm
check: all
	python3 check.py
export: all
	python3 export.py v14 owlglass.pt build
	cp build/owlglass.css build/owlglass.svg build/owlglass.user.css build/bookmark.txt ..
	cp build/owlglass.js ../extension/
