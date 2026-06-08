library(ordinal)

df <- read.csv("../Main_Data_long_clean_std.csv")
df$Topic <- factor(df$Topic)
df$Agree_num <- factor(df$Agree_num, ordered = TRUE)

x_cols <- c(
  "Voice_Gender_bin", "Artificiality_bin_scaled",
  "Respondent_Gender_bin",
  "AgeGrp_36_55", "AgeGrp_56_65", "AgeGrp_66.",
  "Income_Low", "Income_Lower.Middle",
  "Income_Upper.Middle", "Income_Upper",
  "PolViews_Conservative", "PolViews_Liberal",
  "PolViews_Not.Comfortable.Sharing", "PolViews_Very.Conservative",
  "PolViews_Very.Liberal",
  "Region_Midwest", "Region_Northeast", "Region_West"
)
df[x_cols] <- lapply(df[x_cols], as.numeric)

f <- as.formula(paste("Agree_num ~", paste(x_cols, collapse = " + "),
                      "+ Topic + (1 | ResponseId)"))
model <- clmm(f, data = df, link = "logit")

# Full coefficient table
ct <- as.data.frame(coef(summary(model)))
ct$vari <- rownames(ct)
colnames(ct) <- c("coef", "std_err", "z", "p_val", "vari")
ct$low_b <- ct$coef - 1.96 * ct$std_err
ct$up_b <- ct$coef + 1.96 * ct$std_err

# Non-topic, non-threshold coefficients
non_topic <- ct[!grepl("\\||^Topic", ct$vari), ]

# Topic deviations from grand mean
topic_levels <- levels(df$Topic)
K <- length(topic_levels)
topic_cf_names <- grep("^Topic", ct$vari, value = TRUE)
cf_levels <- gsub("^Topic", "", topic_cf_names)

betas <- setNames(rep(0, K), topic_levels)
for (i in seq_along(cf_levels)) {
  betas[cf_levels[i]] <- ct$coef[ct$vari == topic_cf_names[i]]
}

gm <- mean(betas)
devs <- betas - gm

# Contrast matrix (K x K-1) for deviations from grand mean
A <- matrix(-1 / K, nrow = K, ncol = K - 1)
for (j in seq_along(cf_levels)) {
  row_idx <- which(topic_levels == cf_levels[j])
  A[row_idx, j] <- 1 - 1 / K
}

# SEs from variance-covariance matrix
V <- vcov(model)
topic_V <- V[topic_cf_names, topic_cf_names]
ses <- sqrt(diag(A %*% topic_V %*% t(A)))

topic_ct <- data.frame(
  vari = paste0("Topic_", gsub(" ", ".", topic_levels)),
  coef = as.numeric(devs),
  std_err = ses,
  z = as.numeric(devs) / ses,
  p_val = 2 * (1 - pnorm(abs(as.numeric(devs) / ses))),
  low_b = as.numeric(devs) - 1.96 * ses,
  up_b = as.numeric(devs) + 1.96 * ses,
  stringsAsFactors = FALSE
)

# Combine and save
result <- rbind(
  non_topic[, c("vari", "coef", "std_err", "z", "p_val", "low_b", "up_b")],
  topic_ct[, c("vari", "coef", "std_err", "z", "p_val", "low_b", "up_b")]
)
result$y_col <- "Agree_num"
result <- result[order(result$coef), ]
rownames(result) <- NULL

write.csv(result, "figure1a_data.csv", row.names = FALSE)
