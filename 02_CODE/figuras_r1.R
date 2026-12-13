source("02_CODE/R/cargar.R")
source("02_CODE/R/figuras_v2.R")
source("02_CODE/R/figuras_v3.R")
source("02_CODE/R/figuras_r1.R")
suppressPackageStartupMessages(library(readr))
options(llamas.idioma = "en", OutDec = ".")

llamas <- preparar_datos(config, correcciones_campo)$llamas
anidado <- leer_anidado("03_RESULTS/nested_2026-12-11")
oof <- oof_mejor(anidado, llamas)
r1 <- leer_r1()

sin_titulos <- function(p) {
  quitar <- theme(plot.title = element_blank(), plot.subtitle = element_blank())
  if (inherits(p, "patchwork")) p & quitar else p + quitar
}

figuras <- list(
  Figure_5 = list(figura5_pendientes(anidado), 16, 11),
  Figure_6 = list(figura6_anotada(anidado), 19, 14),
  Figure_7 = list(figura7_v3(oof, anidado$resumen), 19, 12),
  Figure_8 = list(figura8_v3(oof), 19, 12),
  Figure_9 = list(figura9_v3(oof), 19, 9),
  Figure_11 = list(figura10_v3(anidado), 17, 10),
  Figure_10 = list(figura_validacion(r1), 14, 9),
  Figure_12 = list(figura_curva(r1), 19, 11)
)
for (nombre in names(figuras)) {
  f <- figuras[[nombre]]
  exportar_v2(f[[1]], nombre, f[[2]], f[[3]], "03_RESULTS/figures_r1")
  exportar_v2(sin_titulos(f[[1]]), nombre, f[[2]], f[[3]] - 1, "03_RESULTS/figures_r1_envio")
}
