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

topics <- sort(unique(as.character(df$Topic)))
topic_rows <- list()
for (topic in topics) {
  df_t <- df[df$Topic == topic, ]
  f_t <- as.formula(paste(
    "Trust ~ Voice_Gender_bin + Artificiality +",
    paste(controls, collapse = " + "),
    "+ (1 | ResponseId)"
  ))
  model_t <- clmm(f_t, data = df_t, link = "logit")
  for (level in 1:5) {
    fixed <- art_dummies[[as.character(level)]]
    pred <- predict_mean_trust(model_t, df_t, fixed)
    topic_rows[[length(topic_rows) + 1]] <- data.frame(
      Artificiality = level,
      Topic = topic,
      Predicted_Mean_Trust = pred
    )
  }
}
topic_results <- do.call(rbind, topic_rows)

write.csv(topic_results, "figure4b_data.csv", row.names = FALSE)
