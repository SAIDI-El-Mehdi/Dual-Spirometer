# ================================================================
#  Makefile — SpiroSync Rapport LaTeX
#  Compilation : make  (ou make pdf)
#  Nettoyage   : make clean
# ================================================================

MAIN   = main
BIBER  = biber
LATEX  = pdflatex
FLAGS  = -interaction=nonstopmode -shell-escape

.PHONY: pdf clean

pdf:
	$(LATEX) $(FLAGS) $(MAIN)
	$(BIBER) $(MAIN)
	$(LATEX) $(FLAGS) $(MAIN)
	$(LATEX) $(FLAGS) $(MAIN)
	makeglossaries $(MAIN)
	$(LATEX) $(FLAGS) $(MAIN)
	@echo "✅ Compilation terminée : $(MAIN).pdf"

clean:
	rm -f *.aux *.bbl *.bcf *.blg *.glo *.gls *.glg *.ist
	rm -f *.lof *.lot *.log *.out *.run.xml *.toc *.acn *.acr
	rm -f *.alg *.fdb_latexmk *.fls *.synctex.gz
	rm -f chapters/*.aux
	@echo "✅ Nettoyage terminé"
