leer_r1 <- function(carpeta = "03_RESULTS/nested_2026-12-11") {
  csv <- file.path(carpeta, "csv")
  list(
    curva = read_csv(file.path(carpeta, "curve_predictors.csv"), show_col_types = FALSE),
    aleatorio = read_csv(file.path(csv, "folds_C.csv"), show_col_types = FALSE),
    edad = read_csv(file.path(csv, "folds_C_loao.csv"), show_col_types = FALSE),
    oof_edad = read_csv(file.path(csv, "oof_C_loao.csv"), show_col_types = FALSE)
  )
}

panel_conjunto <- function(x) factor(html_conjunto(x), levels = html_conjunto(CONJUNTOS))

figura_curva <- function(r1) {
  medias <- r1$curva |> group_by(dataset, model, p) |>
    summarise(RMSE = mean(RMSE), .groups = "drop") |>
    group_by(dataset) |> mutate(umbral = 1.05 * min(RMSE)) |> ungroup()
  corte <- medias |> filter(RMSE <= umbral) |> group_by(dataset) |> slice_min(p, n = 1) |> ungroup()
  modelo <- distinct(medias, dataset, model)
  panel <- function(x) factor(html_panel(sprintf("%s (%s)", x, modelo$model[match(x, modelo$dataset)])),
                              levels = html_panel(sprintf("%s (%s)", CONJUNTOS, modelo$model[match(CONJUNTOS, modelo$dataset)])))
  panel_conjunto <- panel
  datos <- mutate(r1$curva, conjunto = panel_conjunto(dataset))
  ggplot(datos, aes(p, RMSE)) +
    stat_lineribbon(aes(fill = after_stat(.width)), .width = c(0.5, 0.8), point_interval = "median_qi",
                    linewidth = 0, alpha = 0.9) +
    geom_hline(data = mutate(medias, conjunto = panel_conjunto(dataset)) |> distinct(conjunto, umbral),
               aes(yintercept = umbral), linetype = "22", linewidth = 0.3, colour = "grey40") +
    geom_line(data = mutate(medias, conjunto = panel_conjunto(dataset)), aes(colour = dataset), linewidth = 0.7) +
    geom_point(data = mutate(medias, conjunto = panel_conjunto(dataset)), aes(colour = dataset), size = 1.1) +
    geom_point(data = mutate(corte, conjunto = panel_conjunto(dataset)), aes(colour = dataset),
               shape = 21, fill = "white", size = 2.6, stroke = 0.9) +
    geom_text(data = mutate(corte, conjunto = panel_conjunto(dataset)),
              aes(x = 12.3, y = Inf, label = sprintf("%d measurements: %.2f kg", p, RMSE), colour = dataset),
              hjust = 1, vjust = 1.3, size = 2.3, fontface = "bold", family = "Helvetica") +
    facet_wrap(~conjunto, ncol = 4, scales = "free_y") +
    scale_fill_gradient(low = "grey80", high = "grey92", guide = "none") +
    scale_colour_manual(values = COLOR_CONJUNTO, guide = "none") +
    scale_x_continuous(breaks = c(1, 3, 6, 9, 12), limits = c(1, 12.3)) +
    scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, 0.12))) +
    labs(x = "Number of measurements (added in order of importance within each training fold)",
         y = "Nested RMSE (kg)",
         title = "Error of the best model as measurements are added",
         subtitle = "Line: mean over 30 outer folds; band: 50% and 80% of folds; dashed: 5% above the minimum; open circle: fewest measurements within that margin") +
    tema_v3() +
    theme(panel.grid.major.x = element_blank())
}

figura_validacion <- function(r1) {
  medias <- function(d) d |> group_by(dataset, model) |> summarise(RMSE = mean(RMSE), .groups = "drop")
  ambos <- inner_join(medias(r1$aleatorio), medias(r1$edad), by = c("dataset", "model"), suffix = c("_a", "_e")) |>
    group_by(dataset) |> mutate(rango_a = rank(RMSE_a), rango_e = rank(RMSE_e)) |> ungroup()
  datos <- ambos |> group_by(model) |>
    summarise(a = mean(rango_a), e = mean(rango_e), factor = median(RMSE_e / RMSE_a), .groups = "drop") |>
    mutate(familia = factor(FAMILIA[model], levels = names(COLOR_FAMILIA)),
           model = reorder(model, -e))
  ggplot(datos, aes(y = model)) +
    geom_segment(aes(x = a, xend = e, yend = model, colour = familia), linewidth = 0.9,
                 key_glyph = "point") +
    geom_point(aes(x = a), shape = 21, fill = "white", colour = "grey45", size = 2.2, stroke = 0.7) +
    geom_point(aes(x = e, colour = familia), size = 2.4) +
    geom_text(aes(x = 12.6, label = sprintf("×%.1f", factor)), hjust = 1, size = 2.6, family = "Helvetica",
              colour = "grey20") +
    annotate("text", x = 12.6, y = 11.75, label = "RMSE increase", hjust = 1, size = 2.4, family = "Helvetica",
             fontface = "bold", colour = "grey20") +
    scale_x_continuous(breaks = c(1, 3, 5, 7, 9, 11), limits = c(1, 12.6)) +
    scale_y_discrete(expand = expansion(add = c(0.6, 1.1))) +
    scale_colour_manual(values = COLOR_FAMILIA, name = NULL) +
    labs(x = "Mean rank across the seven groups (1 = lowest RMSE)", y = NULL,
         title = "Model ranking when a whole age class is held out",
         subtitle = "Open circle: random folds; filled circle: age held out; right: median RMSE ratio") +
    tema_v3() +
    theme(legend.position = "top", legend.justification = "left", panel.grid.major.y = element_blank())
}
