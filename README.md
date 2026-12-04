# SnackOverflow

Backend API for a food-delivery application, built with FastAPI for COSC 310.

## Requirements

- Python 3.11 or newer
- Git

## Setup

Clone the repository:

```bash
git clone https://github.com/AmroAbujabal/COSC310-SnackOverflow.git
cd COSC310-SnackOverflow
```

Create and activate a virtual environment:

```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate

# Windows
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running with Docker

Install Docker with the Compose plugin and start Docker. Run the following
commands from the repository root.

To build and launch from source:

```bash
docker compose -f docs/milestone3/docker-compose.yml up --build -d --wait
```

To launch the submitted release, put both image archives and the submitted
`docker-compose.yml` in one folder, then run these commands from that folder:

```bash
docker image load -i frontend-m3.tar
docker image load -i backend-m3.tar
docker compose up -d --no-build --pull never --wait
```

Open http://localhost:8080/ for the customer app, http://localhost:8080/management
for management, and http://localhost:8080/docs for the API. If port 8080 is
occupied, set `SNACKOVERFLOW_PORT` before starting Compose and use that port.

The fallback JWT secret is for local demos only. Set
`SNACKOVERFLOW_JWT_SECRET` to a strong, private value before starting Docker
Compose for any deployment.

Use the demo credentials below for management and register a customer from the
home page. Add an item to the customer's cart, check out, and verify the order
appears in order history. To demonstrate repricing, add an item, change its
price as a manager, then reopen the cart before checking out. To demonstrate
availability validation, mark a cart item unavailable as a manager and try
checking out. Checkout should reject it and keep the cart.

The backend initializes a fresh Docker volume from the JSON packaged in its
image. JSON changes survive container replacement. To stop and keep the data,
run `docker compose down`. To delete the demo data and start from the packaged
JSON again, run `docker compose down --volumes`. For a source launch, include
`-f docs/milestone3/docker-compose.yml` after `docker compose` in either command.


## Running the app

```bash
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000.

The restaurant browsing page is at http://127.0.0.1:8000/ and the management front end is at http://127.0.0.1:8000/management.

## API endpoints

| Method | Path | Description |
| --- | --- | --- |
| GET | `/health` | Health check, returns `{"status": "ok"}` |
| POST | `/auth/register` | Register a customer account |
| POST | `/auth/login` | Sign in with an email and password to receive a bearer token |
| GET/PATCH/DELETE | `/customers/me` | View, update, or deactivate the signed-in customer's account |
| GET | `/restaurants` | List all restaurants (id, name, cuisine, address, rating) |
| GET | `/restaurants?name=&cuisine=` | Search by part of the name and/or filter by exact cuisine (both ignore case); no match returns `[]` |
| GET | `/restaurants/{restaurant_id}` | One restaurant's details; `404` with `{"detail": ...}` if the id is unknown |
| GET | `/docs` | Interactive OpenAPI documentation |
| POST | `/restaurants` | Create a restaurant |
| PATCH | `/restaurants/{restaurant_id}` | Update a restaurant |
| GET | `/restaurants/{restaurant_id}/menu` | A restaurant's menu; `404` if the restaurant is unknown or has no menu |
| GET | `/restaurants/{restaurant_id}/menu/items` | The items on a restaurant's menu; same `404`s as above |
| POST | `/restaurants/{restaurant_id}/menu/items` | Add a menu item |
| PATCH | `/restaurants/{restaurant_id}/menu/items/{item_id}` | Update a menu item |
| GET | `/cart` | Get the signed-in customer's cart |
| POST | `/cart/items` | Add a menu item to the cart |
| PATCH | `/cart/items/{item_id}` | Change a cart item's quantity |
| DELETE | `/cart/items/{item_id}` or `/cart` | Remove an item or clear the cart |
| GET | `/orders` | The logged-in customer's orders; `401` without a token |
| GET | `/orders/{order_id}` | One order; only its customer or an admin (`403` otherwise), `404` if unknown |
| POST | `/checkout` | Turn your cart into an order at current prices, then empty the cart; `409` if the cart is empty or an item is unavailable (nothing saved) |
| PATCH | `/orders/{order_id}/status` | Owner of the order's restaurant or admin moves it on: body `{"status": "accepted" \| "preparing" \| "ready" \| "cancelled"}`; `409` if the lifecycle doesn't allow the move, `422` for any other status (out_for_delivery/delivered come from delivery) |
| POST | `/orders/{order_id}/cancel` | The customer who placed it, or an admin, cancels it while it is `placed` or `accepted`; `409` once preparation has started |
| GET | `/restaurants/{restaurant_id}/orders` | Every order placed at a restaurant, in any status; only its owner or an admin (`403` otherwise), `404` if the restaurant is unknown |
| POST | `/deliveries` | Create a delivery for a ready order; admins or the owner of the restaurant can create it; 409 if the order is not eligible or already has an active delivery |
| POST | `/deliveries/{delivery_id}/assign` | Assign an active driver to a pending delivery; admin only |
| GET | `/deliveries` | List deliveries; admins see all, owners see deliveries for their restaurants, and drivers see only their assigned deliveries |
| PATCH | `/deliveries/{delivery_id}/progress` | Update delivery progress; admins or the assigned driver can update it; only admins can cancel; completing delivery also marks the associated order as delivered |
| GET | `/reports/revenue-by-restaurant` | Delivered-order revenue grouped by restaurant; admin only; sorted by revenue descending, then restaurant name ascending; returns `[]` when there are no delivered orders; does not modify `orders.json` |
| GET | `/reports/order-counts-by-status` | Counts orders for every status; admin only; statuses with no orders have count `0`, including when there are no orders |
| GET | `/reports/most-ordered-items` | Quantities summed by menu item across non-cancelled orders; admin only; sorted by quantity descending, then item name ascending; returns `[]` when there are no non-cancelled orders |

The customer front end supports registration and sign-in, profile management, browsing menus, adding and updating cart items, checkout, and viewing order history and details. The management front end supports creating and editing restaurants and menu items, as well as viewing delivered revenue, order counts by status, and the most-ordered items. Delivery management, including creating deliveries, assigning drivers, and updating delivery progress, is available through the API endpoints documented above and the interactive API documentation at `/docs`.

## Demo management accounts

The committed JSON seed data includes four local/demo-only accounts, covering all supported user roles, so the application can be demonstrated without manually creating accounts.

All four accounts use Argon2 password hashes in data/customers.json. The plaintext passwords below are provided only for local coursework demonstrations. Do not reuse these credentials or use them in a deployed environment.

| Role | Email (login username) | Demo password |
| --- | --- | --- |
| Admin | `admin@snackoverflow.demo` | `AdminDemo2026!` |
| Owner | `owner@snackoverflow.demo` | `OwnerDemo2026!` |
| Customer | `customer@snackoverflow.demo` | `CustomerDemo2026!` |
| Driver | `driver@snackoverflow.demo` | `DriverDemo2026!` |

Open http://127.0.0.1:8000/management and sign in with the admin or owner account to demonstrate restaurant management.

The demo roles have the following permissions:
- Admin: Can manage all restaurants, manage deliveries, and assign drivers.
- Owner: Can manage their own restaurants and create deliveries for their restaurants.
- Customer: Can sign in and use customer features but cannot perform owner/admin management actions.
- Driver: Can view deliveries assigned to them and update their delivery progress.

The owner account (ID 2) owns all three seeded restaurants. Newly registered accounts continue to receive the customer role by default.

The demo accounts are stored in the repository's seed JSON files. If you use a separate data directory through SNACKOVERFLOW_DATA_DIR, copy the seed files into that directory to make these accounts available.

## Data

Representative restaurant data is stored in `data/restaurants.json`.

The seed data also includes three delivered orders, one from each restaurant,
placed by the demo customer and delivered by the demo driver, so the admin
reports show data as soon as the app starts. They were created through the API,
so they carry the same snapshots and delivery records as any new order.

The data folder can be changed with the `SNACKOVERFLOW_DATA_DIR` environment variable. Tests point the app at a temporary folder so the committed data is never modified.

The backend image copies the repository's `data/` directory. Refresh the
reference copies in `docs/milestone3/data/` when the release seed data changes.

Shared JSON repositories write a temporary file beside the destination and
replace the destination only after the write completes. This protects a single
file from a partial write. Checkout saves the order before clearing the cart
and attempts to remove the order if cart clearing fails. These are separate
writes, so a process crash or a failed rollback can still leave both records.

### What an order keeps

An order records the transaction as it happened at checkout. Later menu, restaurant or profile changes don't rewrite it.

| Order field | Kind | Notes |
| --- | --- | --- |
| `lines[].name`, `lines[].unit_price`, `lines[].quantity`, `lines[].line_total`, `total` | Snapshot | Copied at checkout from the menu's current price |
| `restaurant_name` | Snapshot | The restaurant's name at checkout |
| `delivery_address` | Snapshot | The customer's address at checkout; the restaurant's owner sees it too, so the order can be delivered |
| `created_at` | Snapshot | When the order was placed |
| `status` | Current | Moves through the order lifecycle |
| `customer_id`, `restaurant_id`, `lines[].item_id` | Reference | Point at current records, used for access checks and reports; the order stays readable even if those records change or disappear |

Orders saved before `restaurant_name` and `delivery_address` existed load with those fields empty (`null`).

## Known limitations

These come from storing data in JSON files instead of a database. Each one is
acceptable for a single-server coursework demo. A database with transactions
would fix the rows where related records are saved by separate writes
(checkout, the checkout undo, delivery and order), and its row locking would
remove the single-process limit. Browser-only sign-out and the global cart lock
are design choices that a database alone would not change: they need a token
revocation list and per-customer locks.

| Limitation | What can happen | How we reduce it |
| --- | --- | --- |
| **One server process only** | The locks that stop two requests from overwriting each other's writes (`cart_lock`, `order_lock`, `delivery_lock`) live in memory, so they only work within one process. Running uvicorn with `--workers 2` or more could lose updates. | The app and the Docker image run one worker. |
| **Checkout is not a real transaction** | Checkout saves the order, then empties the cart. If emptying the cart fails, checkout deletes the order again so a retry can't order the same cart twice. If that delete also fails, or the process crashes between the two writes, the order and the full cart can both remain. | The order is saved first, so a failed save never empties the cart (tested). A failed undo is logged and the original error is returned. |
| **A checkout undo can remove an order someone already saw** | For the few milliseconds between saving the order and undoing it, the order is visible, and an owner could accept it. The undo then deletes it anyway, and because new ids are "highest id + 1", the next order can reuse the deleted order's id. | The window only exists when emptying the cart fails, which no normal request triggers. |
| **Delivery and order are saved separately** | When a driver marks a delivery `picked_up` or `delivered`, the delivery is saved first and the order's status second. If the second save fails, the delivery can say `delivered` while the order still says `out_for_delivery`. Retrying the same update is then rejected, because the delivery has already advanced and the order endpoint cannot set delivery states, so the two records have to be reconciled by hand in the data files. | Both transitions are checked before either record is written, and both locks are held throughout, so only a storage failure, not another request, can split them. |
| **All checkouts wait for each other** | Checkout holds the global `cart_lock` for its whole run, so one customer's checkout makes every other cart action wait briefly. | Holding the lock prevents a double click from turning one cart into two orders. Per-customer locks would remove the wait. |
| **Sign-out happens only in the browser** | Tokens are not stored on the server, so signing out deletes the token from the browser but the token itself stays valid until it expires (30 minutes). | Every request reloads the user, so a deactivated account is refused immediately even with an unexpired token. |

## Running tests

```bash
python -m pytest
```

## Repository structure

```text
app/
  main.py        FastAPI app, registers the routers
  routes/        HTTP endpoints (routes -> services)
  services/      business logic (services -> repositories)
  repositories/  reads and writes the JSON data files
  models/        Pydantic models (the API data contract)
  core/          configuration (data paths)
data/            representative JSON data
tests/           pytest test suite
docs/            project documentation, including PROVENANCE.md
scrum/           team agreement
requirements.txt
pytest.ini
```

## AI use

AI use is recorded in `docs/PROVENANCE.md`, following the course provenance guide.

## M2 Menu Availability and Cart

Menu items support `available` and `active` flags through the existing POST/PATCH endpoints. Customer browsing hides unavailable or inactive items.

Authenticated cart operations are documented in `/docs`:

| Method | Path | Operation |
| --- | --- | --- |
| GET | `/cart` | Get or create the current customer's active cart and backend totals |
| POST | `/cart/items` | Add an item using restaurant_id, item_id and quantity |
| PATCH | `/cart/items/{item_id}` | Replace quantity |
| DELETE | `/cart/items/{item_id}` | Remove an item |
| DELETE | `/cart` | Clear the cart |

The customer front end sends the bearer token received from `/auth/login`. A cart contains items from one restaurant; quantities are integers 1–99. Totals use current menu prices.

Design evidence: [shared menu orderability validation](docs/decision-receipt-menu-cart-M2.md).
