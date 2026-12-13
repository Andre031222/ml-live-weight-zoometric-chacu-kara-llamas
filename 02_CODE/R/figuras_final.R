MEDIDAS <- c("ALCRU", "ALGRU", "ALAB", "LARDO", "LACU", "LAGRU", "PROF", "AMPLI", "ANGRU", "PETO", "PEAB", "PECAN")

figura_crecimiento <- function(llamas) {
  datos <- llamas |>
    mutate(edad = as.numeric(as.character(EDAD)),
           sexo = factor(ifelse(SEXO == "Macho", "Males", "Females"), levels = c("Males", "Females")))
  medias <- datos |> group_by(sexo, VARIE, edad) |>
    summarise(media = mean(PEVI), ee = sd(PEVI) / sqrt(n()), .groups = "drop") |>
    mutate(lo = media - qt(0.975, 11) * ee, hi = media + qt(0.975, 11) * ee)
  final <- filter(medias, edad == 5) |> mutate(media = media + ifelse(sexo == "Females", ifelse(VARIE == "K'ara", 2.5, -2.5), 0))
  arriba <- ggplot(datos, aes(edad, PEVI, colour = VARIE, fill = VARIE)) +
    ggbeeswarm::geom_quasirandom(size = 0.9, alpha = 0.45, width = 0.1, stroke = 0, dodge.width = 0.36) +
    geom_ribbon(data = medias, aes(y = media, ymin = lo, ymax = hi), alpha = 0.2, colour = NA) +
    geom_line(data = medias, aes(y = media), linewidth = 0.9) +
    geom_point(data = medias, aes(y = media), shape = 21, colour = "white", size = 2.5, stroke = 0.6) +
    geom_text(data = final, aes(y = media, label = VARIE), hjust = 0, nudge_x = 0.28, size = 2.8, fontface = "bold",
              family = "Helvetica") +
    facet_wrap(~sexo) +
    scale_colour_manual(values = COLORES_RAZA, guide = "none") +
    scale_fill_manual(values = COLORES_RAZA, guide = "none") +
    scale_x_continuous(breaks = 1:5, limits = c(0.7, 5.95)) +
    scale_y_continuous(breaks = seq(40, 140, 20)) +
    labs(x = NULL, y = "Live weight (kg)", tag = "a") +
    tema_v3() +
    theme(panel.grid.major.x = element_blank(), axis.text.x = element_blank(), axis.ticks.x = element_blank(),
          strip.text = element_markdown(face = "bold", size = 9))
  dif <- datos |> group_by(sexo, edad) |>
    summarise(prueba = list(t.test(PEVI[VARIE == "K'ara"], PEVI[VARIE == "Ch'acu"])), .groups = "drop") |>
    mutate(d = map_dbl(prueba, \(p) unname(p$estimate[1] - p$estimate[2])), lo = map_dbl(prueba, \(p) p$conf.int[1]),
           hi = map_dbl(prueba, \(p) p$conf.int[2]), distinto = lo > 0 | hi < 0)
  abajo <- ggplot(dif, aes(edad, d)) +
    geom_hline(yintercept = 0, colour = "grey45", linewidth = 0.35) +
    geom_linerange(aes(ymin = lo, ymax = hi), colour = "grey35", linewidth = 0.6) +
    geom_point(aes(fill = distinto), shape = 21, size = 2.3, colour = "grey25", stroke = 0.6) +
    geom_text(aes(label = sprintf("%+.1f", d)), nudge_x = 0.14, nudge_y = 2.6, hjust = 0, size = 2.3, colour = "grey25", family = "Helvetica") +
    facet_wrap(~sexo) +
    scale_fill_manual(values = c("FALSE" = "white", "TRUE" = "grey25"), guide = "none") +
    scale_x_continuous(breaks = 1:5, limits = c(0.7, 5.95)) +
    labs(x = "Age (years)", y = "K'ara − Ch'acu (kg)", tag = "b") +
    tema_v3() +
    theme(panel.grid.major.x = element_blank(), strip.text = element_blank())
  arriba / abajo + plot_layout(heights = c(2.3, 1))
}

figura_seleccion <- function(llamas, anidado) {
  variables <- c("PEVI", MEDIDAS)
  matriz <- function(raza) {
    cor(filter(llamas, VARIE == raza)[, variables], method = "spearman") |> as.data.frame() |>
      tibble::rownames_to_column("fila") |> pivot_longer(-fila, names_to = "columna", values_to = "r") |> mutate(raza = raza)
  }
  celdas <- bind_rows(matriz("K'ara"), matriz("Ch'acu")) |>
    mutate(i = match(fila, variables), j = match(columna, variables)) |>
    filter((raza == "K'ara" & j > i) | (raza == "Ch'acu" & j < i)) |>
    mutate(filtro = r >= 0.75)
  a <- ggplot(celdas, aes(j, i, fill = r)) +
    geom_tile(colour = "white", linewidth = 0.5) +
    geom_text(aes(label = sub("^0", "", sprintf("%.2f", r)), colour = r > 0.8), size = 1.95, family = "Helvetica") +
    annotate("tile", x = 1:13, y = 1:13, fill = "grey92", colour = "white") +
    annotate("rect", xmin = 0.5, xmax = 13.5, ymin = 0.5, ymax = 1.5, fill = NA, colour = AZUL, linewidth = 0.6) +
    annotate("rect", xmin = 0.5, xmax = 1.5, ymin = 0.5, ymax = 13.5, fill = NA, colour = NARANJA, linewidth = 0.6) +
    scale_fill_gradientn(colours = c("#ffffff", "#e3ebf3", "#a9c1d9", "#4f7fae", "#173f69"), values = c(0, 0.4, 0.6, 0.8, 1),
                         limits = c(0.39, 1), breaks = seq(0.4, 1, 0.2), name = "Spearman's r") +
    scale_colour_manual(values = c("FALSE" = "grey20", "TRUE" = "white"), guide = "none") +
    scale_x_continuous(breaks = 1:13, labels = variables, position = "top", expand = c(0, 0)) +
    scale_y_reverse(breaks = 1:13, labels = variables, expand = c(0, 0)) +
    coord_equal(clip = "off") +
    labs(x = NULL, y = NULL, tag = "a",
         caption = sprintf("<span style='color:%s'>**K'ara: upper triangle**</span> &nbsp;&nbsp; <span style='color:%s'>**Ch'acu: lower triangle**</span>", AZUL, NARANJA)) +
    tema_v3() +
    theme(axis.text.x.top = element_text(angle = 90, hjust = 0, vjust = 0.5, size = 6.5), axis.text.y = element_markdown(size = 6.5),
          axis.line = element_blank(), axis.ticks = element_blank(), panel.grid = element_blank(),
          plot.caption = element_markdown(size = 7.5, hjust = 0.5), legend.position = "bottom",
          legend.key.width = unit(9, "mm"), legend.key.height = unit(2.2, "mm"), legend.title = element_text(size = 7, vjust = 1))
  nombres <- c(A = "|r| ≥ 0.75 filter", B = "guided 0.95 filter", C = "all 12 measurements")
  puntos <- imap_dfr(anidado$pliegues, \(d, s) filter(d, rep < 3) |> group_by(dataset, model) |>
                       summarise(RMSE = mean(RMSE), .groups = "drop") |> group_by(dataset) |> slice_min(RMSE, n = 1) |>
                       mutate(estrategia = s)) |> ungroup() |>
    mutate(conjunto = factor(html_conjunto(dataset), levels = rev(html_conjunto(CONJUNTOS))),
           estrategia = factor(nombres[estrategia], levels = nombres))
  rango <- puntos |> group_by(conjunto) |> summarise(lo = min(RMSE), hi = max(RMSE))
  b <- ggplot(puntos, aes(RMSE, conjunto)) +
    geom_segment(data = rango, aes(x = lo, xend = hi, yend = conjunto), colour = "grey82", linewidth = 2.6, lineend = "round") +
    geom_point(aes(fill = estrategia, shape = estrategia), size = 3, colour = "white", stroke = 0.5) +
    geom_text(data = filter(puntos, estrategia == nombres["A"]), aes(label = sprintf("%.1f", RMSE)), nudge_y = 0.3, hjust = 0.3, size = 2.3,
              colour = "#b3361b", family = "Helvetica") +
    geom_text(data = filter(puntos, estrategia == nombres["C"]), aes(label = sprintf("%.1f", RMSE)), nudge_y = 0.3, hjust = 0.8, size = 2.3,
              colour = "#173f69", family = "Helvetica") +
    scale_shape_manual(values = c(21, 23, 21), name = NULL) +
    scale_fill_manual(values = c("#d9573b", "#e3b341", "#173f69"), name = NULL) +
    scale_x_continuous(limits = c(0, 11), breaks = seq(0, 10, 2), expand = expansion(mult = c(0.01, 0.02))) +
    guides(fill = guide_legend(nrow = 3)) +
    labs(x = "RMSE of the best model (kg)", y = NULL, tag = "b") +
    tema_v3() +
    theme(legend.position = "inside", legend.position.inside = c(0.8, 0.52), legend.text = element_text(size = 7),
          legend.background = element_rect(fill = "white", colour = NA), panel.grid.major.y = element_blank())
  a + b + plot_layout(widths = c(1.25, 1))
}

figura_disenos <- function(carpeta = "03_RESULTS/nested_2026-12-11/csv") {
  disenos <- c("Random\nfolds", "Similar\n(1 cm)", "Similar\n(2 cm)", "Age\nheld out")
  datos <- map2_dfr(c("folds_C", "folds_C_grp1", "folds_C_grp2", "folds_C_loao"), disenos, \(f, n)
    read_csv(file.path(carpeta, paste0(f, ".csv")), show_col_types = FALSE) |> group_by(dataset, model) |>
      summarise(RMSE = mean(RMSE), .groups = "drop") |> mutate(diseno = n)) |>
    mutate(x = match(diseno, disenos))
  mejor <- datos |> group_by(dataset, x) |> summarise(RMSE = min(RMSE), .groups = "drop") |> mutate(tipo = "Best model")
  lineal <- datos |> filter(model == "MLR") |> transmute(dataset, x, RMSE, tipo = "Linear regression")
  resumen <- bind_rows(mejor, lineal) |> group_by(tipo, x) |> summarise(med = median(RMSE), lo = min(RMSE), hi = max(RMSE), .groups = "drop")
  tonos <- c("Best model" = "#173f69", "Linear regression" = "#c07a2c")
  a <- ggplot(resumen, aes(x, med, colour = tipo, fill = tipo)) +
    geom_linerange(aes(ymin = lo, ymax = hi), linewidth = 3.4, alpha = 0.25, position = position_dodge(0.42)) +
    geom_point(data = bind_rows(mejor, lineal), aes(y = RMSE), size = 0.9, alpha = 0.6, position = position_dodge(0.42)) +
    geom_point(size = 2.9, shape = 21, colour = "white", stroke = 0.7, position = position_dodge(0.42)) +
    geom_text(aes(label = sprintf("%.1f", med), hjust = ifelse(tipo == "Best model", 1.55, -0.55)), size = 2.4, fontface = "bold", family = "Helvetica",
              position = position_dodge(0.42), show.legend = FALSE) +
    scale_colour_manual(values = tonos, name = NULL) + scale_fill_manual(values = tonos, name = NULL) +
    scale_x_continuous(breaks = 1:4, labels = disenos, limits = c(0.45, 4.6)) +
    scale_y_log10(breaks = c(1, 2, 5, 10, 20)) +
    labs(x = NULL, y = "RMSE (kg, log scale)", tag = "a") +
    tema_v3() +
    theme(legend.position = "inside", legend.position.inside = c(0.27, 0.93), panel.grid.major.x = element_blank())
  rangos <- datos |> group_by(x, dataset) |> mutate(r = rank(RMSE)) |> group_by(x, model) |>
    summarise(r = mean(r), .groups = "drop") |> group_by(x) |> mutate(puesto = rank(r, ties.method = "first")) |> ungroup() |>
    mutate(clave = ifelse(model %in% c("ANN", "ENet", "Allometric", "KNN", "SVM", "XGBoost"), model, "otro"))
  color <- c(ANN = "#173f69", ENet = "#2f8f6b", Allometric = "#7bb662", KNN = "#d9573b", SVM = "#e08e45", XGBoost = "#a64d79", otro = "grey78")
  curva <- rangos |> arrange(model, x) |> group_by(model, clave) |>
    reframe(t = list(seq(0, 1, length.out = 40)), tramo = list(1:3)) |>
    select(model, clave) |> left_join(rangos |> select(model, x, puesto), by = "model") |>
    group_by(model) |> mutate(sig = lead(puesto)) |> filter(!is.na(sig)) |> ungroup() |>
    tidyr::crossing(u = seq(0, 1, length.out = 40)) |>
    mutate(xx = x + u, yy = puesto + (sig - puesto) * plogis((u - 0.5) * 11)) |> arrange(model, xx)
  b <- ggplot(rangos, aes(x, puesto, colour = clave)) +
    geom_path(data = filter(curva, clave == "otro"), aes(xx, yy, group = model), linewidth = 0.8) +
    geom_path(data = filter(curva, clave != "otro"), aes(xx, yy, group = model), linewidth = 1.5) +
    geom_point(size = 3.1) +
    geom_point(size = 1.2, colour = "white") +
    geom_text(data = filter(rangos, x == 1), aes(label = model), hjust = 1, nudge_x = -0.14, size = 2.5, fontface = "bold", family = "Helvetica") +
    geom_text(data = filter(rangos, x == 4), aes(label = model), hjust = 0, nudge_x = 0.14, size = 2.5, fontface = "bold", family = "Helvetica") +
    scale_colour_manual(values = replace(color, "otro", "grey70"), guide = "none") +
    scale_x_continuous(breaks = 1:4, labels = disenos, limits = c(0.2, 4.85)) +
    scale_y_reverse(breaks = 1:11) +
    labs(x = NULL, y = "Position by mean rank", tag = "b") +
    tema_v3() + theme(panel.grid = element_blank(), axis.line.y = element_blank(), axis.ticks.y = element_blank())
  a + b + plot_layout(widths = c(1, 1.15))
}

figura_medidas <- function(carpeta = "03_RESULTS/nested_2026-12-11") {
  shap <- read_csv(file.path(carpeta, "shap_values.csv"), show_col_types = FALSE)
  enjambre <- function(conjunto, letra, color) {
    d <- filter(shap, dataset == conjunto) |> group_by(variable) |>
      mutate(nivel = (rank(value) - 1) / (n() - 1), peso = mean(abs(shap))) |> ungroup()
    orden <- distinct(d, variable, peso) |> arrange(peso)
    d$variable <- factor(d$variable, levels = orden$variable)
    etiquetas <- setNames(sprintf("**%s** <span style='color:grey45'>%.1f</span>", orden$variable, orden$peso), orden$variable)
    ggplot(d, aes(shap, variable)) +
      geom_vline(xintercept = 0, colour = "grey55", linewidth = 0.35) +
      ggbeeswarm::geom_quasirandom(aes(colour = nivel), orientation = "y", width = 0.36, size = 0.75, stroke = 0) +
      scale_colour_gradientn(colours = c("#2166ac", "#9fb8d3", "#e8c9b5", "#c0392b"), breaks = c(0, 1), labels = c("small", "large"),
                             name = "Measurement") +
      scale_y_discrete(labels = etiquetas) +
      labs(x = "SHAP value (kg)", y = NULL, tag = letra, title = sprintf("<span style='color:%s'>**%s**</span> (%s)", color, conjunto, d$model[1])) +
      tema_v3() +
      theme(panel.grid.major.x = element_blank(), legend.key.width = unit(6, "mm"), legend.key.height = unit(2, "mm"),
            legend.title = element_text(size = 7, vjust = 1), plot.title.position = "panel")
  }
  curva <- read_csv(file.path(carpeta, "curve_predictors.csv"), show_col_types = FALSE) |> group_by(dataset, p) |>
    summarise(RMSE = mean(RMSE), .groups = "drop") |> group_by(dataset) |> mutate(rel = RMSE / min(RMSE)) |> ungroup() |>
    mutate(dataset = factor(dataset, levels = CONJUNTOS))
  corte <- curva |> filter(rel <= 1.05) |> group_by(dataset) |> slice_min(p, n = 1) |> ungroup()
  trazo <- c("solid", "22", "11", "solid", "22", "11", "solid")
  c <- ggplot(curva, aes(p, rel, colour = dataset, linetype = dataset)) +
    annotate("rect", xmin = 1, xmax = 12, ymin = 1, ymax = 1.05, fill = "grey85") +
    geom_line(linewidth = 0.75) +
    geom_point(data = corte, shape = 21, fill = "white", size = 2.3, stroke = 0.9, show.legend = FALSE) +
    scale_colour_manual(values = COLOR_CONJUNTO, name = NULL) +
    scale_linetype_manual(values = setNames(trazo, CONJUNTOS), name = NULL) +
    scale_x_continuous(breaks = c(1, 3, 6, 9, 12)) +
    scale_y_log10(breaks = c(1, 1.5, 2, 3, 5), labels = c("1×", "1.5×", "2×", "3×", "5×")) +
    labs(x = "Number of measurements", y = "RMSE relative to the lowest", tag = "c", title = "How many are needed") +
    tema_v3() +
    theme(legend.position = "inside", legend.position.inside = c(0.72, 0.76), legend.text = element_text(size = 6.5),
          legend.key.width = unit(7, "mm"), legend.key.height = unit(2.6, "mm"), legend.background = element_blank(), plot.title.position = "panel")
  (enjambre("K'ara", "a", AZUL) + enjambre("Ch'acu", "b", NARANJA) + plot_layout(guides = "collect") & theme(legend.position = "bottom")) -> dos
  wrap_elements(full = dos) + c + plot_layout(widths = c(2.05, 1))
}
