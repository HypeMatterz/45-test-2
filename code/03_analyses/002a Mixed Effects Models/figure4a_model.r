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

f_vg <- as.formula(paste(
  "Trust ~ Voice_Gender_bin + Artificiality +",
  paste(controls, collapse = " + "),
  "+ (1 | ResponseId)"
))
model_vg <- clmm(f_vg, data = df, link = "logit")
summary(model_vg)

vg_rows <- list()
for (level in 1:5) {
  for (vg in c(0, 1)) {
    fixed <- c(art_dummies[[as.character(level)]], list(Voice_Gender_bin = vg))
    pred <- predict_mean_trust(model_vg, df, fixed)
    vg_rows[[length(vg_rows) + 1]] <- data.frame(
      Artificiality = level,
      Voice_Gender = ifelse(vg == 1, "Male", "Female"),
      Predicted_Mean_Trust = pred
    )
  }
}
vg_results <- do.call(rbind, vg_rows)

write.csv(vg_results, "figure4a_data.csv", row.names = FALSE)

