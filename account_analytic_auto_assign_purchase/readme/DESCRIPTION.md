Adds an **Analytic Account** to the purchase order header. Every order line
gets it in its analytic distribution, merged with what the native analytic
distribution models already put there: only the plan of that analytic account
is replaced, the other columns are kept.

The analytic account is passed to the vendor bills of the order, see
`account_analytic_auto_assign_account_move`.
