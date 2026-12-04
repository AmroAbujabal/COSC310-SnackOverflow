# Sprint Planning 2

## Sprint Information

- **Sprint / Milestone:** Milestone 2
- **Facilitator:** Manveer

### Team Members

- [ ] Amro
- [ ] Al-Munther
- [ ] Kenneth
- [ ] Manveer

---

## 1. Sprint Goal

> What should the team have working by the end of this sprint?

**Sprint Goal:**

Complete and integrate customer authentication, menu availability, carts, checkout and orders, with a working frontend, tests, documentation, and release.

---

## 2. Sprint Backlog

Select the user stories that the team commits to working on during this sprint.

| User Story | Description | Priority | Primary Owner | Dependencies |
|---|---|---|---|---|
| Customer accounts and authentication | Registration, sign-in, customer profile updates/deactivation, token authentication and role checks; restrict restaurant/menu writes to owner/admin. | High | Kenneth | Minimal `get_current_user` and shared domain errors |
| Menu availability and cart | Mark menu items available/deactivated; customer menu filtering; cart operations, backend totals, and cart rules. | High | Al-Munther | Availability flag, customer authentication |
| Checkout and orders | Revalidate customer/cart/items/prices; save order before clearing cart; order history, persistence and integration checks. | High | Amro | Auth, menu availability, `get_orderable_item`, domain errors |
| Frontend, documentation and release | Registration/sign-in, authenticated requests, cart and checkout/order views, shared API client, documentation and release submission. | High | Manveer | Merged backend endpoints and auth |
| Shared repository and test setup | Extract shared JSON repository behavior and make tests write data files to a temporary directory. | Medium | Kenneth | Existing repository implementations |

> **Important:** Primary ownership means that the student is responsible for coordinating the work. It does not mean that the student works alone or that other team members cannot contribute.

---

## 3. Task Decomposition

Break larger user stories into smaller tasks that can be implemented, reviewed, and tested.

### User Story — Customer accounts and authentication

- [ ] Add `models/customer.py`, `repositories/customer_repository.py`, and `data/customers.json`.
- [ ] Implement customer registration, retrieval, profile/address updates, and deactivation.
- [ ] Implement sign-in with hashed passwords and a token.
- [ ] Add `get_current_user` and `require_role(...)` with 401/403 behavior.
- [ ] Restrict restaurant and menu create/update operations to owner/admin roles.
- [ ] Extract a shared `JsonRepository` base class for load/save/next-ID behavior.
- [ ] Update `conftest.py` to use temporary data files.
- [ ] Add service, repository, API, and OpenAPI response/error tests and documentation.

### User Story — Menu availability and cart

- [ ] Add `available: bool = True` to `MenuItem` and support deactivation.
- [ ] Hide unavailable items from the customer menu.
- [ ] Add cart models, repository, service, routes, and `data/carts.json`.
- [ ] Implement active-cart retrieval/creation, add/update/remove/clear operations, and backend totals.
- [ ] Enforce one active cart per customer and one restaurant per cart.
- [ ] Reject unavailable, deactivated, nonexistent items and invalid quantities; block deactivated customers.
- [ ] Add shared `MenuService.get_orderable_item()` for cart and checkout; make `get_menu` raise an error instead of returning `None`.
- [ ] Add service, repository, API, and OpenAPI response/error tests and documentation.

### User Story — Checkout and orders

- [ ] Add order models, repository, service, routes, and `data/orders.json`.
- [ ] Implement `POST /checkout`; recheck customer, cart, item availability and prices, then recalculate the total.
- [ ] Save the order before clearing the cart; leave the cart intact if saving fails.
- [ ] Implement `GET /orders/{id}` and `GET /customers/{id}/orders`.
- [ ] Store item names and prices on orders so history remains accurate after menu changes.
- [ ] Add the Customer → Menu → Cart → Checkout → Order integration test and restart-persistence check.
- [ ] Add a `DomainError` hierarchy (`NotFoundError`, `BusinessRuleError`, `ForbiddenError`) and one HTTP handler; replace `HTTPException` calls in `menus.py`.
- [ ] Add service, repository, API, and OpenAPI response/error tests and documentation.

### User Story — Frontend, documentation and release

- [ ] Build registration and log-in screens.
- [ ] Store the token and send it with every request, including management-page requests.
- [ ] Build a cart page with add, quantity change and removal, showing the backend total.
- [ ] Add checkout and an order confirmation or history view.
- [ ] Add a shared `api.js` client for base URL, auth header and error handling, replacing separate fetch code in `app.js` and `management.js`.
- [ ] Update README, `docs/milestones/M2.md`, `docs/PROVENANCE.md`, and Team Receipt M2.3 with improvements, PRs and tests.
- [ ] Create the `m2-integrated-system` tag, record the commit SHA, and prepare the Canvas submission.

---

## 4. Dependencies and Integration

Identify work that depends on another team member, subsystem, or component.

| Dependency | Related User Stories | Who is Responsible? | Planned Resolution |
|---|---|---|---|
| Domain error classes and handler | Customer auth, cart, checkout/orders | Amro | Implement early so other owners use the same exception families |
| Minimal `get_current_user` | Customer auth, cart, frontend | Kenneth | Merge early; other work depends on authentication |
| Menu availability flag | Menu availability/cart, checkout/orders | Al-Munther | Implement first so checkout can recheck items |
| Shared `get_orderable_item()` | Cart, checkout/orders | Al-Munther | Provide one shared orderability check for both callers |
| Shared files: `core/config.py`, `main.py`, `conftest.py` | All backend stories | All owners | Keep each edit small; coordinate router registration and test data setup |
| Merged backend endpoints | Frontend | Manveer | Build frontend pages against the integrated endpoints |

### Integration Plan

Week 1: Amro implements error classes; Kenneth implements the auth dependency and base repository; Al-Munther adds the availability flag. These small PRs unblock the remaining work.

Weeks 2–3: Kenneth builds customer features, Al-Munther builds the cart, Amro builds checkout and orders, and Manveer builds frontend pages against merged endpoints.

Week 4: Pass the integration test, have everyone run through demo scenarios, then tag and submit. Each owner writes service, repository and API tests and OpenAPI response/error documentation for their part.

---

## 5. Risks and Potential Blockers

Identify anything that could prevent the team from achieving the sprint goal.

| Risk / Blocker | Impact | Planned Action | Owner |
|---|---|---|---|
| Auth or domain errors land late | Cart, checkout and frontend integration are blocked | Merge minimal auth and shared domain errors early | Kenneth / Amro |
| Shared-file conflicts in `core/config.py`, `main.py` and `conftest.py` | Merge conflicts and broken integration | Keep changes small and coordinate shared-file edits | All |
| Cart and checkout implement different item validation | Cart may accept items checkout rejects | Share `MenuService.get_orderable_item()` | Al-Munther |
| Cart is cleared before a failed order save | Customer cart/order data can be lost or inconsistent | Save order first and test persistence failure | Amro |
| Frontend work starts before API contracts stabilize | Rework and integration delays | Build pages against merged endpoints | Manveer |

---

## 6. Definition of Done

For work to be considered **DONE**, the team agrees that it must satisfy the following:

- [ ] Requirements/acceptance criteria are satisfied.
- [ ] Business logic is implemented in the appropriate service layer.
- [ ] Persistence is handled through the repository layer.
- [ ] Appropriate unit tests are included.
- [ ] Appropriate integration/API tests are included.
- [ ] Tests pass.
- [ ] Code has been reviewed by at least one teammate.
- [ ] Review feedback has been addressed.
- [ ] Documentation has been updated where necessary.
- [ ] The change is integrated into the team's working version.
- [ ] No known critical defects remain.

---

## 7. Sprint Commitment

Before ending the meeting, each team member should confirm their understanding of the sprint plan.

| Team Member | Initial Responsibilities | Confirmed |
|---|---|---|
| Kenneth | Customers, authentication, shared JSON repository and test data setup | ☐ |
| Al-Munther | Menu availability and cart | ☐ |
| Amro | Checkout, orders, domain errors and integration | ☐ |
| Manveer | Frontend, documentation and release submission | ☐ |

---

## Meeting Notes

- Everyone will use their own feature branch, open a GitHub Issue for their work, have another teammate review their PR, add their own `PROVENANCE` entries, and add regression tests for bugs they fix.
- The team will touch shared configuration, router registration and test setup; coordinate those edits to avoid merge conflicts.
