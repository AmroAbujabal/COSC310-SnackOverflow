# Decision Receipt: read-only admin reports through ReportService

- Status: Accepted
- Owner: Manveer
- Date: 2026-12-02
- Related: README report endpoints, report route and service implementation

## Context

The admin management interface needs three views of order data: delivered revenue
grouped by restaurant, order counts for every lifecycle status, and quantities for
the most-ordered menu items. These views must share the existing order repository
and must not change order or restaurant files as a side effect.

The report calculations should also stay separate from FastAPI. Route functions can
handle authentication and dependency injection, while direct service tests can verify
aggregation rules without starting an HTTP server.

## Options considered

1. **Aggregate independently inside each route.** This is quick to implement, but
   ordering, status inclusion, cancellation rules, decimal arithmetic and empty-data
   behavior would be repeated or hidden in HTTP handlers.
2. **Put report queries in repositories.** This keeps routes thin, but the JSON
   repositories would gain presentation-specific methods and return API/report models.
3. **Use a `ReportService` for aggregation and route functions for access control.**
   The service reads repositories and returns Pydantic report models. The routes
   require the `admin` role and expose the models as typed response bodies.

## Decision

Option 3.

- `app/routes/reports.py` exposes three GET endpoints and applies
  `require_role("admin")` to each one. The existing auth dependency returns `401`
  for missing or invalid credentials and `403` for authenticated non-admin users.
- `app/services/report_service.py` owns report aggregation. It accepts the existing
  `OrderRepository` and, for revenue, also accepts `RestaurantRepository`.
- Revenue is summed only for orders with status `"delivered"`, using `Decimal` to
  avoid accumulating binary floating-point rounding errors. The result uses the
  current restaurant name when available and falls back to the order snapshot.
- Status counts always include every status in `ORDER_STATUSES`, with a zero for
  statuses that have no matching order.
- Most-ordered quantities sum item lines across every non-cancelled order. Cancelled
  orders are excluded, and result ties are broken by item name.
- Revenue and quantity results are sorted deterministically: revenue descending,
  then case-insensitive/current-name tie-breaking; quantity descending, then
  case-insensitive item-name tie-breaking. Empty relevant datasets return `[]`.

## Why

- **HTTP concerns stay at the edge.** Routes decide who may call the reports;
  `ReportService` determines only what the reports contain.
- **One implementation, two test levels.** Route tests verify authorization and
  response shape, while service tests verify aggregation and sorting.
- **Repository writes are avoided.** The reports call `list_all()` and construct
  response models in memory. They do not call repository mutation methods, and tests
  verify that `orders.json` is unchanged.
- **Order snapshots remain useful.** Revenue prefers the current restaurant name but
  can still report an order whose restaurant record changed or disappeared by using
  the stored `restaurant_name`.
- **Status and cancellation semantics are explicit.** A delivered order contributes
  only to revenue, a cancelled order contributes to neither revenue nor ordered-item
  quantities, and status counts include the full lifecycle.

## Consequences

- Adding a report should use `ReportService` rather than duplicating repository loops
  in a route.
- Report routes do not use a separate report repository. Data remains in the existing
  order and restaurant repositories.
- Missing restaurant names are an application-data inconsistency. The revenue method
  raises `ValueError` only when neither the repository nor the order snapshot provides
  a name.
- The JSON implementation remains read-only for reports, but report data reflects the
  full repository snapshot at call time.

## Evidence

- Code: `app/routes/reports.py`, `app/services/report_service.py`,
  `app/models/report.py`, `app/models/order.py`
- Route tests:
  - `tests/test_report_routes.py::test_admin_gets_revenue_report_from_delivered_orders`
  - `tests/test_report_routes.py::test_admin_gets_zero_order_counts_for_empty_data`
  - `tests/test_report_routes.py::test_admin_gets_empty_most_ordered_items_for_empty_data`
  - `tests/test_report_routes.py::test_admin_gets_most_ordered_items_excluding_cancelled_orders`
  - `tests/test_report_routes.py::test_reports_require_admin`
  - `tests/test_report_routes.py::test_reports_require_authentication`
- Service tests:
  - `tests/test_report_service.py::test_revenue_by_restaurant_counts_only_delivered_orders`
  - `tests/test_report_service.py::test_revenue_by_restaurant_breaks_ties_by_name`
  - `tests/test_report_service.py::test_empty_orders_return_empty_revenue_and_zero_counts`
  - `tests/test_report_service.py::test_most_ordered_items_sums_quantities_and_excludes_cancelled_orders`
  - `tests/test_report_service.py::test_most_ordered_items_breaks_quantity_ties_by_name`
  - `tests/test_report_service.py::test_order_counts_by_status`
