library(ordinal)
library(emmeans)

run_mixed_ordered_logit <- function(df, y_col, x_cols, random_col = "ResponseId") {
  df[[y_col]] <- factor(df[[y_col]], ordered = TRUE)
  f <- as.formula(paste(y_col, "~", paste(x_cols, collapse = " + "), "+ (1 |", random_col, ")"))
  model <- clmm(f, data = df, link = "logit")

  ct <- as.data.frame(coef(summary(model)))
  ct$vari <- rownames(ct)
  colnames(ct) <- c("coef", "std_err", "z", "p_val", "vari")
  ct$low_b <- ct$coef - 1.96 * ct$std_err
  ct$up_b <- ct$coef + 1.96 * ct$std_err
  ct <- ct[!grepl("\\|", ct$vari), ]
  ct <- ct[order(ct$coef), c("vari", "coef", "std_err", "z", "p_val", "low_b", "up_b")]
  ct$y_col <- y_col
  rownames(ct) <- NULL

  list(model = model, coefs = ct)
}

get_emmeans <- function(model, spec, by = NULL, mode = "prob") {
  em <- emmeans(model, specs = spec, by = by, mode = mode)
  list(emmeans = em, contrasts = pairs(em, by = by))
}
