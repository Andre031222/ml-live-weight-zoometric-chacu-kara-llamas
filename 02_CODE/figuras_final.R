source("02_CODE/R/cargar.R")
source("02_CODE/R/figuras_v2.R")
source("02_CODE/R/figuras_v3.R")
source("02_CODE/R/figuras_final.R")
suppressPackageStartupMessages(library(readr))
options(llamas.idioma = "en", OutDec = ".")

llamas <- preparar_datos(config, correcciones_campo)$llamas
anidado <- leer_anidado("03_RESULTS/nested_2026-12-11")
oof <- oof_mejor(anidado, llamas)

sin_titulos <- function(p) {
  quitar <- theme(plot.title = element_blank(), plot.subtitle = element_blank())
  if (inherits(p, "patchwork")) p & quitar else p + quitar
}

figuras <- list(
  Figure_3 = list(\() figura_crecimiento(llamas), 17, 10.5),
  Figure_4 = list(\() figura_seleccion(llamas, anidado), 19, 11),
  Figure_5 = list(\() sin_titulos(figura6_anotada(anidado)), 19, 13),
  Figure_6 = list(\() sin_titulos(figura7_v3(oof, anidado$resumen)), 19, 11),
  Figure_7 = list(\() sin_titulos(figura9_v3(oof)), 19, 8),
  Figure_8 = list(\() figura_disenos(), 18, 8.5),
  Figure_9 = list(\() figura_medidas(), 19, 9.5),
  Figure_S1 = list(\() sin_titulos(figura8_v3(oof)), 19, 11),
  Figure_S2 = list(\() sin_titulos(figura10_v3(anidado)), 17, 9)
)
pedidas <- commandArgs(trailingOnly = TRUE)
for (nombre in if (length(pedidas)) pedidas else names(figuras)) {
  f <- figuras[[nombre]]
  exportar_v2(f[[1]](), nombre, f[[2]], f[[3]], "03_RESULTS/figures_final")
}
