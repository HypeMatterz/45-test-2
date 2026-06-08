library(ordinal)

df <- read.csv("../Main_Data_long_clean_std.csv")
df$Trust <- factor(df$Trust, ordered = TRUE)
df$Artificiality <- factor(df$Artificiality)

controls <- c(
  "Respondent_Gender_bin",
  "AgeGrp_36_55", "AgeGrp_56_65", "AgeGrp_66.",
  "Income_Low", "Income_Lower.Middle",
  "Income_Upper.Middle", "Income_Upper",
  "PolViews_Conservative", "PolViews_Liberal",
  "PolViews_Not.Comfortable.Sharing", "PolViews_Very.Conservative",
  "PolViews_Very.Liberal",
  "Region_Midwest", "Region_Northeast", "Region_West"
)

predict_mean_trust <- function(model, ref_df, fixed = list()) {
  beta <- model$beta
  thresholds <- model$Theta
  nm <- names(beta)
  profile <- setNames(rep(0, length(nm)), nm)
  for (n in nm) {
    if (n %in% colnames(ref_df))
      profile[n] <- mean(ref_df[[n]], na.rm = TRUE)
  }
  for (n in names(fixed)) {
    if (n %in% nm) profile[n] <- fixed[[n]]
  }
  eta <- sum(beta * profile)
  cum_p <- plogis(thresholds - eta)
  cat_p <- diff(c(0, cum_p, 1))
  sum(seq_along(cat_p) * cat_p)
}

art_dummies <- list(
  "1" = list(Artificiality2 = 0, Artificiality3 = 0, Artificiality4 = 0, Artificiality5 = 0),
  "2" = list(Artificiality2 = 1, Artificiality3 = 0, Artificiality4 = 0, Artificiality5 = 0),
  "3" = list(Artificiality2 = 0, Artificiality3 = 1, Artificiality4 = 0, Artificiality5 = 0),
  "4" = list(Artificiality2 = 0, Artificiality3 = 0, Artificiality4 = 1, Artificiality5 = 0),
  "5" = list(Artificiality2 = 0, Artificiality3 = 0, Artificiality4 = 0, Artificiality5 = 1)
)

# ---- Plot A: Voice Gender x Artificiality (full data) ----
f_a <- as.formula(paste(
  "Trust ~ Voice_Gender_bin + Artificiality +",
  paste(controls, collapse = " + "),
  "+ (1 | ResponseId)"
))
model_a <- clmm(f_a, data = df, link = "logit")
summary(model_a)

rows_a <- list()
for (level in 1:5) {
  ad <- art_dummies[[as.character(level)]]
  f_pred <- predict_mean_trust(model_a, df, c(ad, list(Voice_Gender_bin = 0)))
  m_pred <- predict_mean_trust(model_a, df, c(ad, list(Voice_Gender_bin = 1)))
  rows_a[[length(rows_a) + 1]] <- data.frame(
    Artificiality = level,
    Gap = m_pred - f_pred
  )
}
results_a <- do.call(rbind, rows_a)
write.csv(results_a, "fig4a_data.csv", row.names = FALSE)

# ---- Plot B: Voice Gender x Artificiality x Topic ----
topics <- sort(unique(as.character(df$Topic)))
rows_b <- list()
for (topic in topics) {
  df_t <- df[df$Topic == topic, ]
  f_t <- as.formula(paste(
    "Trust ~ Voice_Gender_bin + Artificiality +",
    paste(controls, collapse = " + "),
    "+ (1 | ResponseId)"
  ))
  model_t <- clmm(f_t, data = df_t, link = "logit")
  for (level in 1:5) {
    ad <- art_dummies[[as.character(level)]]
    f_pred <- predict_mean_trust(model_t, df_t, c(ad, list(Voice_Gender_bin = 0)))
    m_pred <- predict_mean_trust(model_t, df_t, c(ad, list(Voice_Gender_bin = 1)))
    rows_b[[length(rows_b) + 1]] <- data.frame(
      Artificiality = level,
      Topic = topic,
      Gap = m_pred - f_pred
    )
  }
}
results_b <- do.call(rbind, rows_b)
write.csv(results_b, "fig4b_data.csv", row.names = FALSE)
