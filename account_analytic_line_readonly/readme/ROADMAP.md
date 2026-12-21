- This is a restriction of the user interface, not a security rule: analytic
  items can still be modified through the ORM or the external API.
- The description, date, amount, quantity and the other fields that are not
  analytic accounts can still be edited from the list view.
- The analytic plan columns and the analytic distribution are only locked for
  users with read access to the analytic plans.
- The form is locked field by field: fields added to it by other modules, for
  example the operating unit, remain editable.
- Analytic items cannot be created manually from the form, because the
  mandatory analytic account is read-only.
- The analytic plan columns cannot be mapped when importing analytic items,
  because the import wizard skips the read-only fields.
