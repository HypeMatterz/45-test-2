def parse_coefs(results_or_block, table_index=1, rows=None, drop_const=True):
    import numpy as np
    import pandas as pd
    from scipy import stats

    
    """Extract a coefficient dataframe for forest plotting."""
    if isinstance(results_or_block, list):
        R = pd.DataFrame(results_or_block,
                         columns=["vari", "coef", "std_err", "z", "p_val", "low_b", "up_b"])
        R[["coef", "std_err", "z", "p_val", "low_b", "up_b"]] = \
            R[["coef", "std_err", "z", "p_val", "low_b", "up_b"]].astype(float)
    else:
        R = results_or_block.summary().tables[table_index].data
        R = pd.DataFrame(R)
        R.columns = R.iloc[0]
        R = R.iloc[1:]
        if rows is not None:
            R = R.iloc[rows]
        R[R.columns[1:]] = R[R.columns[1:]].astype(float)
        R.columns = ["vari", "coef", "std_err", "z", "p_val", "low_b", "up_b"]

    if drop_const:
        R = R[~R.vari.str.strip().str.contains(r"^(\d+/\d+|const)$")]
    R = R.sort_values("coef", ascending=True).reset_index(drop=True)
    p = 0.1
    R["alpha"] = (R.p_val < 0.05) * (1 - p) + p
    return R

###### Run a single effects ordinal logistic regression model and return a dataframe of coefficients for forest plotting. ######

def run_single_ordered_logit (df, y_col, x_cols):

    import numpy as np
    import pandas as pd
    from scipy import stats
    from statsmodels.miscmodels.ordinal_model import OrderedModel

# setup the model
    model = OrderedModel(df[y_col], df[x_cols], distr='logit')

# Fit the model 
    res = model.fit(method='bfgs')
    print(res.summary())

    # Parse through the results and return a dataframe of coefficients
    coefs = parse_coefs(res)
    coefs['y_col'] = y_col
    return coefs