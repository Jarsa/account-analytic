Adds an **Analytic Account** to the header of invoices, bills and journal
entries. Every product line gets it in its analytic distribution, merged with
what the native analytic distribution models already put there: only the plan
of that analytic account is replaced, the other columns are kept.

Credit notes and duplicates keep the analytic account. It can be used to
search and group invoices, and draft vendor bills without an analytic account
show a warning.

This module is also the base of `account_analytic_auto_assign_sale` and
`account_analytic_auto_assign_purchase`, which pass the analytic account of the
order to its invoices.
