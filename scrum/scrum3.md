# Sprint Planning 3

## Sprint Information

- **Sprint / Milestone:** Milestone 3
- **Facilitator:** Manveer

### Team Members

- [x] Amro
- [x] Al-Munther
- [x] Kenneth
- [x] Manveer

---

## 1. Sprint Goal

> What should the team have working by the end of this sprint?

**Sprint Goal:**

Complete the order lifecycle, delivery, reports and Docker release; integrate and verify the full demo; then prepare the M3 release and submission.

---

## 2. Sprint Backlog

Select the user stories that the team commits to working on during this sprint.

| User Story | Description | Priority | Primary Owner | Dependencies |
|---|---|---|---|---|
| Order lifecycle and checkout reliability | Order state transitions, cancellation, snapshots, persistence-failure coverage and end-to-end lifecycle test. | High | Amro | Agree/merge order status values; delivery integration |
| Delivery management and auth | Driver role, delivery creation/assignment/progress, synchronized order status, role checks and demo accounts. | High | Kenneth | Amro's order status validation and update methods |
| Docker release and persistence refactor | Backend/frontend Dockerfiles, compose setup, safe JSON writes, scenario tests, deployment README and release assets. | High | Al-Munther | Current main; later features/config must be included on rebuild |
| Reports backend and frontend | Read-only reports for revenue, item quantities and order counts; admin access and management/customer workflow UI. | High | Manveer | Orders with status; report APIs |
| M3 release and end-to-end verification | Full demo on clean machine, release tag, image archives, Canvas PDF and commit SHA. | High | Team | Feature PRs merged; README and Docker setup complete |

> **Important:** Primary ownership means that the student is responsible for coordinating the work. It does not mean that the student works alone or that other team members cannot contribute.

---

## 3. Task Decomposition

Break larger user stories into smaller tasks that can be implemented, reviewed, and tested.

### User Story — Order lifecycle and checkout reliability

- [ ] Use `check_transition()` to reject invalid order-status moves and `OrderService.change_status()` to update order state. Verify the state list against the official spec.
- [ ] Add `PATCH /orders/{id}/status` for owner/admin and `POST /orders/{id}/cancel`; customers can cancel only while placed or accepted.
- [ ] Save restaurant name and delivery address on each order.
- [ ] Test that changing a menu price or customer address does not change old orders.
- [ ] Add a persistence-failure test: if saving the order fails, the cart is not cleared and no order exists.
- [ ] Write the end-to-end test: cart → checkout → states → delivery → delivered → reports.
- [ ] Merge status values first; Kenneth and Manveer build on them.

### User Story — Delivery management and auth

- [ ] Add a driver role, delivery model, repository, service and routes.
- [ ] Create a delivery only for a ready order, with at most one active delivery per order.
- [ ] Assign a driver and require one before the order can move to `out_for_delivery`.
- [ ] Update delivery progress and mark the order delivered when the delivery completes.
- [ ] Validate order-status moves with `check_transition()` and update order state through `OrderService.change_status()` so order and delivery state stay consistent.
- [ ] Check that every endpoint has the right role check (customer, owner, admin, driver).
- [ ] Add seeded demo accounts for every role and document credentials in the README.

### User Story — Docker release and persistence refactor

- [ ] Write `Dockerfile.backend`, `Dockerfile.frontend` (nginx serving `app/frontend`, pointing at the backend), and `docker-compose.yml`.
- [ ] Include seed data and config in the images and maintain copies in `docs/milestone3/`.
- [ ] Get Docker running on current main by Dec 1 and keep it current.
- [ ] Make `JsonRepository._save` safe by writing a temporary file and swapping with `os.replace`; remove leftover duplicated or temporary code.
- [ ] Test that an item becoming unavailable before checkout is rejected without a partial order.
- [ ] Test that a price change is picked up by the cart.
- [ ] Write the README section on deploying, opening and demoing the app.
- [ ] After the tag, build `frontend-m3.tar` and `backend-m3.tar`, then make the Canvas PDF.

### User Story — Reports backend and frontend

- [ ] Implement `ReportService`, routes and tests; reports are read-only from `orders.json`.
- [ ] Report delivered revenue by restaurant; cancelled orders never count.
- [ ] Report most-ordered menu items and order counts by status.
- [ ] Cover empty data and name-based tie-breaking; document behavior in the README.
- [ ] Restrict reports to admin.
- [ ] Build an order status/cancel view for customers, management controls for order states and deliveries, and a reports page.
- [ ] Write scrum notes for M3.
- [ ] Use hand-made `orders.json` fixtures with statuses so report tests can be written independently.

### User Story — Release and presentation

- [ ] Merge status values by Nov 29; merge driver role and demo accounts.
- [ ] Have Docker working on main by Dec 1 and feature work in PRs.
- [ ] By Dec 3, have someone other than Al-Munther load the `.tar` files on a clean machine and run the full demo using only the README.
- [ ] By Dec 4, tag `m3-release`, record the commit SHA, and submit.
- [ ] Prepare an 8-minute presentation (about 2 minutes each, no live demo):
  - Amro: order-status validation with `check_transition()`, updates with `OrderService.change_status()`, and why order snapshots matter for historical integrity.
  - Kenneth: keeping delivery and order state consistent, and how roles are enforced.
  - Al-Munther: Docker setup and why safe writes matter with JSON files instead of a database.
  - Manveer: reports, tie-handling and delivered-only revenue choices.

---

## 4. Dependencies and Integration

Identify work that depends on another team member, subsystem, or component.

| Dependency | Related User Stories | Who is Responsible? | Planned Resolution |
|---|---|---|---|
| Order status values and validation | Delivery; order lifecycle; reports; frontend | Amro | Merge status values first; delivery validates with `check_transition()` and updates order status through `OrderService.change_status()` |
| Driver role and demo accounts | Delivery and clean-machine demo | Kenneth | Include credentials in README and seed accounts |
| Orders with statuses | Reports | Amro / Manveer | Manveer can use hand-made order fixtures without waiting for lifecycle integration |
| Docker build context and release data | Docker release and clean-machine demo | Al-Munther | Keep images and `docs/milestone3/` data current as features merge |
| Full API flow and README | End-to-end test and clean-machine demo | Team | Run lifecycle integration; independent teammate follows README with built archives |

### Integration Plan

Use individual feature branches, GitHub Issues, teammate-reviewed PRs and regression tests for fixes. Merge the order status values early because delivery and frontend work depend on them. Keep Docker working against main while other features merge. Before release, freeze changes after the final PRs, run the full demo from the built archives on a clean machine using only the README, and then tag and submit.

---

## 5. Risks and Potential Blockers

Identify anything that could prevent the team from achieving the sprint goal.

| Risk / Blocker | Impact | Planned Action | Owner |
|---|---|---|---|
| Order and delivery statuses become inconsistent | Incorrect lifecycle or delivery completion | Validate order-status moves with `check_transition()`, update orders through `OrderService.change_status()`, and test the complete lifecycle | Amro / Kenneth |
| Docker work is postponed or images omit later features/data | Release archives fail the demo | Get Docker running on main early and rebuild as features/config change | Al-Munther |
| Persistence failure clears a cart or leaves a partial order | Lost or inconsistent checkout data | Add a save-failure test and verify compensation behavior | Amro |
| Clean-machine demo depends on builder knowledge | Release is not reproducible from the README | Assign the test to someone who did not build images or write setup | Team |
| Feature merges happen after freeze | Release state becomes unstable | Freeze after final PRs merge; don't push further changes to main | Team |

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
| Amro | Order state machine, checkout reliability, end-to-end order lifecycle and release tasks | ☐ |
| Kenneth | Delivery management, driver role, auth sweep, demo accounts and README credentials | ☐ |
| Al-Munther | Docker release, safe writes, scenario tests, deployment README and release archives | ☐ |
| Manveer | Reports backend/frontend, tests and M3 scrum notes | ☐ |

---

## Meeting Notes

- Everyone uses their own feature branch, opens a GitHub Issue, gets a teammate to review their PR, adds their own `PROVENANCE` entries, and adds regression tests for bugs fixed.
- Follow-up: Al-Munther's Docker, README, safe writes, persistence-failure/scenario tests and cleanup are due by Dec 1; complete work against current main.
- Follow-up: Amro's order state machine is due Nov 29; complete cancellation/status endpoint, order snapshots and the full-flow test.
- Kenneth continues delivery, driver role, auth sweep and demo accounts; also performs the Dec 3 clean-machine test.
- Release work for Dec 3–4: tag `m3-release`, build `frontend-m3.tar` and `backend-m3.tar` from the tag, and prepare the Canvas PDF with SHA, links and contribution percentages.
