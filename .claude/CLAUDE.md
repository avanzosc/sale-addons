# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in
this repository.

## What this repository is

AvanzOSC's `sale-addons` repository for **Odoo 18.0**: a flat collection of ~70 mostly
small, independent Odoo addons extending sales, one per top-level directory, with no
shared Python package. Each addon has a `__manifest__.py` (`version` of the form
`18.0.x.y.z`, `license` AGPL-3, `author` "AvanzOSC", `website`
`https://github.com/avanzosc/sale-addons`), and usually `models/`, `views/`,
`security/`, `i18n/` and a `README.rst`. Few have `tests/`. The `README.rst` at the
addon root is written by hand (there is no OCA-style `readme/` fragments folder): edit
it directly when the addon's behaviour changes. Python files start with
`# Copyright <year> <Name> - AvanzOSC` and the AGPL-3 license line.

Addons depend on Odoo core, on OCA addons (installed from PyPI as `odoo-addon-<name>`,
e.g. `sale_order_type`, `sale_order_line_input`) and on addons in AvanzOSC's other
repos, mainly `odoo-addons` (`base_import_wizard`, `stock_move_cost`...). Some need Odoo
Enterprise (`sale_subscription`, `sale_purchase_inter_company_rules`) or third-party
addons (`shopify_ept`), so they cannot be tested in CI.

## Architecture

Nearly everything extends `sale.order` / `sale.order.line` through `_inherit`. Before
adding a field or override, grep the repo for it: several addons touch the same methods
(e.g. `action_confirm`), so always call `super()`. Features that need an extra
dependency go in a separate glue addon, sometimes with `auto_install`, instead of
growing the base addon's `depends`. The main families are:

- **Import wizard**: `sale_import_wizard` builds `sale.order.import` and
  `sale.order.import.line` on top of `base.import` / `base.import.line`
  (`base_import_wizard`, in `odoo-addons`). Spreadsheet columns are mapped in
  `_get_line_fields_values`; lines are then checked (`_action_validate`) and turned into
  orders (`_action_process`, `_sale_order_values`, `_sale_order_line_values`). The
  `_delivery`, `_history` and `_quotation_date` addons extend these methods.
- **Sale order type**: `sale_order_type_*` addons put defaults on OCA's
  `sale.order.type` and apply them downstream. `sale_order_type_picking` does so for
  stock moves by overriding `stock.rule._get_stock_move_values`.
- **Product catalog**: in `sale_product_catalog`, a `product.catalog` contains pricelist
  items, and its products are computed from the ones currently in force.
  `sale_product_catalog_ftp` and `sale_product_catalog_delivery_lead` build on it.
- **Pending quantities**: `sale_line_pending_info` stores computed pending amounts on
  orders and lines. Its `pre_init_hook` creates the columns and its `post_init_hook`
  fills them with SQL, to avoid a `MemoryError` recomputing large databases. The
  migration scripts reuse those functions, so a new stored field there also needs its
  column and SQL in `hooks.py`.

## Lint and format

CI runs pre-commit on every PR; locally it only runs on `git commit` after
`pre-commit install`. It follows the OCA setup (`.pre-commit-config.yaml`): ruff (lint
and format, config in `.ruff.toml`, py310, isort sections `odoo` / `odoo.addons`),
pylint-odoo (`.pylintrc` optional checks, `.pylintrc-mandatory` blocking), prettier with
the XML plugin, eslint, and the OCA module and `.po` checks. Some hooks generate files
that must be committed: whool (each addon's `pyproject.toml`) and
`oca-gen-external-dependencies` (`requirements.txt`, from the manifests'
`external_dependencies`).

```bash
pre-commit run --files <addon>/path/to/file.py   # lint specific files
pre-commit run --all-files                       # whole repo (slow)
```

If ruff-format or prettier rewrite files during `git commit`, the commit is aborted:
review the changes, `git add` them again and recommit. `en.po` files are forbidden;
translations go in `i18n/<lang>.po` plus the regenerated `i18n/<addon>.pot`.

## Tests

Tests are Odoo `TransactionCase` classes in `<addon>/tests/`, run through Odoo itself;
there is no standalone test runner. For addons without tests, installing or updating the
addon is still the minimum check, as it validates views and data:

```bash
# Install the addon with its tests in a scratch database
odoo -c <odoo.conf> -d <test_db> -i <addon> --test-enable --stop-after-init
# Single test class or method (Odoo test tags)
odoo -c <odoo.conf> -d <test_db> -u <addon> --test-tags /<addon>:TestClass.test_method --stop-after-init
```

The `addons_path` must include this repo, the OCA dependencies and the sibling AvanzOSC
repos. `odoo` is `odoo-bin` when running from a source checkout.

CI (`.github/workflows/test.yml`) runs against both Odoo and OCB 18.0 (the
`ghcr.io/oca/oca-ci/py3.10-odoo18.0` and `py3.10-ocb18.0` containers) on PRs to `18.0*`
and pushes to `18.0`, and **only tests the addons changed** in the diff.
`.github/scripts/ci_prepare_addons.py` resolves dependencies (this repo → cloned sibling
AvanzOSC repos → Odoo core → OCA wheels via pip), skips addons whose dependencies cannot
be found (Enterprise/private) and exports `TEST_ADDONS` / `DEP_ADDONS`. The run fails on
any `ERROR` or `CRITICAL` line in the Odoo log, not only on failing tests, so even an
addon without tests gets an install check. To run it for specific addons, use the
workflow's manual `workflow_dispatch` with a comma-separated `addons` list.

## Git conventions

- Work for one addon happens on a branch named `18.0-<addon>`, pushed to a personal
  fork; PRs target `18.0`.
- Commit subjects are `[TAG] <addon>: <summary>`, with `TAG` one of `ADD`, `IMP`, `FIX`,
  `MIG`, `REF`, and **no** `[18.0]` version prefix, even though older commits in the
  history use `[18.0][TAG]`. Use `ci` as the scope for workflow changes.
- PR titles **do** carry the target version: `[18.0][TAG] <addon>: <summary>`.
- When a change needs data migration, bump the manifest `version` and add
  `migrations/<version>/pre-migration.py` / `post-migration.py` (usually with
  `openupgradelib`, declared in `external_dependencies`, or plain SQL). Odoo only runs
  scripts for versions above the installed one.
